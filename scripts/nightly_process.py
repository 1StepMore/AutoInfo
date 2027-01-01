#!/usr/bin/env python3
"""Backlog-triggered AutoInfo processing stage for the nightly batch (#554).

The nightly batch used to go straight from ``collect`` to ``nightly_gap.py``.
Collect only writes cache files under ``collections/``; processing is the step
that turns those cache files into knowledge-base entries.  Without it entries
can stay flat for weeks even while the cache grows.

Running the LLM-heavy process stage for every domain every night is expensive,
so this script computes a per-domain backlog and only invokes ``autoinfo
process`` when the backlog reaches a per-domain threshold (AutoInfo#722)::

    effective_min = max(1, min(--min-backlog, 7-day daily average of new items))

``--min-backlog-mode dynamic`` (default) applies that low-volume-aware
threshold; ``fixed`` restores the pre-#722 behaviour where ``--min-backlog``
is used verbatim.  A low-volume domain with a positive backlog is additionally
forced due when its last successful processing is at least two days old, so a
tiny-but-real backlog cannot starve forever.  ``--min-backlog`` therefore
remains an upper bound, never a lower bound, in dynamic mode.

Backlog definition::

    backlog = cached item ids in the window - ids in the processing_items ledger

The cursor is intentionally read from the same ``autoinfo.db`` /
``processing_items`` ledger that the process CLI maintains.  Ledger rows without
a completion timestamp do not count (AutoInfo#722), and the subtraction is a
**set difference of item ids**, not row counts: a lifetime ledger total is not
commensurable with a rolling window of cached files (#734).  A missing DB,
missing table, or empty ledger means "ledger unavailable" and therefore the
legacy ``cached - processed`` subtraction is used instead (pre-#596 projects).

The stage runs under a hard total budget (#596): ``--max-seconds`` (default
2400) is shared fairly across the due domains, so the lane returns inside the
systemd window and cannot eat the next stage's time.  When ``--batch-size`` is
left at 0 the per-domain item cap is derived from that fair share and
``--seconds-per-item`` (default 40 s, measured on the 2026-10-21 backlog), which
keeps a subprocess from being killed mid-item.  A domain that no longer fits is
reported as ``skipped_budget`` instead of being started anyway.
``--max-seconds 0`` disables the budget for manual / backlog runs.

A domain that exits 0 without advancing its ledger while a backlog remains is
reported as ``stalled`` (row field plus a WARNING) instead of a silent success
— the failure mode behind #722.

#596 also left processing oldest-first, so a nightly run with a budget only
ever reached stale entries.  ``--since-days N`` restricts the backlog (and the
subprocess) to items collected within the last N days, and ``--newest-first``
processes the newest cached items first; both default to off.

Recommended nightly posture (#663): pass ``--since-days 7 --newest-first``.
The default walk is oldest-first, so a budgeted run without them digests the
years-deep historical backlog at 4-15 items per night and the fresh content
sits at the tail forever — that ordering is what produced the 18/21-domain
LATE_COLLECT matrix finding.  Historical backlog beyond the window is then
explicitly not processed per night; digest it with a manual unlimited-budget
run (``--max-seconds 0``) instead.  Both flags are safe against pre-#596
domains: the one-shot migration seed in ``run_processing`` always derives its
prefix from the default oldest-first walk of the full cache (AutoInfo#663),
so a ``--newest-first`` run can no longer mark the fresh window as already
done.

Engine selection (#1329):
    The default engine is ``agent`` (BYOM, zero provider keys).  For each due
    domain this script runs ``scripts/byom_loop.py``: ``autoinfo process
    --engine agent`` exits 4 (pending) when the plan has unanswered requests,
    the harness (default ``deveco``) writes answers, and the loop re-runs until
    rc 0 or ``--byom-max-rounds``.  ``--engine llm`` keeps the legacy direct
    ``autoinfo process`` path (the E4 fallback), now passing ``--engine llm``
    explicitly.  Provenance is written per domain by the loop to
    ``.autoinfo/byom/provenance.jsonl``.

Exit codes:
    0  all selected domains processed successfully, or nothing was due
    1  at least one selected domain failed
    2  usage or environment error

The result is machine-readable JSON plus a short Markdown table.  The nightly
batch records this step separately from collect/gap so an LLM failure is
visible without hiding the freshness report.
"""

