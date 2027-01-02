"""Processing pipeline — LLM extraction → quality gates → KB storage.

Reads cached items from ``collections/<domain>/``, runs LLM extraction,
applies quality gates (G1-G3), and stores results in the knowledge base.

Typical usage::

    >>> from autoinfo.process import run_processing
    >>> result = run_processing("medical-research")
    >>> print(f"{result.kb_entries_created} entries created")
"""

from __future__ import annotations

import concurrent.futures
import json
import logging
import os
import random
import sqlite3
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

from autoinfo import db
from autoinfo.config import (
    Config,
    DomainConfig,
    QualityGateConfig,
    default_quality_gates,
    get_config_path,
    llm_fallback_health,
    load_config,
    resolve_primary_api_key,
)
from autoinfo.defaults import MIN_KB_CONTENT_CHARS
from autoinfo.kb import (
    _FTS5_STOPWORDS,
    KBStore,
    PromotionRejected,
)
from autoinfo.keywords import KeywordsFile, KeywordState
from autoinfo.llm import (
    LLM_EXTRA_MISSING_MESSAGE,
    AgentAnswerPending,
    LLMExtractor,
    agent_engine_enabled,
    agent_provenance,
    agent_stage,
    cost_attributes,
    fake_llm_enabled,
    litellm_available,
)
from autoinfo.models import ExtractionResult, Item, KBEntry
from autoinfo.quality import (
    G0SchemaIntegrity,
    G3RelevanceScoring,
    G4FactualConsistency,
    G5TranslationAccuracy,
    G7EntityFactConsistency,
    QualityResult,
    check_translation_accuracy,
    llm_judge,
    run_quality_gates,
)

logger = logging.getLogger(__name__)

# Minimal stop sets for keyword auto-discovery (Step e in processing pipeline)
# — augmented with the richer FTS5 stopword list from kb.py.
_STOP_WORDS: frozenset[str] = (
    frozenset(
        {
            "the",
            "this",
            "that",
            "with",
            "from",
            "have",
            "been",
            "were",
            "their",
            "which",
            "about",
            "study",
            "also",
            "show",
            "shown",
            "using",
            "used",
            "may",
            "results",
            "result",
            "method",
            "methods",
            "however",
            "conclusion",
            "background",
            "objective",
            "aim",
        }
    )
    | _FTS5_STOPWORDS
)
_STOP_PHRASES: frozenset[str] = frozenset({"", "  ", "   "})


def _is_valid_discovery_keyword(candidate: str, min_length: int = 2) -> bool:
    """Return ``True`` when *candidate* is fit for keyword auto-discovery.

    A candidate passes when, after trimming and lower-casing, it is at
    least ``min_length`` chars, contains at least one letter, and is not
    a stopword or a stopword-only phrase.  Multi-word candidates are
    additionally rejected when any constituent word is digit/punctuation
    only (e.g. ``"results 2024"``).
    """
    text = candidate.strip().lower()
    if not text or len(text) < min_length:
        return False
    if text in _STOP_PHRASES or text in _STOP_WORDS:
        return False
    if not any(ch.isalpha() for ch in text):
        return False
    words = text.split()
    if len(words) > 1:
        if any(not any(ch.isalpha() for ch in w) for w in words):
            return False
        if all(w in _STOP_WORDS for w in words):
            return False
    return True


# Parallel processing (issue #136): LLM extraction dominates per-item latency,
# so items are processed concurrently in a bounded thread pool.  Default 5
# workers; override with AUTOINFO_PROCESS_WORKERS (clamped to 1..16; cap raised
# 8 -> 16, probe-gated: workers 1/4/8/16 x 12 -> 0 rate limits, see
# .omo/evidence/task-3-llm-concurrency-remediation.txt).
_DEFAULT_PROCESS_WORKERS = 5
_PROCESS_WORKER_CAP = 16

# Serializes SQLite / markdown KB writes (store_entry, store_entities, CEFR
# frontmatter + index updates) so concurrent workers never contend on the
# same file.  The CEFR *classification* itself is an LLM call and runs
# OUTSIDE this lock — only its storage writes take the lock (see
# _classify_entry_cefr).
_STORAGE_LOCK = threading.Lock()

# Bounded retry on SQLite lock contention (issue #295): parallel workers
# write to the same DB and an external writer (WAL checkpoint, another
# process) can transiently raise ``OperationalError: database is locked``.
# Retry a few times with a short jittered backoff instead of dropping the
# item for the run; non-lock errors surface immediately.
_DB_LOCK_MAX_ATTEMPTS = 3
_DB_LOCK_BACKOFF_BASE_S = 0.05


def _is_db_locked_error(exc: BaseException) -> bool:
    """Return ``True`` when *exc* is a SQLite lock-contention error.

    SQLite raises ``sqlite3.OperationalError`` with the message
    ``database is locked`` when another connection holds a write lock.
    These are transient under WAL and worth retrying; every other
    OperationalError (schema, corruption, …) is not.
    """
    return isinstance(exc, sqlite3.OperationalError) and "database is locked" in str(exc).lower()


def _jittered_backoff(attempt: int, base: float = _DB_LOCK_BACKOFF_BASE_S) -> float:
    """Return a small jittered backoff delay (seconds) for *attempt* (0-indexed)."""
    result: float = base * (2**attempt) * (0.5 + random.random())
    return result


def _store_entry_with_retry(
    kb_store: KBStore,
    item: Item,
    extraction: ExtractionResult | None,
    quality_results: dict[str, QualityResult] | None,
    *,
    topic_keywords: list[str] | None = None,
    max_attempts: int = _DB_LOCK_MAX_ATTEMPTS,
    sleep: Callable[[float], None] = time.sleep,
) -> KBEntry | None:
    """Store *item* under ``_STORAGE_LOCK``, retrying transient DB-lock errors.

    Parallel ``autoinfo process`` workers write to the same SQLite DB; under
    external-writer contention a write can raise ``OperationalError: database
    is locked``.  These are transient — retry with a short jittered backoff
    instead of dropping the item for the run.  Non-lock errors surface
    immediately.  On retry exhaustion the ORIGINAL error propagates to the
    caller's ``except`` handler so the item is logged + counted exactly as
    today.  ``sleep`` is injectable so tests never actually sleep.
    """
    last_error: sqlite3.OperationalError | None = None
    for attempt in range(max_attempts):
        try:
            with _STORAGE_LOCK:
                if topic_keywords:
                    return kb_store.store_entry(
                        item,
                        extraction,
                        quality_results,
                        topic_keywords=topic_keywords,
                    )
                # An empty/None list carries no derivation signal — omit the
                # kwarg so legacy 3-arg store_entry mocks keep working, with
                # behavior identical either way.
                return kb_store.store_entry(item, extraction, quality_results)
        except sqlite3.OperationalError as exc:
            if not _is_db_locked_error(exc):
                raise
            last_error = exc
            if attempt < max_attempts - 1:
                sleep(_jittered_backoff(attempt))
    assert last_error is not None
    raise last_error


def _ground_extraction_geo_claims(
    extraction: ExtractionResult, item: Item
) -> ExtractionResult:
    """Remove unsupported country / demonym terms from the extraction prose (#1237).

    The extraction prompt forbids naming a place the article does not
    (``EXTRACTION_ENTITY_FIDELITY_CONSTRAINT``) and G7 flags the residual, but
    a flag does not remove the text — a one-word country substitution ("em
    Portugal" for a Spain story) reached the stored summary and every product.
    This is the deterministic repair: the offending term (and an adjacent
    preposition) is removed before the gates and storage see it.  A summary
    that would be emptied is left untouched, and G7's geo check flags it.

    Deterministic, no LLM, no network.
    """
    from autoinfo.grounding import strip_ungrounded_geo_claims  # noqa: PLC0415

    source = f"{item.title}\n{item.content}"
    removed: list[str] = []

    repaired, terms = strip_ungrounded_geo_claims(extraction.tl_dr, source)
    if terms:
        extraction.tl_dr = repaired
        removed.extend(terms)

    if extraction.key_points:
        points: list[str] = []
        for point in extraction.key_points:
            point_text, point_terms = strip_ungrounded_geo_claims(str(point), source)
            points.append(point_text)
            removed.extend(point_terms)
        if removed:
            extraction.key_points = points

    if removed:
        logger.warning(
            "Extraction geo-fidelity (#1237): removed unsupported country "
            "claim(s) %s for item %s",
            sorted(set(removed)),
            item.id,
        )
    return extraction


def _ground_extraction_entity_attribution(
    extraction: ExtractionResult, item: Item
) -> ExtractionResult:
    """Repair entity-attribution / prose residuals in the extraction (#1248/#1255).

    The extraction prompt forbids substituting a name, hedged acronym
    expansion, or genre meta-description, but residuals still reached storage.
    This deterministic pass resolves:

    * ``NameA (NameB)`` alias substitutions to the grounded name (#1248);
    * a medical event attached to a known non-medical organisation
      ("cirurgia de urgência no CGD") — org detached (#1255);
    * a hedged acronym expansion ("AR (Guess A or Guess B)") to the canonical
      meaning (#1255);
    * a fabricated given name attached to a grounded surname (#1255);
    * sentences that describe the article's genre rather than its facts (#1255).

    Deterministic, no LLM, no network.
    """
    from autoinfo.grounding import (  # noqa: PLC0415
        collect_canonical_person_names,
        reconcile_summary_with_source_numbers,
        strip_entity_attribution_residuals,
        strip_meta_description,
    )

    source = f"{item.title}\n{item.content}"
    canonical_names = collect_canonical_person_names([source])
    removed: list[str] = []

    def _repair(text: str) -> str:
        fixed, meta = strip_meta_description(text)
        if meta:
            if not fixed:
                from autoinfo.output.entries import _summary_from_content  # noqa: PLC0415

                fixed = _summary_from_content(source)
            if fixed:
                text = fixed
            removed.extend(meta)
        fixed, names = strip_entity_attribution_residuals(
            text,
            title=str(item.title or ""),
            corpus=source,
            canonical_names=canonical_names,
        )
        removed.extend(names)
        repaired = fixed or text
        reconciled, count_changes = reconcile_summary_with_source_numbers(
            repaired,
            title=str(item.title or ""),
            source_url=str(item.source_url or ""),
        )
        if count_changes:
            repaired = reconciled
            removed.extend(count_changes)
        return repaired

    extraction.tl_dr = _repair(extraction.tl_dr)

    if extraction.key_points:
        extraction.key_points = [_repair(str(point)) for point in extraction.key_points]

    if removed:
        logger.warning(
            "Extraction entity-attribution (#1248/#1255): repaired prose "
            "defect(s) %s for item %s",
            sorted(set(removed))[:8],
            item.id,
        )
    return extraction


def _resolve_process_workers() -> int:
    """Resolve the processing thread-pool size from ``AUTOINFO_PROCESS_WORKERS``."""
    try:
        raw = int(os.environ.get("AUTOINFO_PROCESS_WORKERS", _DEFAULT_PROCESS_WORKERS))
    except (TypeError, ValueError):
        raw = _DEFAULT_PROCESS_WORKERS
    return max(1, min(raw, _PROCESS_WORKER_CAP))


# Post-extraction gates (G3/G4/G5/CEFR) run concurrently per item with a
# sub-task cap (default 4): total in-flight work stays bounded at
# process_workers × sub_task_cap, and every gate's LLM call additionally
# serializes through the shared per-provider semaphore inside
# llm.call_with_fallback.  Override with AUTOINFO_SUBTASK_CAP.
_DEFAULT_SUBTASK_CAP = 4


def _resolve_subtask_cap() -> int:
    """Resolve the per-item gate sub-task cap from ``AUTOINFO_SUBTASK_CAP``."""
    try:
        raw = int(os.environ.get("AUTOINFO_SUBTASK_CAP", _DEFAULT_SUBTASK_CAP))
    except (TypeError, ValueError):
        raw = _DEFAULT_SUBTASK_CAP
    return max(1, raw)


def _progress_enabled() -> bool:
    """Return ``True`` when per-item progress lines should be printed.

    Enabled for interactive terminals, or explicitly via
    ``AUTOINFO_PROCESS_PROGRESS`` (any value except ``0``/``false``/``off``).
    Disabled by default when stdout is piped — the MCP server speaks
    JSON-RPC over stdio and CLI ``--json`` output must stay parseable.
    """
    raw = os.environ.get("AUTOINFO_PROCESS_PROGRESS")
    if raw is not None:
        return raw.strip().lower() not in ("0", "false", "off", "")
    try:
        return bool(sys.stdout.isatty())
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Language detection
# ---------------------------------------------------------------------------


def _detect_script(text: str) -> str:
    """Detect language from Unicode script blocks (deterministic, no deps).

    langdetect systematically misclassifies some scripts (Hangul → ``en``),
    which corrupts the ``language`` metadata that drives the default_language
    product filter (backup-repo #35).  Script detection is checked FIRST;
    langdetect handles everything else.
    """
    if any("\uac00" <= ch <= "\ud7af" for ch in text):
        return "ko"
    if any("\u3040" <= ch <= "\u30ff" for ch in text):
        return "ja"
    if any("\u0900" <= ch <= "\u097f" for ch in text):
        return "hi"
    if any("\u0400" <= ch <= "\u04ff" for ch in text):
        return "ru"
    if any("\u0370" <= ch <= "\u03ff" for ch in text):
        return "el"
    if any("\u0e00" <= ch <= "\u0e7f" for ch in text):
        return "th"
    if any("\u0600" <= ch <= "\u06ff" for ch in text):
        return "ar"
    if any("\u0590" <= ch <= "\u05ff" for ch in text):
        return "he"
    if any("\u4e00" <= ch <= "\u9fff" for ch in text):
        return "zh"
    return ""


def detect_language(text: str) -> str:
    """Auto-detect the language of *text* — script-first, then ``langdetect``.

    Returns a language code (e.g. ``"en"``, ``"zh-cn"``) when confidence
    is ≥ 0.8 and text has ≥ 20 characters.  Returns ``"unknown"`` for
    short/noisy text or when detection fails.

    .. note::
        Non-blocking — returns ``"unknown"`` when ``langdetect`` is not
        installed or ``LangDetectException`` is raised.
    """
    if len(text.strip()) < 20:
        return "unknown"
    script = _detect_script(text)
    if script:
        return script
    try:
        from langdetect import LangDetectException as _LDE  # noqa: N814
        from langdetect import detect_langs
    except ImportError:
        logger.debug("langdetect not installed — language detection disabled")
        return "unknown"

    try:
        langs = detect_langs(text)
        if not langs:
            return "unknown"
        top = langs[0]
        if top.prob < 0.8:
            return "unknown"
        detected: str = top.lang
        return detected
    except _LDE:
        return "unknown"


# ---------------------------------------------------------------------------
# Result container
# ---------------------------------------------------------------------------


@dataclass
class ProcessResult:
    """Aggregate result of a processing run.

    Parameters
    ----------
    domain : str
        Domain that was processed.
    total_items : int
        Total number of cached items loaded.
    processed_count : int
        Number of items processed in this run (batch or full).
    remaining_count : int
        Number of items not yet processed (0 when batch is complete).
    is_complete : bool
        True when all cached items have been processed.
    passed_gates : int
        Number of items that passed all quality gates (G2 + G3).
    kb_entries_created : int
        Number of KB entries written, empty-summary placeholders included
        (the original meaning of the count).
    placeholders : int
        Number of KB entries written as empty-summary placeholders (the
        extraction came back empty).  They are still stored and marked
        processed (#1047), but they are not usable product content.
    usable_entries : int
        Derived: ``kb_entries_created - placeholders`` (never negative) —
        the entries that actually carry a usable summary.
    degraded : int
        Number of items whose G3 relevance check raised and fell back to
        lexical scoring.  Degradation is not a failure and is never counted
        in ``errors``.
    extraction_failed : int
        Number of items whose LLM extraction came back empty (missing
        credentials, unreachable endpoint, or unparseable response). These
        are also reported in ``errors`` so the CLI exits 2 (#750).
    errors : list[dict]
        Per-item error details.
    g0_blocked : int
        Items blocked by the G0 schema-integrity hard gate (they never reach
        extraction or storage; graded into CLI exit code 2, #751).
    duration_s : float
        Wall-clock duration of the run.
    per_item_logs : list[dict]
        Log entry for each processed item (model, duration, scores).
    """

    domain: str
    total_items: int = 0
    processed_count: int = 0
    remaining_count: int = 0
    is_complete: bool = True
    passed_gates: int = 0
    kb_entries_created: int = 0
    placeholders: int = 0
    degraded: int = 0
    extraction_failed: int = 0
    errors: list[dict[str, Any]] = field(default_factory=list)
    g0_blocked: int = 0
    credential_blocked: bool = False
    blocked_reason: str = ""
    pending: int = 0
    prov: dict[str, Any] = field(default_factory=dict)
    duration_s: float = 0.0
    per_item_logs: list[dict[str, Any]] = field(default_factory=list)
    token_usage: dict[str, Any] = field(
        default_factory=lambda: {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "items_with_usage": 0,
        }
    )

    @property
    def usable_entries(self) -> int:
        """Entries carrying a usable summary (created minus placeholders)."""
        return max(self.kb_entries_created - self.placeholders, 0)


# ---------------------------------------------------------------------------
# LLM credential pre-flight (#1047)
# ---------------------------------------------------------------------------


def _usable_fallback_statuses() -> frozenset[str]:
    """Fallback ``key_status`` values that mean the entry can authenticate."""
    return frozenset({"explicit", "explicit_env", "inherited_same_gateway"})


def _has_usable_llm_credential(config: Config) -> bool:
    """Return ``True`` when at least one LLM entry can obtain a credential.

    Presence check only — no network call, no token spend.  Reuses the same
    resolution the call path and ``autoinfo doctor`` use, so the pre-flight
    cannot drift from what a real request would do (#1047).  Fake LLM mode
    (#1008) counts as usable: every call is short-circuited locally, so a
    keyless machine can still run the lifecycle.
    """
    if fake_llm_enabled():
        return True
    # BYOM (#1310): engine=agent answers from plan/answers files, so no key
    # is required for the run to make progress.
    if agent_engine_enabled(config):
        return True
    if resolve_primary_api_key("", config):
        return True
    health = llm_fallback_health(config)
    usable = _usable_fallback_statuses()
    if any(str(entry.get("key_status", "")) in usable for entry in health.get("entries") or []):
        return True
    provider = (config.llm.provider or "").upper()
    return bool(
        os.environ.get("AUTOINFO_LLM_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or (provider and os.environ.get(f"{provider}_API_KEY"))
    )


def _blocked_no_llm_key_message(config: Config) -> str:
    """Describe what a blocked run needs, in one actionable line (#1047)."""
    provider = config.llm.provider or "(unset)"
    base_url = config.llm.base_url or "(provider default)"
    model = getattr(config.llm, "model", "") or "(unset)"
    return (
        "blocked:no-llm-key: no usable LLM credential resolved — set "
        "AUTOINFO_LLM_API_KEY (or llm.api_key / a fallback entry); "
        f"provider={provider}; base_url={base_url}; model={model}"
    )


def credential_preflight_block(domain: str) -> ProcessResult | None:
    """Return a blocked :class:`ProcessResult` when no LLM credential resolves (#1047).

    ``None`` means "proceed normally": either there is no config file to check,
    or a usable credential exists.  The **CLI** calls this before
    :func:`run_processing` so a keyless run costs seconds instead of retrying
    one dead key per item (measured: 68 items / 180 s / 1088 ``Missing
    credentials`` lines → 0 items / 4 s / 0 lines).  Library callers that
    inject their own LLM path (tests, MCP wrappers) are untouched.
    """
    config_path = get_config_path()
    if config_path is None:
        return None
    config = load_config(config_path)
    if not agent_engine_enabled(config) and not litellm_available():
        try:
            total = len(load_cached_items(domain))
        except Exception:  # noqa: BLE001 - the count is diagnostic only
            total = 0
        reason = LLM_EXTRA_MISSING_MESSAGE
        logger.error("%s", reason)
        return ProcessResult(
            domain=domain,
            total_items=total,
            processed_count=0,
            remaining_count=total,
            is_complete=False,
            duration_s=0.0,
            credential_blocked=True,
            blocked_reason=reason,
        )
    if _has_usable_llm_credential(config):
        return None

    try:
        total = len(load_cached_items(domain))
    except Exception:  # noqa: BLE001 - the count is diagnostic only
        total = 0
    reason = _blocked_no_llm_key_message(config)
    logger.error("%s", reason)
    return ProcessResult(
        domain=domain,
        total_items=total,
        processed_count=0,
        remaining_count=total,
        is_complete=False,
        duration_s=0.0,
        credential_blocked=True,
        blocked_reason=reason,
    )


# ---------------------------------------------------------------------------
# Cache loading
# ---------------------------------------------------------------------------


def _resolve_cache_timestamp(item: Item, date_dir: Path) -> datetime | None:
    """Resolve when *item* was collected, for freshness filtering and ordering."""
    try:
        parsed = datetime.fromisoformat(item.collected_at)
    except (TypeError, ValueError):
        parsed = None
    if parsed is not None:
        return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=timezone.utc)

    # Fallback: items live under ``<source>/<date>/``, so an empty or
    # unparseable ``collected_at`` still has a usable collection day.
    try:
        day = date.fromisoformat(date_dir.name)
    except ValueError:
        return None
    return datetime(day.year, day.month, day.day, tzinfo=timezone.utc)