from __future__ import annotations

import argparse
import json
import logging
import sqlite3
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterator

REPO = Path(__file__).resolve().parent.parent
DEFAULT_DOMAINS_DIR = REPO / "src" / "autoinfo" / "data" / "domains"
DEFAULT_COLLECTIONS = REPO / "collections"
DEFAULT_DB = REPO / "autoinfo.db"
DEFAULT_MIN_BACKLOG = 20
DEFAULT_MIN_BACKLOG_MODE = "dynamic"
DEFAULT_TIMEOUT = 7200
DEFAULT_MAX_SECONDS = 2400
DEFAULT_SECONDS_PER_ITEM = 40
DEFAULT_ENGINE = "agent"
DEFAULT_BYOM_MAX_ROUNDS = 8
DEFAULT_BYOM_HARNESS = "deveco"
DEFAULT_BYOM_MODEL = "deveco/DeepSeek-V4.1-Flash-1214"
DYNAMIC_WINDOW_DAYS = 7
FLOOR_STALE_DAYS = 2
SCHEMA = "autoinfo-nightly-process/1"

logger = logging.getLogger("autoinfo.nightly_process")


@dataclass(frozen=True)
class ProcessRequest:
    """One planned ``autoinfo process`` invocation."""

    domain: str
    repo: Path
    timeout_s: int
    batch_size: int = 0
    since_days: int = 0
    newest_first: bool = False


Runner = Callable[[ProcessRequest], tuple[int, float]]


def domain_names(domains_dir: Path) -> list[str]:
    """Return configured domains (directories with a ``sources.yaml``)."""
    if not domains_dir.is_dir():
        return []
    return sorted(
        d.name for d in domains_dir.iterdir() if d.is_dir() and (d / "sources.yaml").is_file()
    )


def _iter_cached_item_paths(
    collections: Path, domain: str, since_days: int = 0
) -> Iterator[Path]:
    """Yield usable cached item paths for one domain (see ``count_cached_items``)."""
    root = collections / domain
    if not root.is_dir():
        return

    cutoff: date | None = None
    if since_days > 0:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=since_days)).date()

    for path in root.rglob("*.json"):
        rel_parts = path.relative_to(root).parts
        if path.name.startswith("_"):
            continue
        if any(part.startswith("_") for part in rel_parts[:-1]):
            continue
        if cutoff is not None:
            try:
                parent_date = date.fromisoformat(path.parent.name)
            except ValueError:
                parent_date = None
            if parent_date is not None and parent_date < cutoff:
                continue
        yield path


def count_cached_items(collections: Path, domain: str, since_days: int = 0) -> int:
    """Count usable cached item JSON files for one domain.

    Mirrors the loader's conventions: ``_runs.json`` and paths under a
    directory whose name starts with ``_`` are bookkeeping, not items.
    With *since_days* > 0, files under a date-named directory older than that
    window are skipped; non-date directories never filter a file out.  Only
    path/name parsing is done — cache files are never read.
    """
    return sum(1 for _ in _iter_cached_item_paths(collections, domain, since_days))


def count_unprocessed_items(
    collections: Path, db_path: Path, domain: str, since_days: int = 0
) -> int | None:
    """Return the number of cached items in the window whose id is not in the ledger.

    Returns None when the ledger is unavailable/empty (pre-#596 project or a
    domain that was never migrated) so the caller can fall back to the legacy
    subtraction.
    """
    if not db_path.is_file():
        return None

    conn: sqlite3.Connection | None = None
    try:
        uri = db_path.resolve().as_uri() + "?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=5)
        rows = conn.execute(
            "SELECT item_id FROM processing_items WHERE domain = ? "
            "AND processed_at IS NOT NULL",
            (domain,),
        ).fetchall()
    except (sqlite3.Error, OSError, ValueError):
        return None
    finally:
        if conn is not None:
            conn.close()

    if not rows:
        return None

    processed_ids = {str(row[0]) for row in rows}
    return sum(
        1
        for path in _iter_cached_item_paths(collections, domain, since_days)
        if path.stem not in processed_ids
    )