def _newest_first_key(entry: tuple[datetime | None, Item]) -> tuple[bool, float, str]:
    """Sort newest-first, undated items last, ties broken by item id."""
    ts, item = entry
    return (ts is None, -ts.timestamp() if ts is not None else 0.0, item.id)


def load_cached_items(
    domain: str,
    base_path: str | Path = "collections",
    *,
    since_days: int = 0,
    newest_first: bool = False,
) -> list[Item]:
    """Read cached items from ``collections/<domain>/<source>/<date>/<id>.json``.

    Parameters
    ----------
    domain : str
        Domain to load cached items for.
    base_path : str | Path, optional
        Root path for the collections directory (defaults to ``"collections"``).
        Useful for testing with temporary directories.
    since_days : int, optional
        When > 0, keep only items collected within the last *since_days* days
        (relative to now, UTC).  Items whose collection time cannot be
        determined are kept.  Defaults to 0 (no window).
    newest_first : bool, optional
        When ``True``, return items sorted by collection time descending
        (undated items last, ties by item id).  Defaults to ``False``, which
        preserves the cache's directory walk order.

    Returns
    -------
    list[Item]
        Deserialized items (empty list when no cache directory exists).
    """
    items: list[Item] = []
    stamped: list[tuple[datetime | None, Item]] = []
    base_dir = Path(base_path) / domain

    if not base_dir.is_dir():
        logger.info("No cached items found for domain '%s'", domain)
        return items

    need_timestamps = since_days > 0 or newest_first
    cutoff = datetime.now(timezone.utc) - timedelta(days=since_days) if since_days > 0 else None

    for source_dir in sorted(base_dir.iterdir()):
        if not source_dir.is_dir() or source_dir.name.startswith("_"):
            continue
        for date_dir in sorted(source_dir.iterdir()):
            if not date_dir.is_dir() or date_dir.name.startswith("_"):
                continue
            for json_file in sorted(date_dir.glob("*.json")):
                try:
                    data = json.loads(json_file.read_text(encoding="utf-8"))
                    # Pre-validate: skip non-dict JSON values (list, str, number, …)
                    if not isinstance(data, dict):
                        logger.warning(
                            "Skipping cache file %s: expected a JSON object, got %s",
                            json_file,
                            type(data).__name__,
                        )
                        continue
                    item = Item.from_dict(data)
                except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                    logger.warning("Skipping malformed cache file %s: %s", json_file, exc)
                    continue

                if not need_timestamps:
                    items.append(item)
                    continue

                ts = _resolve_cache_timestamp(item, date_dir)
                if cutoff is not None:
                    if ts is None:
                        # Never silently drop content whose collection date is
                        # unknown — keep it and just note it for debugging.
                        logger.debug(
                            "Keeping undated cache item %s (no parseable timestamp)", json_file
                        )
                    elif ts < cutoff:
                        continue
                stamped.append((ts, item))

    if not need_timestamps:
        logger.info("Loaded %d cached items for domain '%s'", len(items), domain)
        return items

    if newest_first:
        stamped.sort(key=_newest_first_key)
    items = [item for _, item in stamped]

    logger.info("Loaded %d cached items for domain '%s'", len(items), domain)
    return items


# ---------------------------------------------------------------------------
# SQLite progress tracking (for batch processing)
# ---------------------------------------------------------------------------


def _get_progress_db_path() -> Path:
    """Return the path to the shared SQLite database used by ``KBStore``."""
    return Path("knowledge").resolve().parent / "autoinfo.db"


def _connect_progress_db() -> sqlite3.Connection:
    """Open the shared progress DB connection with a busy timeout.

    The ``processing_progress`` table lives in the same ``autoinfo.db`` as
    the KB index; under external-writer contention a plain connect can raise
    ``OperationalError: database is locked``.  A busy timeout makes the
    connection wait for the lock instead of failing immediately (issue #295).
    """
    return db.connect(_get_progress_db_path())


def _init_progress_table(conn: sqlite3.Connection) -> None:
    """Create the progress tables if they do not exist.

    ``processing_progress`` keeps the legacy position-based cursor (public
    contract, see :func:`get_processing_progress`).  ``processing_items`` is
    the item-id ledger: the cursor anchor is the stable ``Item.id``, so a
    cache that grows or shrinks between runs no longer resets processing
    (AutoInfo#596 / BACKLOG B7).
    """
    conn.execute("""
        CREATE TABLE IF NOT EXISTS processing_progress (
            domain                  TEXT PRIMARY KEY,
            last_processed_index    INTEGER NOT NULL DEFAULT 0,
            total_items             INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS processing_items (
            domain       TEXT NOT NULL,
            item_id      TEXT NOT NULL,
            processed_at TEXT NOT NULL,
            PRIMARY KEY (domain, item_id)
        )
    """)


# Bounded retry for cursor/ledger writes under SQLite contention.  The
# process pipeline and the KB index share one ``autoinfo.db``, so a write can
# transiently raise ``OperationalError: database is locked``; swallowing that
# at warning level let cursor rows silently vanish while the run reported
# success (AutoInfo#663).
_LEDGER_WRITE_ATTEMPTS = 3
_LEDGER_RETRY_SLEEP_S = 0.5


def _read_progress(domain: str) -> dict[str, Any]:
    """Read the persisted processing progress for *domain*.

    Returns
    -------
    dict
        Keys: ``last_processed_index`` (int), ``total_items`` (int).
        Returns zeroed values when no progress row exists.
    """
    db_path = _get_progress_db_path()
    # If the db does not exist yet there is no progress
    if not db_path.is_file():
        return {"last_processed_index": 0, "total_items": 0}
    try:
        with _connect_progress_db() as conn:
            _init_progress_table(conn)
            row = conn.execute(
                "SELECT last_processed_index, total_items FROM processing_progress WHERE domain = ?",  # noqa: E501
                (domain,),
            ).fetchone()
            if row is not None:
                return {"last_processed_index": row[0], "total_items": row[1]}
    except sqlite3.OperationalError:
        logger.warning("Could not read processing progress for '%s'", domain)
    return {"last_processed_index": 0, "total_items": 0}


def _write_progress(domain: str, last_processed_index: int, total_items: int) -> None:
    """Persist the current processing progress for *domain*.

    Retries transient SQLite contention (``database is locked``) a bounded
    number of times; a final failure is logged at ERROR — never silently
    dropped, or the cursor drifts from what the run actually did (#663).
    """
    db_path = _get_progress_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    last_exc: sqlite3.OperationalError | None = None
    for attempt in range(_LEDGER_WRITE_ATTEMPTS):
        try:
            with _connect_progress_db() as conn:
                _init_progress_table(conn)
                conn.execute(
                    """INSERT OR REPLACE INTO processing_progress
                       (domain, last_processed_index, total_items)
                       VALUES (?, ?, ?)""",
                    (domain, last_processed_index, total_items),
                )
            return
        except sqlite3.OperationalError as exc:
            last_exc = exc
            if attempt + 1 < _LEDGER_WRITE_ATTEMPTS:
                time.sleep(_LEDGER_RETRY_SLEEP_S * (attempt + 1))
    logger.error(
        "Could not write processing progress for '%s' after %d attempts: %s",
        domain,
        _LEDGER_WRITE_ATTEMPTS,
        last_exc,
    )


def _reset_progress(domain: str) -> None:
    """Delete the progress rows for *domain* (forces a full re-process).

    Clears both the legacy ``processing_progress`` row and every entry in the
    item-id ledger, so ``--resume-from start`` genuinely restarts from the
    beginning.
    """
    db_path = _get_progress_db_path()
    if not db_path.is_file():
        return
    try:
        with _connect_progress_db() as conn:
            _init_progress_table(conn)
            conn.execute(
                "DELETE FROM processing_progress WHERE domain = ?",
                (domain,),
            )
            conn.execute(
                "DELETE FROM processing_items WHERE domain = ?",
                (domain,),
            )
    except sqlite3.OperationalError:
        pass


def _read_processed_ids(domain: str) -> set[str]:
    """Return the set of item ids already processed for *domain*.

    Reads the ``processing_items`` ledger.  An absent db or table means no
    items have been processed yet (empty set).  Only rows carrying a
    non-empty ``processed_at`` count as done: a placeholder row (written by a
    legacy/external writer with a nullable column) must not suppress the item
    forever (AutoInfo#722).
    """
    db_path = _get_progress_db_path()
    if not db_path.is_file():
        return set()
    try:
        with _connect_progress_db() as conn:
            _init_progress_table(conn)
            rows = conn.execute(
                "SELECT item_id FROM processing_items WHERE domain = ? "
                "AND processed_at IS NOT NULL AND processed_at != ''",
                (domain,),
            ).fetchall()
            return {str(row[0]) for row in rows}
    except sqlite3.OperationalError:
        logger.warning("Could not read processed item ids for '%s'", domain)
    return set()


def _mark_processed(domain: str, item_ids: Sequence[str]) -> None:
    """Record *item_ids* as processed for *domain* (idempotent).

    Each id is inserted once with an ISO8601 UTC ``processed_at`` timestamp;
    an existing row with a NULL/blank timestamp is repaired in place, so a
    placeholder row cannot keep the item pending forever (AutoInfo#722).
    Called per item as soon as that item's processing finishes, so a run
    killed by an external timeout keeps its completed work.  Transient SQLite
    contention is retried a bounded number of times; a final failure is
    logged at ERROR and left unmarked so the next run reprocesses those items
    instead of silently sinking them (#663).
    """
    ids = [str(i) for i in item_ids]
    if not ids:
        return
    db_path = _get_progress_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    processed_at = datetime.now(timezone.utc).isoformat()
    rows = [(domain, item_id, processed_at) for item_id in ids]
    last_exc: sqlite3.OperationalError | None = None
    for attempt in range(_LEDGER_WRITE_ATTEMPTS):
        try:
            with _connect_progress_db() as conn:
                _init_progress_table(conn)
                conn.executemany(
                    "INSERT INTO processing_items (domain, item_id, processed_at) "
                    "VALUES (?, ?, ?) "
                    "ON CONFLICT(domain, item_id) DO UPDATE SET "
                    "processed_at = excluded.processed_at "
                    "WHERE processing_items.processed_at IS NULL "
                    "OR processing_items.processed_at = ''",
                    rows,
                )
            return
        except sqlite3.OperationalError as exc:
            last_exc = exc
            if attempt + 1 < _LEDGER_WRITE_ATTEMPTS:
                time.sleep(_LEDGER_RETRY_SLEEP_S * (attempt + 1))
    logger.error(
        "Could not mark %d item(s) processed for '%s' after %d attempts: %s — "
        "these ids are missing from the ledger and will be reprocessed next run",
        len(ids),
        domain,
        _LEDGER_WRITE_ATTEMPTS,
        last_exc,
    )


# ---------------------------------------------------------------------------
# CEFR classification helper (non-blocking, post-store)
# ---------------------------------------------------------------------------


def _update_index_cefr(entry_id: str, cefr_level: str) -> None:
    """Persist *cefr_level* on the SQLite index row for *entry_id*.

    Non-blocking: any failure is logged and swallowed.
    """
    try:
        store = KBStore(min_content_chars=MIN_KB_CONTENT_CHARS)
        with store.index._connect() as conn:
            conn.execute(
                "UPDATE entries SET cefr = ? WHERE entry_id = ?",
                (cefr_level, entry_id),
            )
    except Exception as exc:
        logger.debug("Failed to update cefr in index for %s: %s", entry_id, exc)


def _classify_entry_cefr(
    entry: Any,
    item: Item,
    config: Config,
) -> None:
    """Run CEFR classification on *item* and store result in entry frontmatter.

    Called twice per item in the processing pipeline:

    1. Concurrent phase (``entry=None``, before the storage write): the LLM
       classification runs here — alongside the G3/G4/G5 gates — and the
       result is stashed on the item (``item._cefr_classification``) for the
       post-storage call.  Nothing is written.
    2. Post-storage (``entry`` set): the stashed classification is written
       to the entry's frontmatter and the SQLite index under
       ``_STORAGE_LOCK`` — the LLM call is NOT repeated.

    When the helper is invoked standalone without a stash it falls back to
    the full classify-and-write path.  Failures are logged but do **not**
    propagate — classification must never block entry creation.

    Steps
    -----
    1. Determine language (the pipeline-stashed detection, else the item's
       language, else ``"en"``).
    2. If the language is not in ``config.cefr.languages``, skip.
    3. Call ``classify_text()``.
    4. If a level was returned (not "unknown"), write it to the frontmatter
       of the entry's Markdown file as ``cefr: <level>`` (or stash it for
       the post-storage write when ``entry`` is ``None``).
    """
    try:
        # Write-only fast path: the LLM classification already ran in the
        # concurrent gate phase — only the storage writes remain.
        precomputed = getattr(item, "_cefr_classification", None)
        if precomputed is not None:
            cefr_level = precomputed.get("cefr_level", "unknown")
            if cefr_level != "unknown":
                from autoinfo.kb import update_frontmatter_field  # noqa: PLC0415

                # Storage writes (markdown frontmatter + SQLite index) stay
                # serialized under _STORAGE_LOCK; the LLM classification call
                # above deliberately ran WITHOUT the lock — see _process_item.
                with _STORAGE_LOCK:
                    update_frontmatter_field(
                        file_path=entry.file_path,
                        key="cefr",
                        value=cefr_level,
                    )
                    _update_index_cefr(entry.entry_id, cefr_level)
                logger.debug(
                    "CEFR classification for %s: %s (confidence=%.2f)",
                    entry.entry_id,
                    cefr_level,
                    precomputed.get("confidence", 0.0),
                )
            return

        # Determine language: use detected language, or fall back to "en"
        lang = getattr(item, "_detected_language", None) or item.language or "en"
        # Normalize: langdetect returns "zh-cn" etc. — take the base
        lang = lang.split("-")[0] if lang else "en"

        # Check if language is configured for CEFR
        if lang not in config.cefr.languages:
            return

        # Build model config from the effective LLM config
        model_config: dict[str, Any] = {}
        if config.cefr.model:
            model_config["model"] = config.cefr.model
        elif config.llm.provider and config.llm.model:
            model_config["model"] = config.llm.resolve_model()
        if config.llm.api_key:
            model_config["api_key"] = config.llm.api_key
        if config.llm.base_url:
            model_config["base_url"] = config.llm.base_url
        if config.llm.timeout:
            model_config["timeout"] = config.llm.timeout

        # Classify the text (title + content, truncated)
        text_for_classification = f"{item.title}\n\n{item.content}"[:3000]
        from autoinfo.cefr import classify_text  # noqa: PLC0415

        result = classify_text(
            text=text_for_classification,
            lang=lang,
            model_config=model_config,
        )

        cefr_level = result.get("cefr_level", "unknown")
        if cefr_level == "unknown":
            return
        if entry is None:
            # Concurrent phase — defer the storage writes to the post-storage
            # call (which needs the persisted entry).
            item._cefr_classification = {
                "cefr_level": cefr_level,
                "confidence": result.get("confidence", 0.0),
            }
            return

        from autoinfo.kb import update_frontmatter_field  # noqa: PLC0415

        with _STORAGE_LOCK:
            update_frontmatter_field(
                file_path=entry.file_path,
                key="cefr",
                value=cefr_level,
            )
            _update_index_cefr(entry.entry_id, cefr_level)
        logger.debug(
            "CEFR classification for %s: %s (confidence=%.2f)",
            entry.entry_id,
            cefr_level,
            result.get("confidence", 0.0),
        )
    except Exception as exc:
        logger.debug(
            "CEFR classification skipped for item %s: %s",
            getattr(item, "id", "?"),
            exc,
        )


# ---------------------------------------------------------------------------
# Processing pipeline
# ---------------------------------------------------------------------------


def _g3_llm_model(config: Config | None) -> str | None:
    """Resolve the production LLM model string for G3 relevance scoring.

    Issue #172: G3 must score with the CONFIGURED LLM (provider/model from
    the project config), not the hardcoded default model that has no API key
    in the deployment.  Returns ``config.llm.resolve_model()`` when a config
    declares a provider+model, else ``None`` (G3 keeps its own default).
    """
    if config is not None and config.llm:
        llm = config.llm
        if llm.provider and llm.model:
            return llm.resolve_model()
    return None


def _build_config_with_model(
    config: Config | None,
    model: str | None,
) -> Config | None:
    """Return a *config* copy with the LLM model overridden.

    When *model* contains a ``/`` it is treated as ``provider/model``;
    otherwise only the model name is replaced and the provider is kept
    from the original config (or left empty).

    An explicit *model* is a deliberate runtime override: per-task routing
    (``llm.tasks``) is disabled for the returned config so the override
    can never be re-clobbered by the extraction task resolution.
    """
    if model is None:
        return config

    from copy import deepcopy

    if config is not None:
        cfg = deepcopy(config)
    else:
        # Minimal config so LLMExtractor can resolve the model string
        from autoinfo.config import LLMConfig

        cfg = Config(llm=LLMConfig())

    if "/" in model:
        provider, model_name = model.split("/", 1)
        cfg.llm.provider = provider
        cfg.llm.model = model_name
    else:
        cfg.llm.model = model

    cfg.llm.tasks = {}

    return cfg


# ---------------------------------------------------------------------------
# Failed-item diagnostics writer
# ---------------------------------------------------------------------------


def _write_failed_item(
    failed_dir: Path,
    item: Item,
    result: QualityResult,
    gate: str,
) -> None:
    """Write blocked-item diagnostics to ``collections/<domain>/_failed/<item_id>.json``.

    Parameters
    ----------
    failed_dir : Path
        The ``collections/<domain>/_failed/`` directory (already created).
    item : Item
        The item that was blocked.
    result : QualityResult
        The quality gate result that caused the block.
    gate : str
        Gate identifier (e.g. ``"G0"``, ``"G4"``).
    """
    diagnostics: dict[str, Any] = {
        "item_id": item.id,
        "source_url": item.source_url,
        "gate": gate,
        "gate_result": {
            "passed": result.passed,
            "score": result.score,
            "details": result.details,
        },
        "item_snapshot": {
            "id": item.id,
            "source_name": item.source_name,
            "source_type": item.source_type,
            "source_url": item.source_url,
            "title": item.title,
            "domain": item.domain,
            "language": item.language,
            "collected_at": item.collected_at,
        },
    }
    failed_path = failed_dir / f"{item.id}.json"
    with open(failed_path, "w", encoding="utf-8") as fh:
        json.dump(diagnostics, fh, indent=2, ensure_ascii=False)
    logger.warning(
        "%s blocked item %s — diagnostics written to %s",
        gate,
        item.id,
        failed_path,
    )


def _resolve_gate_config(
    config: Config | None, domain: str
) -> dict[str, QualityGateConfig]:
    """Resolve the effective quality-gate config for *domain*.

    Precedence: defaults ← global ``quality_gates`` ← per-domain overrides.

    Issue #170: a project config with NO ``quality_gates`` (the init template
    only writes them for NEW projects) silently degrades G3 to lexical scoring,
    which rejects multilingual / weak-keyword-hit content and leaves the KB
    processing layer empty.  Issue #1028: a *partially* configured
    ``quality_gates`` (e.g. only G3) left every other gate unconfigured, so G4
    ran with ``retries=0`` (a single attempt).  Laying the documented defaults
    underneath means only unconfigured gates inherit them; an explicit user
    value — including ``retries: 0`` — always wins.
    """
    gate_config: dict[str, QualityGateConfig] = {}
    if config is None:
        # No config at all: gates resolve their own built-in defaults.
        return gate_config
    # Start with global quality_gates
    gate_config.update(config.quality_gates)
    # Override with domain-specific config
    for d in config.domains:
        if d.name == domain:
            gate_config.update(d.quality_gates)
            break
    return {**default_quality_gates(), **gate_config}