def read_processed_count(db_path: Path, domain: str) -> int:
    """Read the processed-item count for a domain; 0 when unavailable.

    Prefers the item-id ledger (``processing_items``, AutoInfo#596): its row
    count is the number of distinct ids the processing cursor has consumed,
    unaffected by the cache total changing between runs.  Only rows with a
    non-empty ``processed_at`` count: a placeholder row written by a legacy or
    external writer (nullable schema) means the item was never completed and
    must stay in the backlog (AutoInfo#722).  Falls back to the legacy
    ``last_processed_index`` column when that table or domain has no completed
    ledger rows (pre-#596 projects / domains not yet migrated).
    """
    if not db_path.is_file():
        return 0

    conn: sqlite3.Connection | None = None
    try:
        uri = db_path.resolve().as_uri() + "?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=5)
        try:
            row = conn.execute(
                "SELECT COUNT(*) FROM processing_items WHERE domain = ? "
                "AND processed_at IS NOT NULL AND processed_at != ''",
                (domain,),
            ).fetchone()
        except sqlite3.Error:
            row = None
        if row and row[0]:
            return max(0, int(row[0]))
        row = conn.execute(
            "SELECT last_processed_index FROM processing_progress WHERE domain = ?",
            (domain,),
        ).fetchone()
        return max(0, int(row[0])) if row and row[0] is not None else 0
    except (sqlite3.Error, OSError, ValueError):
        return 0
    finally:
        if conn is not None:
            conn.close()


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    """Return column names for *table* (empty when it does not exist)."""
    try:
        return {str(row[1]) for row in conn.execute(f"PRAGMA table_info({table})")}
    except sqlite3.Error:
        return set()


def read_daily_new_rate(
    db_path: Path, domain: str, days: int = DYNAMIC_WINDOW_DAYS
) -> float | None:
    """Return the domain's average new items per day over the last *days*.

    Prefers ``processing_items.created_at`` (the processing ledger) and falls
    back to ``entries.created_at`` when that table or column is unavailable
    (AutoInfo#722).  Returns None when neither source exists so the caller can
    treat the domain as having no data (effective minimum of 1).
    """
    if not db_path.is_file():
        return None

    conn: sqlite3.Connection | None = None
    try:
        uri = db_path.resolve().as_uri() + "?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=5)
        source = None
        for table in ("processing_items", "entries"):
            columns = _table_columns(conn, table)
            if "created_at" in columns and "domain" in columns:
                source = table
                break
        if source is None:
            return None
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days - 1)).date().isoformat()
        row = conn.execute(
            f"SELECT COUNT(*) FROM {source} WHERE domain = ? AND date(created_at) >= ?",
            (domain, cutoff),
        ).fetchone()
        total = int(row[0]) if row else 0
    except (sqlite3.Error, OSError, ValueError):
        return None
    finally:
        if conn is not None:
            conn.close()

    return total / float(days)


def read_last_processed_at(db_path: Path, domain: str) -> datetime | None:
    """Return the most recent successful processing timestamp, if any."""
    if not db_path.is_file():
        return None

    conn: sqlite3.Connection | None = None
    try:
        uri = db_path.resolve().as_uri() + "?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=5)
        row = conn.execute(
            "SELECT MAX(processed_at) FROM processing_items WHERE domain = ? "
            "AND processed_at IS NOT NULL AND processed_at != ''",
            (domain,),
        ).fetchone()
    except (sqlite3.Error, OSError, ValueError):
        return None
    finally:
        if conn is not None:
            conn.close()

    raw = row[0] if row else None
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _effective_min_backlog(min_backlog: int, daily_rate: float | None) -> int:
    """Dynamic threshold: the 7-day daily average, capped by ``--min-backlog``."""
    if daily_rate is None:
        return 1
    return max(1, min(min_backlog, int(daily_rate)))