def run_processing(
    domain: str,
    model: str | None = None,
    topic: str | None = None,
    batch_size: int = 0,
    check_factual: bool = False,
    check_translation: bool = False,
    auto_promote: bool = False,
    resume_from: str | None = None,
    since_days: int = 0,
    newest_first: bool = False,
) -> ProcessResult:
    """Main processing pipeline.

    Steps
    -----
    1. Load cached items from ``collections/<domain>/``.
    2. If *batch_size* > 0, read SQLite progress to determine the starting
       index and only process up to *batch_size* items.
    3. For each item:
        a. LLM extraction  (call :meth:`LLMExtractor.extract`)
        b. Quality gates   (call :func:`run_quality_gates`; G3, and
                           optionally G4 factual consistency when
                           *check_factual* is set, and optionally G5
                           translation accuracy when *check_translation*
                           is set, plus CEFR classification run
                           concurrently post-extraction — see Step b1)
        c. KB storage      (call :meth:`KBStore.store_entry`)
       d. Per-item log    (model, duration, scores, flags, …)
    4. When *batch_size* > 0, persist the updated progress index.
    5. Return a :class:`ProcessResult` with summary stats (including
       ``processed_count``, ``remaining_count``, ``is_complete``).

    If an individual item fails at any step the pipeline **continues**
    to the next item — a single failure does not abort the run.

    Parameters
    ----------
    domain : str
        Domain to process (e.g. ``"medical-research"``).
    model : str, optional
        LLM model override (e.g. ``"deepseek/deepseek-chat"`` or
        ``"gpt-4o-mini"``).  When *model* contains a ``/`` it is parsed
        as ``provider/model``; otherwise the provider from the config is
        kept.
    topic : str, optional
        Topic name used to resolve keywords for the G3 relevance gate.
        When omitted the gate scores without keywords (always passes).
    batch_size : int, optional
        Max number of items to process in this run.  When 0 (default)
        all cached items are processed.  When > 0, progress is tracked
        in SQLite and subsequent calls pick up where the last call
        stopped.
    check_factual : bool, optional
        When ``True``, run the G4 factual consistency gate after G1-G3
        (requires an LLM call per item).  Defaults to ``False``.
    check_translation : bool, optional
        When ``True``, run the G5 translation accuracy gate after G4
        (requires an LLM call per item).  Defaults to ``False``.
    auto_promote : bool, optional
        When ``True``, each item that passes extraction + quality gates is
        automatically admission-checked via the curation gate and promoted
        to 03-Wiki when eligible (per-entry try/except — a rejection or
        unexpected failure never aborts the run; rejected items stay in
        02-Draft with a ``_failed/`` marker).  Defaults to ``False``.
    resume_from : str, optional
        Checkpoint/resume mode (R-A-01).  ``"auto"`` resumes from the
        persisted processing cursor — items already processed in an
        interrupted run are skipped and the remaining items are processed
        even when *batch_size* is 0.  ``"start"`` clears the cursor and
        reprocesses from the beginning.  ``None`` (default) keeps the legacy
        behaviour (cursor consulted only when *batch_size* > 0).  The one-shot
        migration seed (legacy position cursor → id ledger) is always derived
        from the default oldest-first walk of the full cache, never from the
        reordered or windowed list this run processes (#663).
    since_days : int, optional
        When > 0, only items collected within the last *since_days* days are
        loaded and processed; items whose collection time cannot be determined
        are kept.  Defaults to 0 (no window).
    newest_first : bool, optional
        When ``True``, cached items are ordered newest-first instead of the
        default oldest-first cache walk order.  Defaults to ``False``.

    Returns
    -------
    ProcessResult
        Aggregate result with per-item logs.
    """
    start_time = time.time()

    # -- Load configuration -------------------------------------------------
    config_path = get_config_path()
    config: Config | None = None
    if config_path is not None:
        config = load_config(config_path)

    # -- Load cached items --------------------------------------------------
    cached_items = load_cached_items(domain, since_days=since_days, newest_first=newest_first)
    total_items = len(cached_items)

    # -- Determine which items to process (batch vs full) --------------------
    new_index = 0
    if resume_from == "start":
        _reset_progress(domain)
    persist_cursor = batch_size > 0 or resume_from in ("auto", "start")
    use_cursor = batch_size > 0 or resume_from == "auto"
    if use_cursor:
        # AutoInfo#596 / BACKLOG B7: the cursor is anchored on stable item
        # ids, not on a position + snapshot count.  Collection adds cache
        # files every night, so a position cursor used to reset to zero on
        # every run (reprocessing the whole cache).  An id ledger makes the
        # cursor monotone: cached items are only "pending" when their id was
        # never marked processed, regardless of how the total changed.
        processed_ids = _read_processed_ids(domain)
        if not processed_ids:
            # One-shot migration seed: a pre-#596 domain has a legacy
            # position cursor but an empty id ledger.  The old semantics were
            # "the first N items in default cache order were processed", so
            # the seed prefix is re-derived from a DEFAULT walk (oldest-first,
            # no window).  Seeding from this run's list would betray
            # --newest-first (mark the newest items done) and --since-days
            # (mark the whole fresh window done) — AutoInfo#663.
            legacy = _read_progress(domain)
            legacy_index = int(legacy["last_processed_index"])
            if legacy_index > 0:
                if since_days == 0 and not newest_first:
                    seed_items = cached_items  # this list *is* the default walk
                else:
                    seed_items = load_cached_items(domain)
                seed_ids = [it.id for it in seed_items[:legacy_index]]
                _mark_processed(domain, seed_ids)
                processed_ids = set(seed_ids)

        pending = [it for it in cached_items if it.id not in processed_ids]
        effective_batch = batch_size if batch_size > 0 else len(pending)
        items_slice = pending[:effective_batch]
        processed_count = len(items_slice)
        cumulative_processed = total_items - len(pending) + processed_count
        remaining_count = len(pending) - processed_count
        is_complete = remaining_count == 0
        new_index = cumulative_processed
    else:
        items_slice = cached_items
        processed_count = total_items
        remaining_count = 0
        is_complete = True

    result = ProcessResult(
        domain=domain,
        total_items=total_items,
        processed_count=processed_count,
        remaining_count=remaining_count,
        is_complete=is_complete,
    )

    if not items_slice:
        result.duration_s = round(time.time() - start_time, 3)
        logger.info("No items to process for domain '%s'", domain)
        return result

    # -- Initialise components ----------------------------------------------
    proc_config = _build_config_with_model(config, model)

    extractor = LLMExtractor(config=proc_config)
    kb_store = KBStore(min_content_chars=MIN_KB_CONTENT_CHARS)

    # Load existing entries for G2 dedup checking
    # Convert SQLite dicts back to KBEntry objects for type safety.
    # Filter row dicts to only KBEntry's dataclass fields — SQLite may
    # return extra columns (created_at, cefr, etc.) that KBEntry doesn't
    # accept as constructor args.
    from dataclasses import fields as _dc_fields

    _KB_FIELDS = {f.name for f in _dc_fields(KBEntry)}  # noqa: N806
    existing_entries_raw = kb_store.list_entries(domain, limit=10000)
    existing_entries: list[KBEntry] = [
        KBEntry(**{k: v for k, v in row.items() if k in _KB_FIELDS}) for row in existing_entries_raw
    ]

    # Deserialize JSON fields (tags, custom_fields) stored as JSON strings in SQLite
    import json

    for i, row in enumerate(existing_entries_raw):
        tags = row.get("tags")
        cf = row.get("custom_fields")
        if isinstance(tags, str):
            existing_entries[i].tags = json.loads(tags)
        if isinstance(cf, str):
            existing_entries[i].custom_fields = json.loads(cf)

    # Resolve topic keywords from domain config (for G3)
    topic_keywords: list[str] = []
    if config and topic:
        for d in config.domains:
            if d.name == domain:
                for t in d.topics:
                    if t.name == topic:
                        topic_keywords = t.keywords
                        break
    elif config and not topic:
        # Issue #68: an omitted topic silently produced no keywords, so G3
        # degraded to 0 ("Relevance —/100" in every digest).  When the domain
        # HAS configured topics, fall back to the UNION of all their keyword
        # lists (dedup preserving order).  A domain with no topics at all
        # keeps topic_keywords=[] — the G3 empty-keywords→score-0 contract
        # (quality.py:818-835) is sacrosanct.
        for d in config.domains:
            if d.name == domain and d.topics:
                seen: set[str] = set()
                for t in d.topics:
                    for kw in t.keywords:
                        if kw not in seen:
                            seen.add(kw)
                            topic_keywords.append(kw)
                if topic_keywords:
                    logger.warning(
                        "topic omitted for domain '%s' — G3 topic_keywords "
                        "resolved from the union of %d configured topic(s) "
                        "(issue #68)",
                        domain,
                        len(d.topics),
                    )
                break

    # Resolve gate config: defaults ← global ← domain overrides (issues #170,
    # #1028 — a partial quality_gates block must not drop the other gates).
    gate_config: dict[str, QualityGateConfig] = _resolve_gate_config(config, domain)

    # Resolve the domain config for keyword auto-discovery (#179): toggle,
    # AUTO_ADDED cap and minimum candidate length.  Defaults (on / 100 / 2)
    # apply when the domain omits the fields, preserving pre-#179 behavior.
    domain_cfg: DomainConfig | None = None
    if config:
        for d in config.domains:
            if d.name == domain:
                domain_cfg = d
                break

    # Resolve source quality tiers from domain config (for G1 propagation)
    source_tiers: dict[str, int] = {}
    if config:
        for d in config.domains:
            if d.name == domain:
                for s in d.sources:
                    source_tiers[s.name] = s.quality_tier
                break

    # Resolve custom extract_fields from domain config
    extract_fields: list[str] | None = None
    if config:
        for d in config.domains:
            if d.name == domain and d.extract_fields:
                extract_fields = d.extract_fields
                break

    # -- Prepare _failed/ directory -----------------------------------------
    collections_path = Path("collections")
    failed_dir = collections_path / domain / "_failed"

    # -- Parallel processing setup (issue #136) ------------------------------
    llm_timeout: float | None = None
    if proc_config is not None and proc_config.llm is not None:
        llm_timeout = proc_config.llm.timeout

    worker_count = _resolve_process_workers()
    progress_enabled = _progress_enabled()

    # -- Process each item --------------------------------------------------
    def _process_item(item: Item) -> tuple[dict[str, Any], dict[str, Any]]:
        """Process one item end-to-end; returns (item_log, stats).

        Runs inside a worker thread: LLM extraction, quality gates and KB
        storage.  ``stats`` carries the deltas the caller aggregates into
        :class:`ProcessResult` on the main thread (no shared-state races).
        All per-item exceptions are caught here so a single failure never
        aborts the run.
        """
        item_start = time.time()
        item_log: dict[str, Any] = {
            "item_id": item.id,
            "title": item.title,
            "status": "ok",
        }
        stats: dict[str, Any] = {
            "token_usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "items_with_usage": 0,
            },
            "kb_entries_created": 0,
            "placeholders": 0,
            "degraded": 0,
            "passed_gates": 0,
            "extraction_failed": 0,
            "errors": [],
            "g0_blocked": 0,
            "pending": 0,
            "discovered": [],
            "logged": True,
        }

        try:
            # Step a0: G0 Schema Integrity — hard gate, runs BEFORE LLM
            # extraction to avoid wasting LLM calls on malformed items.
            g0_checker = G0SchemaIntegrity()
            g0_raw_config = gate_config.get("G0-SchemaIntegrity") if gate_config else None
            raw_dict = item.to_dict()
            if item.raw_data:
                raw_dict.update(item.raw_data)
            g0_check_result = g0_checker.check(raw_dict, None, g0_raw_config)

            if g0_check_result.details.get("action") == "block":
                failed_dir.mkdir(parents=True, exist_ok=True)
                _write_failed_item(failed_dir, item, g0_check_result, "G0")
                item_log["status"] = "g0_blocked"
                item_log["g0_reason"] = str(
                    g0_check_result.details.get("error", "Schema integrity check failed")
                )
                logger.warning(
                    "G0 blocked item %s — skipping extraction and storage",
                    item.id,
                )
                stats["g0_blocked"] = 1
                stats["logged"] = False
                return item_log, stats

            # Step a: LLM extraction (with custom schema if configured).
            # #863: the cost_attributes context keeps domain/item_id on the
            # cost_log row that the llm.call_with_fallback choke point writes;
            # metering here as well would double-count.
            with cost_attributes(domain=domain, item_id=item.id), agent_stage("extraction"):
                extraction = extractor.extract(item, schema=extract_fields)
            # Issue #1237: deterministic geo-fidelity repair — remove a
            # one-word country/demonym substitution the source does not name
            # BEFORE the gates and storage see it (G7 flags any residual).
            extraction = _ground_extraction_geo_claims(extraction, item)
            # Issue #1248: deterministic entity-attribution repair — resolve a
            # ``NameA (NameB)`` substitution to the name the source grounds
            # BEFORE the gates and storage see it.
            extraction = _ground_extraction_entity_attribution(extraction, item)
            # Aggregate token usage from this item.  The cost_log row itself
            # is written once by the llm.call_with_fallback choke point
            # (#863) — billing / budget-alert / cost-dashboard tools query it
            # after processing completes.
            if extraction.usage:
                for k in ("prompt_tokens", "completion_tokens", "total_tokens"):
                    stats["token_usage"][k] += extraction.usage.get(k, 0)
                stats["token_usage"]["items_with_usage"] += 1
            item_log["tl_dr_length"] = len(extraction.tl_dr)
            item_log["key_points_count"] = len(extraction.key_points)
            item_log["relevance_score"] = extraction.relevance_score

            # Detect extraction failure: empty tl_dr + no key points + no entities + score 0
            extraction_failed = (
                not extraction.tl_dr
                and not extraction.key_points
                and not extraction.entities
                and extraction.relevance_score == 0.0
            )
            item_log["extraction_failed"] = extraction_failed
            if extraction_failed:
                # #750: an empty extraction is a run-level failure, not a
                # silent success. The entry is still stored and the ledger
                # still marks the item processed (retrying cannot repair a
                # missing credential), but the run must exit 2 so schedulers
                # and MCP callers can see it.
                stats["extraction_failed"] = 1
                stats["errors"].append(
                    {
                        "item_id": item.id,
                        "error": (
                            "LLM extraction returned an empty result "
                            "(missing credentials, unreachable endpoint, or "
                            "unparseable response); entry was indexed with "
                            "an empty summary"
                        ),
                        "error_type": "ExtractionFailed",
                    }
                )
                logger.warning(
                    "LLM extraction returned empty result for item %s — "
                    "entry will be indexed with empty summary",
                    item.id,
                )

            # Step a1: language detection — moved ahead of the post-extraction
            # gates because the CEFR classification task (run concurrently
            # below) needs the detected language.  Detection is pure and
            # deterministic; item.language is still only ASSIGNED at its
            # original position (after the gates) so gate inputs that read it
            # (G5's source_lang) are bit-identical to the serial flow.
            text_for_lang = f"{item.title} {item.content}"
            detected_lang = detect_language(text_for_lang)
            item._detected_language = detected_lang

            # Step b: quality gates.  G1/G1-ToS/G2 are deterministic (no LLM)
            # and run inline via run_quality_gates.  G3 (LLM relevance) runs
            # concurrently with G4/G5/CEFR below — but only when there is
            # another post-extraction task to overlap with.  When there is
            # not, the serial call keeps the full gate config and its G3
            # result is authoritative, preserving the pre-parallelization
            # contract (e.g. a mocked G3 archive action).
            item_source_config: dict[str, Any] = {}
            if item.source_name in source_tiers:
                item_source_config = {"quality_tier": source_tiers[item.source_name]}
            run_concurrent_g3 = (
                (check_factual and bool(extraction.tl_dr))
                or check_translation
                or (config is not None and config.cefr.enabled)
            )
            quality_results = run_quality_gates(
                item,
                context={
                    "source_config": item_source_config,
                    "existing_entries": existing_entries,
                    "topic_keywords": topic_keywords,
                },
                gate_config=gate_config,
                llm_timeout=llm_timeout,
                # Issue #173: the SERIAL G3 path (default CLI, no
                # --check-factual) must score with the configured production
                # LLM too — not the dead default model with no key.
                llm_model=_g3_llm_model(proc_config),
                # Issue #583: G0 already decided above; never re-run it.
                precomputed={"G0-SchemaIntegrity": g0_check_result},
                # Issue #1019: when G3 runs concurrently below it owns the
                # gate — skip it here entirely instead of computing a
                # throwaway lexical score and popping the result afterwards
                # (which scored every item twice and paid the LLM cost twice).
                skip_gates={"G3-RelevanceScoring"} if run_concurrent_g3 else None,
            )

            # Step b1: post-extraction concurrent gates — G4 (when enabled),
            # G5 (when enabled), the CEFR LLM classification and G3 (when
            # another task exists to overlap with) depend only on the
            # extraction output and run CONCURRENTLY with a per-item sub-task
            # cap (default 4) so total in-flight stays bounded at process
            # workers × sub-task cap; each gate's LLM call additionally
            # serializes through the shared per-provider semaphore in
            # llm.call_with_fallback.  The pool is created via the
            # module-qualified class (NOT the imported ``ThreadPoolExecutor``
            # name) so tests that patch the outer pool's class are
            # unaffected.
            sub_tasks: list[tuple[str, Callable[[], Any]]] = []

            if check_factual and extraction.tl_dr:

                def _run_g4() -> QualityResult:
                    try:
                        g4_gate_config = (
                            gate_config.get("G4-SummaryFactual") if gate_config else None
                        )
                        # Issue #195: model="" lets the gate resolve the
                        # deployment judgment model (llm.judgment_model →
                        # llm.model → loud error); never a code constant.
                        g4 = G4FactualConsistency(
                            model="",
                            json_mode=proc_config.llm.json_mode if proc_config else False,
                            timeout=llm_timeout,
                        )
                        return g4.check(item, extraction, gate_config=g4_gate_config)
                    except Exception as exc:
                        logger.warning("G4 factual check failed for item %s: %s", item.id, exc)
                        return QualityResult(
                            gate_name="G4-SummaryFactual",
                            passed=False,
                            flagged=True,
                            # Issue #195: wrapper exception = could not judge.
                            judged=False,
                            details={
                                "contradiction": None,
                                "explanation": str(exc),
                            },
                        )

                sub_tasks.append(("G4-SummaryFactual", _run_g4))

            if check_translation:
                # Augmentation approach: deterministic gates 1-4 as fast
                # pre-check, LLM judge (gate 5) as composite final gate only
                # if pre-checks pass.  Falls back to single-LLM-check path if
                # the 5-gate pipeline fails.
                def _run_g5() -> QualityResult:
                    terminology_dict: dict[str, Any] = {}
                    if config:
                        for d in config.domains:
                            if d.name == domain:
                                terminology_dict = getattr(d, "terminology", {}) or {}
                                break
                    json_mode = proc_config.llm.json_mode if proc_config else False
                    try:
                        return check_translation_accuracy(
                            item,
                            extraction,
                            terminology_dict=terminology_dict,
                            json_mode=json_mode,
                            timeout=llm_timeout,
                            judge=llm_judge,
                        )
                    except Exception as exc:
                        logger.warning(
                            "G5 5-gate pipeline failed for item %s: %s — "
                            "falling back to single-LLM-check path",
                            item.id,
                            exc,
                        )
                        try:
                            g5 = G5TranslationAccuracy(model="", timeout=llm_timeout)
                            return g5.check(item, extraction)
                        except Exception as single_exc:
                            logger.warning(
                                "G5 fallback also failed for item %s: %s",
                                item.id,
                                single_exc,
                            )
                            return QualityResult(
                                gate_name="G5-TranslationAccuracy",
                                passed=False,
                                flagged=True,
                                judged=False,
                                details={
                                    "faithful": None,
                                    "explanation": str(single_exc),
                                    "issues": [],
                                },
                            )

                sub_tasks.append(("G5-TranslationAccuracy", _run_g5))
            if config is not None and config.cefr.enabled:

                def _run_cefr() -> None:
                    # The LLM classification runs concurrently; the storage
                    # write happens post-storage, under _STORAGE_LOCK, inside
                    # _classify_entry_cefr (see its contract).
                    try:
                        _classify_entry_cefr(None, item, config)
                    except Exception as exc:
                        # Preserve the serial-flow contract: a CEFR failure
                        # is recorded as an item error but never aborts
                        # storage.
                        logger.warning(
                            "CEFR classification failed for item %s: %s",
                            item.id,
                            exc,
                        )
                        item_log["status"] = "error"
                        stats["errors"].append({"item_id": item.id, "error": str(exc)})

                sub_tasks.append(("cefr", _run_cefr))
            if sub_tasks:
                # G3 joins the concurrent phase only when there is another
                # post-extraction task to overlap with (see Step b above);
                # otherwise the serial G3 result stays authoritative.
                def _run_g3() -> QualityResult:
                    g3_config = gate_config.get("G3-RelevanceScoring") if gate_config else None
                    threshold = 30
                    if g3_config is not None and g3_config.threshold is not None:
                        threshold = int(g3_config.threshold)
                    # Issue #172: G3 must score with the CONFIGURED production
                    # LLM (same provider/model the digest/report synthesis
                    # uses) — the previous default model had no key locally,
                    # so every LLM call failed and silently neutral-passed at
                    # score=50 (46/46 items flat 50, relevance filtering dead).
                    g3_model = _g3_llm_model(proc_config)
                    try:
                        g3 = G3RelevanceScoring(model=g3_model, timeout=llm_timeout)
                        return g3.check(item, topic_keywords, threshold, g3_config)
                    except Exception as exc:
                        # Issue #1019: match the serial G3 contract — an LLM
                        # failure degrades to lexical scoring instead of
                        # failing the whole item.
                        logger.warning(
                            "G3 relevance check failed for item %s: %s — "
                            "falling back to lexical scoring",
                            item.id,
                            exc,
                        )
                        fallback = G3RelevanceScoring(model="", timeout=llm_timeout).check(
                            item, topic_keywords, threshold, None
                        )
                        # Carry the degradation back with the result itself
                        # (the worker thread never mutates shared state); the
                        # main thread aggregates it into stats["degraded"].
                        fallback.details["degraded"] = True
                        return fallback

                sub_tasks.append(("G3-RelevanceScoring", _run_g3))
            # Step b2: run the concurrent gates and emit their results in
            # canonical G0→G5 order regardless of completion order.
            if sub_tasks:
                gate_outcomes: dict[str, Any] = {}
                with concurrent.futures.ThreadPoolExecutor(
                    max_workers=min(_resolve_subtask_cap(), len(sub_tasks)),
                    thread_name_prefix="gate",
                ) as pool:
                    futures = {pool.submit(fn): name for name, fn in sub_tasks}
                    for fut in as_completed(futures):
                        gate_outcomes[futures[fut]] = fut.result()
                g3_result = gate_outcomes.get("G3-RelevanceScoring")
                if g3_result is not None:
                    quality_results["G3-RelevanceScoring"] = g3_result
                    if g3_result.details.get("degraded"):
                        # G3 fell back to lexical scoring: counted separately,
                        # never as a failed item.
                        stats["degraded"] += 1
                        item_log["g3_degraded"] = True
                g4_result = gate_outcomes.get("G4-SummaryFactual")
                if g4_result is not None:
                    quality_results["G4-SummaryFactual"] = g4_result
                    # G4 hard gate: anything that is not an explicit "no
                    # contradiction" verdict fails closed and skips storage
                    # (a contradiction, an unjudged response, or an exception
                    # — G4 writes its own diagnostics to _failed/ internally).
                    if not g4_result.passed:
                        item_log["status"] = "g4_blocked"
                        logger.warning(
                            "G4 blocked item %s — skipping storage",
                            item.id,
                        )
                        stats["logged"] = False
                        return item_log, stats
                g5_result = gate_outcomes.get("G5-TranslationAccuracy")
                if g5_result is not None:
                    quality_results["G5-TranslationAccuracy"] = g5_result

            # G7 — deterministic entity/number fact consistency.  No LLM, no
            # network, so it runs on every processed item; soft/flag-only by
            # default (config `quality_gates.G7` can raise the action to
            # "block", which then skips storage like the G4 hard gate).
            g7_config = gate_config.get("G7-EntityFactConsistency") if gate_config else None
            g7_result = G7EntityFactConsistency().check(item, extraction, gate_config=g7_config)
            quality_results["G7-EntityFactConsistency"] = g7_result
            if g7_result.flagged and g7_result.details.get("action") == "block":
                item_log["status"] = "g7_blocked"
                logger.warning(
                    "G7 blocked item %s — unsupported claims: %s",
                    item.id,
                    g7_result.details.get("unsupported_claims"),
                )
                stats["logged"] = False
                return item_log, stats

            # Issue #1017: a gate configured with ``action: skip`` means "do not
            # store this item".  G1/G1-ToS/G2 report that verdict in
            # ``details["action"]``; honour it here — before Step c storage —
            # so the configuration actually does something.  Only a gate that
            # WITHHELD a pass can skip the item: passing results also echo the
            # configured action (e.g. G2 annotates unique items with the dedup
            # action), and those must keep flowing to storage.  G4/G7 ``block``
            # keep their own statuses above (unchanged), and the default
            # G1/G2 ``flag`` action keeps storing items.
            for skip_gate, result in quality_results.items():
                if not result.passed and str(result.details.get("action") or "") == "skip":
                    item_log["status"] = "gate_skipped"
                    item_log["skip_gate"] = skip_gate
                    logger.info(
                        "gate %s returned action=skip for item %s — skipping storage",
                        skip_gate,
                        item.id,
                    )
                    stats["logged"] = False
                    return item_log, stats

            g1 = quality_results.get("G1-SourceAuthority")
            g2 = quality_results.get("G2-Dedup")
            g3 = quality_results.get("G3-RelevanceScoring")

            item_log["g1_flagged"] = g1.flagged if g1 else False
            item_log["g2_passed"] = g2.passed if g2 else True
            item_log["g3_passed"] = g3.passed if g3 else True
            item_log["g3_score"] = g3.score if g3 else 0.0

            # Count how many gates passed (G1 always passes, G2+G3 matter)
            gates_passed = 0
            if g2 is not None and g2.passed:
                gates_passed += 1
            if g3 is not None and g3.passed:
                gates_passed += 1
            # G1 is advisory-only — always counted as passed
            if g1 is not None and g1.passed:
                gates_passed += 1

            # Log G4 if it ran
            g4_result = quality_results.get("G4-SummaryFactual")
            if g4_result is not None:
                item_log["g4_flagged"] = g4_result.flagged
                item_log["g4_contradiction"] = g4_result.details.get("contradiction")

            # Log G5 if it ran
            g5_result = quality_results.get("G5-TranslationAccuracy")
            if g5_result is not None:
                item_log["g5_flagged"] = g5_result.flagged
                item_log["g5_faithful"] = g5_result.details.get("faithful")
                item_log["g5_composite_score"] = g5_result.details.get("composite_score")

            # Log G7 (deterministic entity/number fact consistency)
            g7_log = quality_results.get("G7-EntityFactConsistency")
            if g7_log is not None:
                item_log["g7_flagged"] = g7_log.flagged
                item_log["g7_unsupported_claims"] = g7_log.details.get("unsupported_claims", [])

            # Step c0: Language detection — assign the language detected ahead
            # of the concurrent gates (Step a1).  Gates run before this
            # assignment, exactly as in the serial flow.
            item.language = detected_lang
            item_log["language"] = detected_lang

            # Step c: KB storage — store all items (quality gates are
            # advisory). Duplicates get marked in their frontmatter.
            if g2 is not None and not g2.passed:
                item_log["status"] = "duplicate"
                item_log["detail"] = str(g2.details.get("matched_by", "unknown"))

            # Issue #295: bounded retry on transient SQLite lock contention
            # (external writer) — a "database is locked" OperationalError is
            # retried with a short jittered backoff; non-lock errors surface
            # immediately.  On retry exhaustion the original error propagates
            # to the except handler below (item logged + counted as today).
            entry = _store_entry_with_retry(
                kb_store,
                item,
                extraction,
                quality_results,
                topic_keywords=topic_keywords,
            )
            if entry is None:
                # Issue #182: entry rejected by KB (content too short) —
                # skip it; do not crash or count it as created.
                item_log["status"] = "rejected"
                item_log["detail"] = "content below minimum length"
                return item_log, stats
            # M1T14: keep in-memory entry trace_id in sync with item (store_entry
            # already persists item.trace_id to KBEntry + frontmatter in kb.py)
            if not entry.trace_id:
                entry.trace_id = item.trace_id
            item_log["entry_id"] = entry.entry_id
            # #1053: kb_entries_created keeps its original meaning — entries
            # actually written to the KB, placeholders included (Owner
            # decision 2026-12-09: failed items are still stored and marked
            # processed).  A placeholder is *additionally* counted so callers
            # can derive usable_entries without changing that contract.
            stats["kb_entries_created"] += 1
            if extraction_failed:
                stats["placeholders"] += 1

            # Step c1: Auto-promotion (T6) — admission-checked, best-effort.
            # Only items that passed all quality gates (G1+G2+G3) qualify;
            # each promotion attempt is isolated so a rejection or an
            # unexpected failure never aborts the pipeline.
            if auto_promote and gates_passed == 3:
                item_log["auto_promote_attempted"] = True
                try:
                    with _STORAGE_LOCK:
                        draft_entry = kb_store.create_kb_draft(
                            raw_ids=[entry.entry_id],
                            title=item.title,
                            summary=extraction.tl_dr if extraction else "",
                            tags=item.topic_tags,
                        )
                        kb_store.promote_kb_draft(
                            draft_id=draft_entry.entry_id,
                            config=config,
                            caller="process",
                        )
                    item_log["auto_promoted"] = True
                    item_log["promoted_entry_id"] = draft_entry.entry_id
                except PromotionRejected as exc:
                    item_log["auto_promoted"] = False
                    item_log["promotion_rejected"] = [str(r) for r in exc.reasons]
                    logger.warning(
                        "Auto-promotion rejected for item %s: %s",
                        item.id,
                        exc,
                    )
                except Exception as exc:
                    item_log["auto_promoted"] = False
                    item_log["promotion_error"] = str(exc)
                    logger.warning(
                        "Auto-promotion failed for item %s: %s",
                        item.id,
                        exc,
                    )

            # Step c2: CEFR persistence — the LLM classification already ran
            # concurrently with the gates (Step b1); only the storage writes
            # (frontmatter + SQLite index) remain and they stay under
            # _STORAGE_LOCK, internally (see _classify_entry_cefr).  When the
            # concurrent classification found nothing to persist there is no
            # stash and nothing is written.
            if config is not None and config.cefr.enabled:
                if getattr(item, "_cefr_classification", None) is not None:
                    _classify_entry_cefr(entry, item, config)

            # Step d: Knowledge graph — store entities & discover relations
            if extraction and extraction.entities:
                with _STORAGE_LOCK:
                    kg_result = kb_store.store_entities(
                        entry_id=entry.entry_id,
                        domain=domain,
                        entities=extraction.entities,
                    )
                item_log["entities_indexed"] = kg_result["entities_indexed"]
                item_log["relations_discovered"] = kg_result["relations_discovered"]

            # Step e: Keyword auto-discovery — extract new keywords from LLM
            # response.  The YAML writes are deferred to the caller (main
            # thread) because KeywordsFile is not thread-safe.
            discovered: list[str] = []
            if extraction:
                min_len = domain_cfg.auto_keyword_min_length if domain_cfg else 2
                # Collect entity names as keyword candidates
                for entity in extraction.entities:
                    name = entity.get("name", "").strip().lower()
                    if _is_valid_discovery_keyword(name, min_length=min_len):
                        discovered.append(name)
                # Collect key-point phrases as keyword candidates
                for kp in extraction.key_points:
                    words = [w.strip().lower() for w in kp.split() if len(w.strip()) > 2]
                    # Use short phrases (2-4 words) as single keywords
                    for i in range(len(words)):
                        w = words[i]
                        if _is_valid_discovery_keyword(w, min_length=min_len):
                            discovered.append(w)
                    for n in (2, 3):
                        phrases = [" ".join(words[i : i + n]) for i in range(len(words) - n + 1)]
                        for p in phrases:
                            if _is_valid_discovery_keyword(p, min_length=min_len):
                                discovered.append(p)

            if discovered:
                # Deduplicate and defer the writes
                seen: set[str] = set()
                pending: list[tuple[str, str]] = []
                for kw in discovered:
                    if kw not in seen:
                        seen.add(kw)
                        pending.append((kw, item.source_name))
                stats["discovered"] = pending
                item_log["keywords_discovered"] = len(seen)

            # Track items that passed all gates
            # #1053: an item whose extraction came back empty is not a pass —
            # gates are advisory and can pass on an empty summary. Counting it
            # here made `processed == passed + failed` impossible to hold.
            if gates_passed == 3 and not extraction_failed:
                stats["passed_gates"] += 1

        except AgentAnswerPending as exc:
            # BYOM (#1310): no answer for this request yet — the item is
            # pending, never stored, never counted as a failure.
            item_log["status"] = "pending"
            item_log["req_id"] = exc.req_id
            stats["pending"] = 1
        except Exception as exc:
            # Issue #725: log the traceback (logger.exception, not just str(exc))
            # so the failing call site is identifiable from the log alone, and
            # record the exception class next to the message — single-item
            # dirty data was previously indistinguishable from a broken chain.
            logger.exception(
                "Processing failed for item %s: %s: %s", item.id, type(exc).__name__, exc
            )
            item_log["status"] = "error"
            item_log["error"] = str(exc)
            item_log["error_type"] = type(exc).__name__
            stats["errors"].append(
                {"item_id": item.id, "error": str(exc), "error_type": type(exc).__name__}
            )

        item_log["duration_s"] = round(time.time() - item_start, 3)
        return item_log, stats

    # -- Dispatch items to the worker pool -----------------------------------
    total_to_process = len(items_slice)
    with ThreadPoolExecutor(max_workers=worker_count, thread_name_prefix="process") as pool:
        futures = {pool.submit(_process_item, item): idx for idx, item in enumerate(items_slice)}
        logs_by_index: dict[int, dict[str, Any]] = {}
        logged_by_index: dict[int, bool] = {}
        completed = 0
        kf = KeywordsFile()
        for future in as_completed(futures):
            idx = futures[future]
            try:
                item_log, stats = future.result()
            except Exception as exc:  # safety net — _process_item catches all
                logger.error("Unexpected worker failure for item index %d: %s", idx, exc)
                item_log = {
                    "item_id": str(idx),
                    "title": "unknown",
                    "status": "error",
                    "error": str(exc),
                }
                stats = {
                    "token_usage": {
                        "prompt_tokens": 0,
                        "completion_tokens": 0,
                        "total_tokens": 0,
                        "items_with_usage": 0,
                    },
                    "kb_entries_created": 0,
                    "placeholders": 0,
                    "degraded": 0,
                    "passed_gates": 0,
                    "errors": [{"item_id": str(idx), "error": str(exc)}],
                    "g0_blocked": 0,
                    "pending": 0,
                    "discovered": [],
                    "logged": True,
                }
            logs_by_index[idx] = item_log
            logged_by_index[idx] = bool(stats.get("logged", True))
            completed += 1

            if persist_cursor and item_log.get("status") not in ("error", "pending"):
                # Durable, per-item cursor advance (AutoInfo#596): record the
                # id the moment its processing settles, so a run killed by an
                # external timeout keeps the work it already finished.  An item
                # whose handling raised an uncaught exception is surfaced as
                # ``status="error"`` and deliberately left unmarked, so the next
                # run retries it instead of silently sinking it.
                _mark_processed(domain, [items_slice[idx].id])

            # -- Aggregate per-item stats on the main thread (no races) ------
            for k in ("prompt_tokens", "completion_tokens", "total_tokens"):
                result.token_usage[k] += stats["token_usage"][k]
            result.token_usage["items_with_usage"] += stats["token_usage"]["items_with_usage"]
            result.kb_entries_created += stats["kb_entries_created"]
            result.placeholders += stats["placeholders"]
            result.degraded += stats["degraded"]
            result.passed_gates += stats["passed_gates"]
            result.extraction_failed += stats["extraction_failed"]
            result.errors.extend(stats["errors"])
            result.g0_blocked += stats["g0_blocked"]
            result.pending += stats["pending"]

            # Keyword auto-discovery writes (single-threaded — file I/O).
            # Toggle + cap (#179): when disabled nothing is written; once the
            # domain's AUTO_ADDED count reaches the cap, further new keywords
            # are skipped (never an error).
            discovery_enabled = domain_cfg.auto_keyword_discovery if domain_cfg else True
            max_auto = domain_cfg.max_auto_keywords if domain_cfg else 100
            if discovery_enabled and stats["discovered"]:
                entries = kf.load(domain)
                existing = {e.keyword: e for e in entries}
                auto_count = sum(1 for e in entries if e.state == KeywordState.AUTO_ADDED)
                for kw, source_name in stats["discovered"]:
                    current = existing.get(kw)
                    if current is None:
                        if auto_count >= max_auto:
                            continue
                        auto_count += 1
                    elif current.state != KeywordState.AUTO_ADDED:
                        # Re-adding a non-AUTO_ADDED keyword flips it to
                        # AUTO_ADDED, which consumes cap budget too.
                        if auto_count >= max_auto:
                            continue
                        auto_count += 1
                    try:
                        stored = kf.add_keyword(
                            domain=domain,
                            keyword=kw,
                            state=KeywordState.AUTO_ADDED,
                            source=f"auto-discovery:{source_name}",
                        )
                    except Exception:
                        logger.debug("Failed to add discovered keyword '%s':", kw, exc_info=True)
                        continue
                    existing[kw] = stored

            # Per-item progress output — flushed so it survives a killed run
            if progress_enabled:
                title = str(item_log.get("title") or "untitled")[:60]
                dur = item_log.get("duration_s", 0.0)
                print(f"[{completed}/{total_to_process}] processed '{title}' ({dur}s)", flush=True)

        # Preserve input order; g0/g4-blocked items are excluded (matching
        # the historical sequential loop where ``continue`` skipped the log).
        result.per_item_logs = [
            logs_by_index[i] for i in range(total_to_process) if logged_by_index.get(i, True)
        ]

    # -- Persist progress (batch/resume mode) -------------------------------
    if persist_cursor:
        _write_progress(domain, new_index, total_items)

    result.duration_s = round(time.time() - start_time, 3)

    # BYOM (#1310): record who produced agent-engine answers (E2 criterion).
    if agent_engine_enabled(config):
        result.prov = agent_provenance()
        try:
            prov_path = Path(str(result.prov["answers_path"])).parent / "prov.json"
            prov_path.parent.mkdir(parents=True, exist_ok=True)
            prov_path.write_text(
                json.dumps(result.prov, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            logger.warning("Could not write BYOM provenance sidecar: %s", exc)

    # -- Summary ------------------------------------------------------------
    g4_count = sum(1 for log in result.per_item_logs if log.get("g4_flagged") is not None)
    g5_count = sum(1 for log in result.per_item_logs if log.get("g5_flagged") is not None)
    g7_count = sum(1 for log in result.per_item_logs if log.get("g7_flagged") is not None)
    logger.info(
        "Processing complete: %d items → %d passed G1-G3 → %d KB entries created "
        "(batch=%d, remaining=%d, g4_checked=%d, g5_checked=%d, g7_checked=%d)",
        result.total_items,
        result.passed_gates,
        result.kb_entries_created,
        result.processed_count,
        result.remaining_count,
        g4_count,
        g5_count,
        g7_count,
    )

    # -- Auto-verify: compare expected entries vs KB store count ----------
    if result.kb_entries_created > 0:
        try:
            actual_count = kb_store.count_entries()  # total across all domains
            if actual_count < result.kb_entries_created:
                logger.warning(
                    "KB count mismatch: expected %d entries, SQLite returned %d. "
                    "Run 'autoinfo kb reindex --domain %s' to rebuild the index.",
                    result.kb_entries_created,
                    actual_count,
                    domain,
                )
        except Exception as verr:
            logger.debug("KB verification skipped: %s", verr)

    return result


def get_processing_progress(domain: str) -> dict[str, Any]:
    """Return the current processing progress for *domain*.

    Parameters
    ----------
    domain : str
        Domain to query.

    Returns
    -------
    dict
        Keys: ``total_items``, ``processed_count``, ``remaining_count``,
        ``is_complete``.  When no progress has been recorded or all items
        are done, ``is_complete`` is ``True``.
    """
    progress = _read_progress(domain)
    total = progress["total_items"]
    processed = progress["last_processed_index"]
    remaining = total - processed
    is_complete = total == 0 or processed >= total
    return {
        "total_items": total,
        "processed_count": processed,
        "remaining_count": remaining,
        "is_complete": is_complete,
    }