def _floor_due(last_processed: datetime | None, now: datetime) -> bool:
    """True when a positive backlog must run regardless of the threshold."""
    if last_processed is None:
        return True
    return now - last_processed >= timedelta(days=FLOOR_STALE_DAYS)


def _resolve_action(
    backlog: int,
    mode: str,
    min_backlog: int,
    daily_rate: float | None,
    last_processed: datetime | None,
    now: datetime,
) -> tuple[str, int, str]:
    """Return ``(action, effective_min, action_reason)`` for one domain."""
    if mode == "fixed":
        action = "pending" if backlog >= min_backlog else "skip"
        return action, min_backlog, "fixed"

    effective = _effective_min_backlog(min_backlog, daily_rate)
    if backlog >= effective:
        return "pending", effective, "backlog_ok"
    if backlog > 0 and _floor_due(last_processed, now):
        return "pending", effective, "floor_forced"
    return "skip", effective, "dynamic_below"


def _autoinfo_cmd(python: str) -> list[str]:
    """Prefer the console script from the same venv; fall back to ``-m``."""
    # Do not resolve(): a venv's bin/python is a symlink to the system Python.
    candidate = python if "/" not in python else str(Path(python).absolute().parent / "autoinfo")
    if candidate != python and Path(candidate).is_file():
        return [candidate]
    return [python, "-m", "autoinfo.cli"]


def _derive_batch_size(
    allowance_s: float, seconds_per_item: int, backlog: int, budget_enabled: bool
) -> int:
    """Items that fit in *allowance_s*; 0 means "all" when no budget applies."""
    if not budget_enabled:
        return 0
    return max(1, min(backlog, int(allowance_s // seconds_per_item)))


def _run_process(request: ProcessRequest) -> tuple[int, float]:
    """Run ``autoinfo process --domain ... --resume-from auto``."""
    cmd = [
        *_autoinfo_cmd(sys.executable),
        "process",
        "--domain",
        request.domain,
        "--engine",
        "llm",
        "--resume-from",
        "auto",
    ]
    if request.batch_size > 0:
        cmd += ["--batch-size", str(request.batch_size)]
    if request.since_days > 0:
        cmd += ["--since-days", str(request.since_days)]
    if request.newest_first:
        cmd += ["--newest-first"]
    started = time.monotonic()
    try:
        completed = subprocess.run(
            cmd,
            cwd=str(request.repo),
            timeout=request.timeout_s,
            check=False,
        )
        return completed.returncode, round(time.monotonic() - started, 1)
    except subprocess.TimeoutExpired:
        return 124, round(time.monotonic() - started, 1)
    except OSError:
        return 127, round(time.monotonic() - started, 1)


def _run_byom(
    request: ProcessRequest,
    *,
    max_rounds: int = DEFAULT_BYOM_MAX_ROUNDS,
    model: str = DEFAULT_BYOM_MODEL,
    harness: str = DEFAULT_BYOM_HARNESS,
) -> tuple[int, float]:
    """Run one domain through the BYOM agent answers loop (#1329)."""
    import byom_loop

    extra = ["--resume-from", "auto"]
    if request.batch_size > 0:
        extra += ["--batch-size", str(request.batch_size)]
    if request.since_days > 0:
        extra += ["--since-days", str(request.since_days)]
    if request.newest_first:
        extra += ["--newest-first"]
    sandbox = request.repo.resolve()
    byom_dir = sandbox / ".autoinfo" / "byom"
    record = byom_loop.run_byom_loop(
        request.domain,
        sandbox,
        plan=byom_dir / f"{request.domain}-plan.jsonl",
        answers=byom_dir / f"{request.domain}-answers.jsonl",
        extra_args=extra,
        harness=harness,
        model=model,
        max_rounds=max_rounds,
        timeout_s=request.timeout_s,
    )
    return int(record["rc"]), float(record["duration_s"])


def _log_row(row: dict[str, object]) -> None:
    suffix = " STALLED" if row.get("stalled") else ""
    print(
        f"[nightly-process] {row['domain']}: cached={row['cached_items']} "
        f"processed={row['processed_count']} backlog={row['backlog']} "
        f"budget={row['budget_s']}s batch={row['batch_size']} "
        f"min_eff={row['min_backlog_effective']} reason={row['action_reason']} "
        f"delta={row['processed_delta']} -> {row['action']}{suffix}",
        flush=True,
    )


def _render_md(report: dict[str, object]) -> str:
    rows = report["domains"]
    assert isinstance(rows, list)
    summary = report["summary"]
    assert isinstance(summary, dict)
    lines = [
        "# AutoInfo nightly process (#554)",
        "",
        f"- generated: {report['generated_at']}",
        f"- min backlog: {report['min_backlog']} ({report['min_backlog_mode']})",
        f"- max seconds: {report['max_seconds']} (0 = unlimited)",
        f"- dry run: {str(report['dry_run']).lower()}",
        f"- selected: {summary['selected']} / executed: {summary['executed']} / "
        f"failed: {summary['failed']} / skipped: {summary['skipped']} / "
        f"skipped_budget: {summary['skipped_budget']} / stalled: {summary['stalled']}",
        "",
        "| domain | cached | processed | backlog | min_eff | action | reason | "
        "budget_s | batch | exit | seconds |",
        "|:---|---:|---:|---:|---:|:---|:---|---:|---:|---:|---:|",
    ]
    for row in rows:
        assert isinstance(row, dict)
        lines.append(
            f"| {row['domain']} | {row['cached_items']} | "
            f"{row['processed_count']} | {row['backlog']} | "
            f"{row['min_backlog_effective']} | {row['action']} | "
            f"{row['action_reason']} | {row['budget_s']} | {row['batch_size']} | "
            f"{row['exit_code']} | {row['duration_s']} |"
        )
    if not rows:
        lines += ["", "No configured domain has cached items."]
    return "\n".join(lines) + "\n"


def main(
    argv: list[str] | None = None,
    runner: Runner | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> int:
    ap = argparse.ArgumentParser(
        prog="nightly_process.py",
        description="Run AutoInfo process only for domains with a cache backlog.",
    )
    ap.add_argument("--domains-dir", default=str(DEFAULT_DOMAINS_DIR))
    ap.add_argument("--collections", default=str(DEFAULT_COLLECTIONS))
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--repo", default=str(REPO))
    ap.add_argument(
        "--domain",
        action="append",
        default=[],
        help="Limit to one domain; repeat for multiple (default: all configured).",
    )
    ap.add_argument(
        "--min-backlog",
        type=int,
        default=DEFAULT_MIN_BACKLOG,
        help=f"Run when cached - processed is at least this many items "
        f"(default: {DEFAULT_MIN_BACKLOG}).",
    )
    ap.add_argument(
        "--min-backlog-mode",
        choices=("dynamic", "fixed"),
        default=DEFAULT_MIN_BACKLOG_MODE,
        help="dynamic scales the threshold to the domain's 7-day daily average "
        "and adds a low-volume floor; fixed keeps --min-backlog verbatim "
        f"(default: {DEFAULT_MIN_BACKLOG_MODE}).",
    )
    ap.add_argument(
        "--max-seconds",
        type=int,
        default=DEFAULT_MAX_SECONDS,
        help=f"Hard budget for the whole run in seconds; 0 disables it "
        f"(default: {DEFAULT_MAX_SECONDS}).",
    )
    ap.add_argument(
        "--seconds-per-item",
        type=int,
        default=DEFAULT_SECONDS_PER_ITEM,
        help=f"Expected seconds per item, used to derive a per-domain batch size "
        f"when --batch-size is 0 (default: {DEFAULT_SECONDS_PER_ITEM}).",
    )
    ap.add_argument(
        "--batch-size",
        type=int,
        default=0,
        help="Process at most N items per domain (0 = derive from the budget).",
    )
    ap.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f"Per-domain process timeout cap in seconds (default: {DEFAULT_TIMEOUT}).",
    )
    ap.add_argument(
        "--since-days",
        type=int,
        default=0,
        help="Only process items collected within the last N days (0 = no window).",
    )
    ap.add_argument(
        "--newest-first",
        action="store_true",
        help="Process the newest cached items first instead of oldest-first.",
    )
    ap.add_argument(
        "--engine",
        choices=("agent", "llm"),
        default=DEFAULT_ENGINE,
        help="Processing engine: 'agent' (default, BYOM answers loop via harness) "
        "or 'llm' (legacy direct provider path, E4 fallback).",
    )
    ap.add_argument(
        "--byom-max-rounds",
        type=int,
        default=DEFAULT_BYOM_MAX_ROUNDS,
        help=f"Max process/harness rounds per domain for engine=agent "
        f"(default: {DEFAULT_BYOM_MAX_ROUNDS}).",
    )
    ap.add_argument(
        "--byom-harness",
        default=DEFAULT_BYOM_HARNESS,
        help=f"Harness used to write BYOM answers (default: {DEFAULT_BYOM_HARNESS}).",
    )
    ap.add_argument(
        "--byom-model",
        default=DEFAULT_BYOM_MODEL,
        help=f"Model passed to the BYOM harness (default: {DEFAULT_BYOM_MODEL}).",
    )
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json-out", default="")
    ap.add_argument("--md-out", default="")
    args = ap.parse_args(argv)

    if args.min_backlog < 1:
        ap.error("--min-backlog must be >= 1")
    if args.max_seconds < 0:
        ap.error("--max-seconds must be >= 0")
    if args.seconds_per_item < 1:
        ap.error("--seconds-per-item must be >= 1")
    if args.batch_size < 0:
        ap.error("--batch-size must be >= 0")
    if args.timeout < 1:
        ap.error("--timeout must be >= 1")
    if args.byom_max_rounds < 1:
        ap.error("--byom-max-rounds must be >= 1")

    domains_dir = Path(args.domains_dir)
    collections = Path(args.collections)
    db_path = Path(args.db)
    repo = Path(args.repo)
    if not domains_dir.is_dir():
        print(f"nightly_process: domains dir not found: {domains_dir}", file=sys.stderr)
        return 2
    if not collections.is_dir():
        print(
            f"nightly_process: collections dir not found: {collections}",
            file=sys.stderr,
        )
        return 2
    if not repo.is_dir():
        print(f"nightly_process: repo dir not found: {repo}", file=sys.stderr)
        return 2

    configured = domain_names(domains_dir)
    if args.domain:
        requested = set(args.domain)
        configured = [d for d in configured if d in requested]
        unknown = sorted(requested - set(domain_names(domains_dir)))
        if unknown:
            print(
                "nightly_process: ignoring unknown domain(s): " + ", ".join(unknown),
                file=sys.stderr,
            )

    rows: list[dict[str, object]] = []
    now = datetime.now(timezone.utc)
    for domain in configured:
        cached = count_cached_items(collections, domain, since_days=args.since_days)
        if cached == 0:
            continue
        processed = read_processed_count(db_path, domain)
        unprocessed = count_unprocessed_items(
            collections, db_path, domain, since_days=args.since_days
        )
        backlog = unprocessed if unprocessed is not None else max(0, cached - processed)
        daily_rate = (
            read_daily_new_rate(db_path, domain)
            if args.min_backlog_mode == "dynamic"
            else None
        )
        last_processed = (
            read_last_processed_at(db_path, domain)
            if args.min_backlog_mode == "dynamic"
            else None
        )
        action, effective_min, action_reason = _resolve_action(
            backlog,
            args.min_backlog_mode,
            args.min_backlog,
            daily_rate,
            last_processed,
            now,
        )
        rows.append(
            {
                "domain": domain,
                "cached_items": cached,
                "processed_count": processed,
                "backlog": backlog,
                "min_backlog_effective": effective_min,
                "action": action,
                "action_reason": action_reason,
                "budget_s": 0.0,
                "batch_size": 0,
                "exit_code": 0,
                "duration_s": 0.0,
                "processed_delta": None,
                "stalled": False,
                "since_days": args.since_days,
                "newest_first": args.newest_first,
            }
        )

    if runner is not None:
        run = runner
    elif args.engine == "agent":
        run = lambda request: _run_byom(  # noqa: E731
            request,
            max_rounds=args.byom_max_rounds,
            model=args.byom_model,
            harness=args.byom_harness,
        )
    else:
        run = _run_process
    budget_enabled = args.max_seconds > 0
    started_at = clock()
    due_count = sum(1 for row in rows if row["action"] == "pending")
    assigned = 0
    projected_used = 0.0
    for row in rows:
        if row["action"] != "pending":
            continue
        assigned += 1
        remaining_due = due_count - assigned + 1
        backlog = int(row["backlog"])
        allowance = float(args.timeout)
        if budget_enabled:
            # A dry run cannot observe real durations, so it projects that every
            # domain consumes exactly its fair share; a real run uses elapsed time.
            consumed = projected_used if args.dry_run else clock() - started_at
            remaining = args.max_seconds - consumed
            if remaining <= 0:
                row["action"] = "skipped_budget"
                _log_row(row)
                continue
            allowance = remaining / remaining_due
            if allowance < args.seconds_per_item:
                if remaining_due > 1:
                    # Defer this domain: a smaller due set may still fit.
                    row["action"] = "skipped_budget"
                    _log_row(row)
                    continue
                allowance = remaining
                if allowance < args.seconds_per_item:
                    row["action"] = "skipped_budget"
                    _log_row(row)
                    continue
        batch = args.batch_size or _derive_batch_size(
            allowance, args.seconds_per_item, backlog, budget_enabled
        )
        if args.dry_run:
            row.update(action="would_run", budget_s=round(allowance, 1), batch_size=batch)
            projected_used += allowance
        else:
            timeout = max(1, int(min(args.timeout, allowance))) if budget_enabled else args.timeout
            before = read_processed_count(db_path, str(row["domain"]))
            exit_code, duration_s = run(
                ProcessRequest(
                    str(row["domain"]),
                    repo,
                    timeout,
                    batch,
                    args.since_days,
                    args.newest_first,
                )
            )
            after = read_processed_count(db_path, str(row["domain"]))
            delta = max(0, after - before)
            # Exit 0 with no ledger advance is the silent stall from #722.
            stalled = exit_code == 0 and delta == 0 and backlog > 0
            row.update(
                action="run",
                budget_s=float(timeout),
                batch_size=batch,
                exit_code=exit_code,
                duration_s=duration_s,
                processed_delta=delta,
                stalled=stalled,
            )
            if stalled:
                logger.warning(
                    "Domain '%s' ran (exit 0) but processed 0 of %d backlog item(s); "
                    "the ledger made no progress — treating the run as stalled",
                    row["domain"],
                    backlog,
                )
        _log_row(row)

    selected = sum(1 for row in rows if row["action"] in ("run", "would_run"))
    executed = sum(1 for row in rows if row["action"] == "run")
    failed = sum(1 for row in rows if row["action"] == "run" and row["exit_code"] != 0)
    skipped_budget = sum(1 for row in rows if row["action"] == "skipped_budget")
    stalled = sum(1 for row in rows if row.get("stalled"))
    report = {
        "schema": SCHEMA,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "engine": args.engine,
        "min_backlog": args.min_backlog,
        "min_backlog_mode": args.min_backlog_mode,
        "max_seconds": args.max_seconds,
        "seconds_per_item": args.seconds_per_item,
        "batch_size": args.batch_size,
        "dry_run": args.dry_run,
        "domains_dir": str(domains_dir),
        "collections": str(collections),
        "db": str(db_path),
        "domains": rows,
        "rows": rows,
        "summary": {
            "domains": len(rows),
            "selected": selected,
            "executed": executed,
            "failed": failed,
            "skipped": sum(1 for row in rows if row["action"] == "skip"),
            "skipped_budget": skipped_budget,
            "stalled": stalled,
            "budget_exhausted": budget_enabled and skipped_budget > 0,
        },
    }

    md_text = _render_md(report)
    try:
        if args.json_out:
            out = Path(args.json_out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        if args.md_out:
            out = Path(args.md_out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(md_text, encoding="utf-8")
    except OSError as exc:
        print(f"nightly_process: failed to write report: {exc}", file=sys.stderr)
        return 2

    print(md_text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
