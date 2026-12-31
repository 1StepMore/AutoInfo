"""Quality gates G1-G5 and G7 for the AutoInfo pipeline.

Runs advisory checks on collected items: source authority (G1),
dedup status (G2), relevance scoring (G3), factual consistency (G4),
translation accuracy (G5), and deterministic entity/number fact
consistency (G7).

G4 is optional — it requires an LLM call and is only run when explicitly
requested via the ``--check-factual`` flag.

G5 is optional — it requires an LLM call and is only run when explicitly
requested via the ``--check-translation`` flag.

G7 is deterministic (no LLM, no network) and runs post-extraction on every
processed item; it is soft/flag-only by default (config ``quality_gates.G7``
can raise it to ``block``).
"""

from __future__ import annotations

import html.parser
import json
import logging
import os
import re
import unicodedata
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal, Protocol, TypeVar

import yaml

from autoinfo.config import QualityGateConfig
from autoinfo.decision_rules import load_rule
from autoinfo.llm import agent_stage, call_with_fallback, parse_json_response
from autoinfo.models import ExtractionResult, Item, KBEntry
from autoinfo.prompts import get_prompt
from autoinfo.self_claims import self_claim_orphan_entities, self_count_contradictions
from autoinfo.textutil import normalize_title_for_dedup
from autoinfo.urlnorm import canonical_url

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# LLM credential resolution for gate calls
# ---------------------------------------------------------------------------


def _llm_credentials(
    config: Any | None = None,
) -> tuple[str | None, str | None]:
    """Resolve the configured LLM ``api_key`` / ``base_url`` for gate LLM calls.

    Prefers an explicitly supplied *config*; otherwise the on-disk config is
    loaded.  A plain (hardcoded) ``llm.api_key`` is therefore honoured by
    :func:`autoinfo.llm.call_with_fallback` instead of relying solely on the
    ``OPENAI_API_KEY`` / ``AUTOINFO_LLM_API_KEY`` env vars.  When no config or
    key is available ``(None, None)`` is returned, preserving the historical
    env-based resolution (backward compatible).
    """
    from autoinfo.config import get_config_path, load_config  # noqa: PLC0415

    cfg = config
    if cfg is None:
        try:
            path = get_config_path()
            if path is not None:
                cfg = load_config(path)
        except Exception:
            cfg = None

    if cfg is None:
        return None, None
    api_key = cfg.llm.api_key or os.environ.get("AUTOINFO_LLM_API_KEY", "")
    base_url = cfg.llm.base_url
    return (api_key or None), (base_url or None)


def _resolve_deployment_judgment_model(task_name: str = "") -> str:
    """Resolve the deployment's judgment model, raising when unconfigured.

    Issue #195: judgment gates (G4/G5/llm_judge) must NOT default to a
    code-constant model (the #127 ghost-model failure mode).  An empty
    constructor model resolves through the config chain
    (``llm.judgment_model`` → ``llm.model`` → loud
    :class:`~autoinfo.config.JudgmentModelNotConfiguredError`).
    """
    from autoinfo.config import (  # noqa: PLC0415
        JudgmentModelNotConfiguredError,
        get_config_path,
        load_config,
        resolve_judgment_model,
    )

    try:
        path = get_config_path()
        if path is not None:
            config = load_config(path)
            return resolve_judgment_model(config.llm, task_name)
    except JudgmentModelNotConfiguredError:
        raise
    except Exception:
        pass
    raise JudgmentModelNotConfiguredError(
        f"Judgment gate {task_name!r} needs an LLM model: set "
        "llm.judgment_model (or llm.model with a provider) in "
        ".autoinfo/config.yaml, or export AUTOINFO_LLM_API_KEY and run "
        "'autoinfo init' to generate a config."
    )


def _resolve_escalation_models(exclude: str = "") -> list[str]:
    """Return deployment-configured fallback models for retry escalation.

    Issue #1018: escalating G4 retries to a *different* model must follow the
    deployment's own ``llm.fallback`` chain instead of a code-constant vendor
    list.  Any failure or an unconfigured chain yields ``[]`` — same-model
    retries remain valid, so escalation is an enhancement, not a requirement.
    """
    from autoinfo.config import get_config_path, load_config  # noqa: PLC0415
    from autoinfo.defaults import DEFAULT_PROVIDER  # noqa: PLC0415
    from autoinfo.llm import _litellm_model_name  # noqa: PLC0415

    try:
        path = get_config_path()
        if path is None:
            return []
        config = load_config(path)
        # Mirror call_with_fallback's construction exactly (llm.py): an
        # empty-provider fallback inherits the primary provider (not the
        # resolve_model() historical ``openrouter`` default), and a fallback
        # that normalizes to the primary must not be retried as an escalation.
        provider = config.llm.provider or DEFAULT_PROVIDER
        primary = _litellm_model_name(exclude or config.llm.resolve_model() or "", provider)
        models: list[str] = []
        for fb in config.llm.fallback:
            fb_provider = fb.provider or provider
            fb_full = _litellm_model_name(fb.model or config.llm.model or "", fb_provider)
            if not fb_full or fb_full == primary or fb_full in models:
                continue
            models.append(fb_full)
        return models
    except Exception:
        return []


def _resolve_optional_llm_model() -> str:
    """Resolve the deployment's configured model, or "" when unconfigured.

    For NON-judgment gates (G3 relevance) where LLM-unavailable is a
    first-class soft fallback (lexical scoring, issue #189/#195) — never a
    raise, never a hardcoded vendor default.
    """
    from autoinfo.config import (  # noqa: PLC0415
        get_config_path,
        load_config,
        resolve_model_or_empty,
    )

    try:
        path = get_config_path()
        if path is not None:
            config = load_config(path)
            return resolve_model_or_empty(config.llm)
    except Exception:
        pass
    return ""


# ---------------------------------------------------------------------------
# Deterministic source credibility score map (E9)
# ---------------------------------------------------------------------------
# Maps quality_tier → source_score 0-100.
# Can be overridden via QualityGateConfig.source_score_map (if provided)
# or by patching this module constant at runtime.
# Default: tier1=90, tier2=70, tier3=50, tier4=30.
# ---------------------------------------------------------------------------

SOURCE_TIER_SCORE_MAP: dict[int, float] = {
    1: 90.0,
    2: 70.0,
    3: 50.0,
    4: 30.0,
}

# ---------------------------------------------------------------------------
# Result container
# ---------------------------------------------------------------------------


@dataclass
class QualityResult:
    """Outcome of a single quality gate check."""

    gate_name: str
    passed: bool
    score: float = 0.0
    details: dict[str, object] = field(default_factory=dict)
    flagged: bool = False
    # Issue #195: tri-state marker — False means the gate could NOT run (LLM
    # unreachable / misconfigured), so ``passed`` must NOT be read as a
    # genuine verdict.  Default True keeps every non-judgment gate and the
    # 80+ existing constructors unchanged; only the judgment failure paths
    # opt into judged=False (NOT_JUDGED).  Consumers that treat a failed
    # gate as "blocked/passed" must check ``judged`` first.
    judged: bool = True


# ---------------------------------------------------------------------------
# Unified gate contract (issue #583)
# ---------------------------------------------------------------------------


@dataclass
class GateContext:
    """Everything a gate may read, in one object.

    Fields are all optional so each gate reads only what it needs.  The
    container is mutable on purpose: :func:`_coerce_gate_context` fills it
    from the legacy positional/keyword call forms so existing callers keep
    working while every gate exposes exactly one ``check`` entry point.
    """

    item: Item | None = None
    raw_item: dict[str, Any] | None = None
    extraction: ExtractionResult | None = None
    source_config: dict[str, Any] | None = None
    existing_entries: list[KBEntry] = field(default_factory=list)
    topic_keywords: list[str] | dict[str, list[str]] = field(default_factory=list)
    threshold: int = 30
    gate_config: QualityGateConfig | None = None
    product_output: dict[str, Any] | None = None
    context: dict[str, Any] | None = None


class Gate(Protocol):
    """Uniform contract every quality/delivery gate satisfies."""

    gate_name: str
    category: str

    def check(self, ctx: GateContext | None = None, *args: Any, **kwargs: Any) -> QualityResult:
        """Evaluate this gate against *ctx* (or a legacy argument form)."""


#: Legacy call-form spec per gate: ``(subject_field, positional_fields)``.
#: ``subject_field`` receives the first positional argument; the remaining
#: positional slots map onto :class:`GateContext` field names in order.
_GATE_POSITIONAL_SPECS: dict[str, tuple[str, tuple[str, ...]]] = {
    "G0-SchemaIntegrity": ("raw_item", ("context", "gate_config")),
    "G1-SourceAuthority": ("item", ("source_config", "gate_config")),
    "G1-TosCompliance": ("item", ("source_config", "gate_config")),
    "G2-Dedup": ("item", ("existing_entries", "gate_config")),
    "G3-RelevanceScoring": ("item", ("topic_keywords", "threshold", "gate_config")),
    "G4-SummaryFactual": ("item", ("extraction", "gate_config")),
    "G5-TranslationAccuracy": ("item", ("extraction",)),
    "G7-EntityFactConsistency": ("item", ("extraction", "gate_config")),
    "D1-ProductCompleteness": ("product_output", ("context",)),
    "D2-FormatIntegrity": ("product_output", ("context",)),
    "D3-Freshness": ("product_output", ("context",)),
}

_SUBJECT_ALIASES = ("item", "raw_item", "product_output")


def _coerce_gate_context(
    gate_name: str,
    subject: Any = None,
    args: tuple[Any, ...] = (),
    kwargs: dict[str, Any] | None = None,
) -> GateContext:
    """Normalise every legacy ``check(...)`` call form into a :class:`GateContext`.

    A :class:`GateContext` subject is copied (never mutated in place); any
    other subject is treated as the gate's primary input and the remaining
    positional/keyword arguments are mapped by name onto context fields.
    """
    if isinstance(subject, GateContext):
        return replace(subject)

    subject_field, positional = _GATE_POSITIONAL_SPECS[gate_name]
    ctx = GateContext()
    keywords = dict(kwargs or {})

    if subject is not None:
        setattr(ctx, subject_field, subject)
    for field_name, value in zip(positional, args):
        setattr(ctx, field_name, value)
    if len(args) > len(positional):
        raise TypeError(
            f"{gate_name}.check() takes at most {len(positional) + 1} positional "
            f"arguments, got {len(args) + 1}"
        )

    for alias in _SUBJECT_ALIASES:
        if alias in keywords:
            value = keywords.pop(alias)
            if hasattr(ctx, alias) and getattr(ctx, alias) is None:
                setattr(ctx, alias, value)

    for field_name, value in keywords.items():
        if not hasattr(ctx, field_name):
            raise TypeError(f"{gate_name}.check() got an unexpected keyword {field_name!r}")
        setattr(ctx, field_name, value)
    return ctx


@dataclass
class RetryAttempt:
    """Position of one attempt inside :func:`retry_with_escalation`."""

    index: int
    number: int
    model: str | None


T = TypeVar("T")


def retry_with_escalation(
    attempt: Callable[[RetryAttempt], T | None],
    *,
    models: Sequence[str] = (),
    retries: int = 0,
) -> tuple[T | None, int]:
    """Run *attempt* until it succeeds, escalating the model per attempt.

    **Retry semantics (issue #583, unified):** ``retries`` counts the number
    of EXTRA attempts, so the total is ``1 + max(retries, 0)``.  ``retries=0``
    therefore means exactly one attempt; ``retries=3`` means four.

    *attempt* receives a :class:`RetryAttempt` and returns the successful
    value, or ``None`` when that attempt failed.  Model escalation follows
    *models* (last entry repeats once the list is exhausted).

    Returns
    -------
    tuple[Any, int]
        ``(value, attempts_made)`` — ``(None, n)`` when every attempt failed.
    """
    total = 1 + max(int(retries or 0), 0)
    attempts = 0
    for index in range(total):
        attempts = index + 1
        model = models[min(index, len(models) - 1)] if models else None
        value = attempt(RetryAttempt(index=index, number=attempts, model=model))
        if value is not None:
            return value, attempts
    return None, attempts


# ---------------------------------------------------------------------------
# G0 — Schema Integrity
# ---------------------------------------------------------------------------


class G0SchemaIntegrity:
    """Validates schema integrity of a raw collected item before Item construction.

    Checks mandatory fields (source_url, source_type, source_platform) and
    optional frontmatter YAML validity.

    This gate is **HARD** and **deterministic** — retrying cannot turn an
    invalid document valid, so it blocks after a single attempt
    (``retries`` defaults to 0; issue #565/#583).
    """

    gate_name = "G0-SchemaIntegrity"
    category = "hard"

    MANDATORY_FIELDS = ["source_url", "source_type", "source_platform"]

    def check(
        self,
        ctx: GateContext | dict[str, Any] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Validate the raw item dict in *ctx* for schema integrity.

        Accepts a :class:`GateContext` or the legacy
        ``check(item_dict, context=None, gate_config=None)`` form.
        ``gate_config.retries`` is the number of EXTRA attempts.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.raw_item if c.raw_item is not None else {}

        def _validate() -> list[dict[str, object]]:
            errors: list[dict[str, object]] = []

            for fname in self.MANDATORY_FIELDS:
                val = item.get(fname)
                if not isinstance(val, str) or not val.strip():
                    errors.append(
                        {
                            "field": fname,
                            "reason": "missing or empty",
                            "value": val,
                        }
                    )

            frontmatter = item.get("frontmatter")
            if frontmatter is not None:
                if isinstance(frontmatter, str) and frontmatter.strip():
                    try:
                        yaml.safe_load(frontmatter)
                    except yaml.YAMLError as exc:
                        errors.append(
                            {
                                "field": "frontmatter",
                                "reason": f"invalid YAML: {exc}",
                                "value": frontmatter[:200],
                            }
                        )
                elif not isinstance(frontmatter, str):
                    errors.append(
                        {
                            "field": "frontmatter",
                            "reason": "not a string",
                            "value": str(type(frontmatter)),
                        }
                    )

            return errors

        retries = c.gate_config.retries if c.gate_config is not None else 0
        failed_fields: list[dict[str, object]] = []

        def _attempt(attempt: RetryAttempt) -> bool | None:
            nonlocal failed_fields
            failed_fields = _validate()
            return None if failed_fields else True

        _, attempts = retry_with_escalation(_attempt, retries=retries)

        if not failed_fields:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details={"valid": True, "attempts": attempts},
            )

        return QualityResult(
            gate_name=self.gate_name,
            passed=False,
            score=0.0,
            flagged=True,
            details={
                "action": "block",
                "retry_count": attempts - 1,
                "attempts": attempts,
                "failed_fields": failed_fields,
                "error": (
                    "Schema integrity check failed for fields: "
                    f"{[f['field'] for f in failed_fields]}"
                ),
            },
        )


# ---------------------------------------------------------------------------
# G1 — Source Authority
# ---------------------------------------------------------------------------


class G1SourceAuthority:
    """Checks whether the source of an item is authoritative enough.

    Quality tiers:
        - 1-2: trusted / authoritative (no flag)
        - 3-4: community / low-authority (advisory warning)

    This gate is **advisory only** — it never blocks or fails items.
    """

    gate_name = "G1-SourceAuthority"
    category = "soft"

    def check(
        self,
        ctx: GateContext | Item | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Check source authority tier for the item in *ctx*.

        Accepts a :class:`GateContext` or the legacy
        ``check(item, source_config=None, gate_config=None)`` form.

        ``gate_config.action`` controls the outcome for tier 3+ sources:
        ``"skip"`` returns ``passed=False`` with ``action="skip"``;
        anything else passes with ``flagged=True`` (advisory).
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.item
        if item is None:
            raise TypeError("G1-SourceAuthority.check() requires an item")
        source_config = c.source_config
        gate_config = c.gate_config

        tier = (
            source_config.get("quality_tier", item.quality_tier)
            if source_config
            else item.quality_tier
        )
        action = gate_config.action if gate_config else "flag"

        score_map: dict[int, float] = SOURCE_TIER_SCORE_MAP
        if gate_config is not None and gate_config.source_score_map:
            score_map = gate_config.source_score_map
        source_score = score_map.get(
            int(tier),
            max(10.0, 30.0 - (int(tier) - 4) * 20.0),
        )

        if tier <= 2:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=float(tier),
                flagged=False,
                details={
                    "quality_tier": tier,
                    "source_name": item.source_name,
                    "action": action,
                    "source_score": source_score,
                },
            )

        if action == "skip":
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                score=float(tier),
                flagged=True,
                details={
                    "quality_tier": tier,
                    "source_name": item.source_name,
                    "action": action,
                    "source_score": source_score,
                    "warning": "low quality source",
                },
            )

        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=float(tier),
            flagged=True,
            details={
                "quality_tier": tier,
                "source_name": item.source_name,
                "action": action,
                "source_score": source_score,
                "warning": "low quality source",
            },
        )


# ---------------------------------------------------------------------------
# G1-ToS — Terms-of-Service Compliance (F46)
# ---------------------------------------------------------------------------


class G1TosCompliance:
    """Check source ToS compliance classification against its quality tier.

    Uses the ``tos_classification`` field on ``SourceConfig`` (one of
    ``"open"``, ``"licensed"``, ``"restricted"``, ``"sensitive"``) and
    verifies it is consistent with the source's ``quality_tier``.

    When the source is classified as ``"restricted"`` or ``"sensitive"``,
    a compliance warning is raised.  This gate is **advisory only** —
    it never blocks or fails items unless explicitly configured to
    ``"block"``.

    Tier–ToS mapping (authoritative):
        - Tier 1 → ``"open"``
        - Tier 2 → ``"licensed"``
        - Tier 3 → ``"restricted"``
        - Tier 4 → ``"sensitive"``
    """

    # ------------------------------------------------------------------
    # Tier → ToS classification mapping (mirrors config.py)
    # ------------------------------------------------------------------

    _TIER_TOS_MAP: dict[int, str] = {
        1: "open",
        2: "licensed",
        3: "restricted",
        4: "sensitive",
    }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    gate_name = "G1-TosCompliance"
    category = "soft"

    def check(
        self,
        ctx: GateContext | Item | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Check source ToS compliance for the item in *ctx*.

        Accepts a :class:`GateContext` or the legacy
        ``check(item, source_config=None, gate_config=None)`` form.  The
        resolved ``gate_config.action`` (``flag`` by default) decides whether
        a restricted/sensitive classification merely warns (``flag``) or
        fails the item (``skip`` / ``block``).
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.item
        if item is None:
            raise TypeError("G1-TosCompliance.check() requires an item")
        source_config = c.source_config
        gate_config = c.gate_config
        action = gate_config.action if gate_config else "flag"

        # Resolve tos_classification and tier from source_config or item
        if source_config is not None:
            tos_classification = source_config.get("tos_classification", "open")
            tier = source_config.get("quality_tier", item.quality_tier)
        else:
            # Derive from item tier using the canonical mapping
            tier = item.quality_tier
            tos_classification = self._TIER_TOS_MAP.get(tier, "open")

        # Normalise
        tos_classification = str(tos_classification).strip().lower()
        tier = int(tier)

        # Compute expected ToS from tier for consistency check
        expected_tos = self._TIER_TOS_MAP.get(tier, "open")
        tier_tos_consistent = tos_classification == expected_tos

        # Determine compliance status
        tos_compliant = tos_classification in ("open", "licensed")

        if tos_compliant:
            return QualityResult(
                gate_name="G1-TosCompliance",
                passed=True,
                score=1.0,
                flagged=False,
                details={
                    "source_tos": tos_classification,
                    "quality_tier": tier,
                    "tos_compliant": True,
                    "tier_tos_consistent": tier_tos_consistent,
                    "action": action,
                },
            )

        # Non-compliant (restricted or sensitive)
        compliance_warning = (
            f"Source ToS classification is '{tos_classification}' — "
            "content may have usage restrictions"
        )

        if action == "skip":
            return QualityResult(
                gate_name="G1-TosCompliance",
                passed=False,
                score=0.0,
                flagged=True,
                details={
                    "source_tos": tos_classification,
                    "quality_tier": tier,
                    "tos_compliant": False,
                    "tier_tos_consistent": tier_tos_consistent,
                    "compliance_warning": compliance_warning,
                    "action": action,
                },
            )

        if action == "block":
            return QualityResult(
                gate_name="G1-TosCompliance",
                passed=False,
                score=0.0,
                flagged=True,
                details={
                    "source_tos": tos_classification,
                    "quality_tier": tier,
                    "tos_compliant": False,
                    "tier_tos_consistent": tier_tos_consistent,
                    "compliance_warning": compliance_warning,
                    "action": action,
                    "error": (
                        f"ToS compliance check blocked: source classified as "
                        f"'{tos_classification}' (tier {tier})"
                    ),
                },
            )

        # Default: flag (advisory)
        return QualityResult(
            gate_name="G1-TosCompliance",
            passed=True,
            score=0.0,
            flagged=True,
            details={
                "source_tos": tos_classification,
                "quality_tier": tier,
                "tos_compliant": False,
                "tier_tos_consistent": tier_tos_consistent,
                "compliance_warning": compliance_warning,
                "action": action,
            },
        )


# ---------------------------------------------------------------------------
# G2 — Dedup
# ---------------------------------------------------------------------------


# Fuzzy-title dedup signals (AI-H3-1 rubric R1-R7).  The original
# character-level SequenceMatcher ratio was both too weak on reordered /
# synonym-rewritten headlines (missed real duplicates) and too forgiving on
# version/year changes (merged distinct events).  We compare token sets
# instead of raw characters: punctuation/case/full-width noise is already
# handled by normalize_title_for_dedup; here we additionally:
#   - canonicalize common action/entity synonyms and drop generic filler
#     words ("正式", "最新", "模型") so rewrites score as the same event;
#   - treat CJK characters as individual tokens (robust to word-order and
#     phrasing changes) alongside Latin/digit word tokens;
#   - reject conflicting number/version/year sets (R4) and question-intent
#     mismatches (R2/R3);
#   - reject generic-only titles against more specific ones (R7);
#   - accept token-set containment so a headline that merely adds detail to
#     the same event still converges (R1).
_TITLE_CANONICAL_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"开源发布"), "开源"),
    (re.compile(r"估值达"), "估值"),
    (re.compile(r"更新了(?=\s|$)"), "更新"),
    (re.compile(r"推出"), "发布"),
    (re.compile(r"上线"), "发布"),
    (re.compile(r"\bagent\b"), "代理"),
    (re.compile(r"了(?=\s|$)"), " "),
    (re.compile(r"正式|最新|完成|新增|版本|功能|更正"), " "),
    (re.compile(r"创业公司|美元|集团"), " "),
    (re.compile(r"大模型|模型"), " "),
)

_TOKEN_RE = re.compile(r"[a-z0-9]+|[^\s]")
_NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")
_QUESTION_INTENT_RE = re.compile(r"哪个|哪些|怎么|如何|为什么|为何|吗|呢")

_GENERIC_TITLE_TOKENS: frozenset[str] = frozenset(
    {
        "ai",
        "人",
        "工",
        "智",
        "能",
        "具",
        "技",
        "术",
        "科",
        "模",
        "型",
        "新",
        "闻",
        "资",
        "讯",
        "对",
        "比",
        "测",
        "评",
        "排",
        "行",
        "报",
        "告",
        "指",
        "南",
    }
)


def _title_tokens(title: str) -> set[str]:
    normalized = normalize_title_for_dedup(title)
    if not normalized:
        return set()
    for pattern, replacement in _TITLE_CANONICAL_PATTERNS:
        normalized = pattern.sub(replacement, normalized)
    return set(_TOKEN_RE.findall(normalized))


def _title_numbers(title: str) -> set[str]:
    if not title:
        return set()
    normalized = unicodedata.normalize("NFKC", str(title)).casefold()
    return {match.group(0) for match in _NUMBER_RE.finditer(normalized)}


def _titles_number_conflict(item_title: str, entry_title: str) -> bool:
    """True when both titles carry numbers and neither set is a subset.

    R4: different versions/years/counts are different events.  A number present
    only in the longer headline is treated as added detail (R1), so subset
    containment is allowed.
    """
    item_numbers = _title_numbers(item_title)
    entry_numbers = _title_numbers(entry_title)
    if not item_numbers or not entry_numbers:
        return False
    return not (item_numbers <= entry_numbers or entry_numbers <= item_numbers)


def _fuzzy_title_match(item_title: str, entry_title: str) -> tuple[bool, float]:
    """Decide whether two titles describe the same event, returning similarity."""
    item_norm = normalize_title_for_dedup(item_title)
    entry_norm = normalize_title_for_dedup(entry_title)
    if not item_norm or not entry_norm:
        return False, 0.0
    if item_norm == entry_norm:
        return True, 1.0

    if bool(_QUESTION_INTENT_RE.search(item_norm)) != bool(
        _QUESTION_INTENT_RE.search(entry_norm)
    ):
        return False, 0.0
    if _titles_number_conflict(item_title, entry_title):
        return False, 0.0

    item_tokens = _title_tokens(item_title)
    entry_tokens = _title_tokens(entry_title)
    if not item_tokens or not entry_tokens:
        return False, 0.0

    smaller, larger = (
        (item_tokens, entry_tokens)
        if len(item_tokens) <= len(entry_tokens)
        else (entry_tokens, item_tokens)
    )
    if smaller != larger and smaller <= _GENERIC_TITLE_TOKENS:
        return False, 0.0

    intersection = len(item_tokens & entry_tokens)
    similarity = 2 * intersection / (len(item_tokens) + len(entry_tokens))
    if item_tokens <= entry_tokens or entry_tokens <= item_tokens:
        return True, similarity
    threshold = float(load_rule("AI-H3-1")["params"]["fuzzy_title_threshold"])
    return similarity >= threshold, similarity


class G2Dedup:
    """Checks whether an item is a duplicate of an existing KB entry.

    Matches are attempted in order:
        1. Exact URL match (always-on, no time window)
        2. PMID match (always-on, no time window)
        3. DOI match (always-on, no time window)
        4. Fuzzy title match (respects ``window_days`` time window)

    Parameters
    ----------
    window_days:
        Time window in days for fuzzy title dedup.  Entries older than this
        many days relative to the item's ``collected_at`` are skipped during
        fuzzy title matching.  ``0`` or ``None`` means no window limit
        (backward compatible).  Default is 30.
    """

    gate_name = "G2-Dedup"
    category = "soft"

    def __init__(self, window_days: int | None = None) -> None:
        if window_days is None:
            window_days = int(load_rule("AI-H3-1")["params"]["window_days"])
        self.window_days = window_days

    def check(
        self,
        ctx: GateContext | Item | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Check whether the item in *ctx* duplicates an existing KB entry.

        Accepts a :class:`GateContext` or the legacy
        ``check(item, existing_entries, gate_config=None)`` form.
        ``passed=True`` means unique, ``passed=False`` means a duplicate was
        found; ``gate_config.action`` annotates the result.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.item
        if item is None:
            raise TypeError("G2-Dedup.check() requires an item")
        existing_entries = c.existing_entries
        gate_config = c.gate_config
        action = gate_config.action if gate_config else "flag"

        effective_window_days = self.window_days
        if gate_config is not None and gate_config.window_days:
            effective_window_days = gate_config.window_days

        item_dt = self._parse_iso_datetime(item.collected_at)
        if item_dt is None:
            effective_window_days = 0

        # 1. URL match — canonical form (autoinfo.urlnorm): tracking params /
        # case / trailing-slash variants of the same article must not pass
        # as unique (goal doc 2026-11-06 #1)
        item_url = canonical_url(item.source_url) if item.source_url else ""
        for entry in existing_entries:
            if entry.source_url and item_url and canonical_url(entry.source_url) == item_url:
                return QualityResult(
                    gate_name=self.gate_name,
                    passed=False,
                    flagged=True,
                    details={
                        "is_duplicate": True,
                        "matched_by": "url",
                        "existing_id": entry.entry_id,
                        "action": action,
                    },
                )

        # 2. PMID match
        item_pmid = item.raw_data.get("pmid")
        if item_pmid:
            for entry in existing_entries:
                entry_pmid = (
                    entry.custom_fields.get("pmid") if hasattr(entry, "custom_fields") else None
                )
                if entry_pmid and str(entry_pmid) == str(item_pmid):
                    return QualityResult(
                        gate_name=self.gate_name,
                        passed=False,
                        flagged=True,
                        details={
                            "is_duplicate": True,
                            "matched_by": "pmid",
                            "existing_id": entry.entry_id,
                            "action": action,
                        },
                    )

        # 3. DOI match
        item_doi = item.raw_data.get("doi")
        if item_doi:
            for entry in existing_entries:
                extract = entry.extracted_fields or {}
                entry_doi = extract.get("doi") or entry.custom_fields.get("doi", "")
                if entry_doi and str(entry_doi).lower() == str(item_doi).lower():
                    return QualityResult(
                        gate_name=self.gate_name,
                        passed=False,
                        flagged=True,
                        details={
                            "is_duplicate": True,
                            "matched_by": "doi",
                            "existing_id": entry.entry_id,
                            "action": action,
                        },
                    )

        # 4. Fuzzy title match
        item_title = normalize_title_for_dedup(item.title or "")
        if item_title:
            if effective_window_days:
                logger.info(
                    "G2 time window: %dd, total entries: %d",
                    effective_window_days,
                    len(existing_entries),
                )

            for entry in existing_entries:
                if effective_window_days and item_dt:
                    entry_dt = self._parse_iso_datetime(entry.collected_at)
                    if entry_dt is not None:
                        age_days = (item_dt - entry_dt).days
                        if age_days > effective_window_days:
                            continue

                entry_title = normalize_title_for_dedup(entry.title or "")
                if entry_title:
                    is_match, similarity = _fuzzy_title_match(
                        item.title or "", entry.title or ""
                    )
                    if is_match:
                        logger.info(
                            "G2-Dedup: duplicate detected (fuzzy title: %.2f) - "
                            "new='%s' matched existing='%s' (%s)",
                            similarity,
                            item_title,
                            entry_title,
                            entry.entry_id,
                        )
                        return QualityResult(
                            gate_name=self.gate_name,
                            passed=False,
                            flagged=True,
                            details={
                                "is_duplicate": True,
                                "matched_by": "fuzzy_title",
                                "existing_id": entry.entry_id,
                                "similarity": similarity,
                                "action": action,
                            },
                        )

        # No match found — unique
        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=1.0,
            details={"is_duplicate": False, "matched_by": None, "action": action},
        )

    @staticmethod
    def _parse_iso_datetime(value: str | None) -> datetime | None:
        if not value:
            return None
        try:
            dt = datetime.fromisoformat(value)
        except (ValueError, TypeError):
            return None
        # Normalize naive timestamps to UTC so comparisons (e.g. G2 freshness
        # window: `item_dt - entry_dt`) never mix naive and aware datetimes
        # (issue #145 — third occurrence of this class of bug).
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt


# ---------------------------------------------------------------------------
# G3 — Relevance Scoring
# ---------------------------------------------------------------------------


class G3RelevanceScoring:
    """Scores item relevance against a set of topic keywords using LLM-based
    0-100 scoring with a retry loop following G4's pattern.

    When *gate_config* has ``retries > 0`` and litellm is available, an LLM
    prompt is sent asking the model to rate content relevance to the keywords
    on a 0-100 scale.  The retry loop attempts up to ``retries`` calls with
    escalating context on each failure.  After all retries are exhausted the
    gate returns score=50 (neutral pass — a soft gate).

    Content exceeding ~8K tokens is truncated before the LLM call to stay
    within reasonable context limits.

    When litellm is unavailable or *gate_config.retries* is ``0`` / ``None``,
    the gate falls back to lexical keyword overlap scoring (backward
    compatible with v1.x).  No keywords → score=0, flagged (no relevance
    signal — issue #16; the pre-fix placeholder ``score=100 (always pass)``
    flattened every keywordless topic's Relevance to 100 in products).

    Supports both single-language keywords (``list[str]``) and multi-language
    keywords (``dict[str, list[str]]``).
    """

    SYSTEM_PROMPT = get_prompt("relevance_scoring_system")

    # Approximate character limit for 8K tokens (~4 chars per English token).
    _MAX_CONTENT_CHARS = 32000

    def __init__(
        self,
        model: str | None = "",
        timeout: float | None = None,
    ) -> None:
        # Issue #195: an empty/None model resolves to the deployment's
        # configured model (config.llm) when available; when the deployment
        # configured none, it stays "" and G3 falls back to lexical scoring
        # (G3 is NOT a judgment gate — LLM-unavailable is a first-class soft
        # fallback, not an error).  Never a hardcoded vendor default.
        if not model:
            model = _resolve_optional_llm_model()
        self._model = model
        self._timeout = timeout
        # Mockable LLM call function for CI tests.
        # When set, this callable is used instead of litellm.completion.
        # Tests can assign a MagicMock here to avoid real API calls.
        self.llm_call: Any = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    gate_name = "G3-RelevanceScoring"
    category = "soft"

    def check(
        self,
        ctx: GateContext | Item | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Score the item's relevance against the topic keywords in *ctx*.

        Accepts a :class:`GateContext` or the legacy
        ``check(item, topic_keywords, threshold=30, gate_config=None)`` form.
        ``gate_config.retries`` > 0 enables the LLM scoring path (retries
        counts EXTRA attempts); otherwise lexical overlap is used.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.item
        if item is None:
            raise TypeError("G3-RelevanceScoring.check() requires an item")
        topic_keywords = c.topic_keywords
        threshold = c.threshold
        gate_config = c.gate_config
        action = gate_config.action if gate_config else "archive"

        # ---- Normalise multi-language keywords to a flat list -----------
        if isinstance(topic_keywords, dict):
            flat_keywords: list[str] = []
            for lang_kws in topic_keywords.values():
                flat_keywords.extend(lang_kws)
            keywords: list[str] = flat_keywords
        else:
            keywords = list(topic_keywords)

        # ---- No keywords → degrade to 0 (issue #16) ------------------------
        # No keywords means nothing to match against.  The old ``score=100
        # (always pass)`` placeholder stored ``100.0/100`` in the KB for every
        # keywordless topic, flattening digest/magazine Relevance to 100.
        if not keywords:
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                score=0.0,
                flagged=True,
                details={
                    "hidden": False,
                    "action": action,
                    "reason": "no keywords to match against — degraded to 0",
                    "multi_language": isinstance(topic_keywords, dict),
                    "scoring_method": "none",
                },
            )

        # ---- Combine title + content (lowercase for lexical fallback)-----
        text = (item.title + " " + item.content).lower()

        # ---- Choose scoring method --------------------------------------
        llm_retries_used = 0
        llm_failed = False
        if gate_config is not None and gate_config.retries > 0:
            if self._model:
                score_val, llm_retries_used = self._llm_score(
                    text,
                    keywords,
                    gate_config,
                )
                if score_val is None:
                    # Issue #172: all LLM retries exhausted (e.g. no API key,
                    # provider down).  NEVER silently neutral-pass at 50 —
                    # that flattens every item to the same score and kills
                    # relevance filtering.  Fall back to lexical scoring so
                    # the gate keeps real discriminative power, and record
                    # that the LLM path failed.
                    llm_failed = True
                    score_val = self._lexical_score(text, keywords)
                    logger.warning(
                        "G3 LLM scoring failed after %d attempt(s) for item "
                        "%r (no key / provider error); fell back to lexical "
                        "scoring (score=%d)",
                        llm_retries_used,
                        getattr(item, "id", str(item))[:40],
                        score_val,
                    )
                scoring_method: str = "llm" if not llm_failed else "lexical"
            else:
                score_val = self._lexical_score(text, keywords)
                scoring_method = "lexical"
        else:
            score_val = self._lexical_score(text, keywords)
            scoring_method = "lexical"

        # ---- Threshold logic (shared) -----------------------------------
        if score_val < threshold:
            details: dict[str, object] = {
                "hidden": True,
                "action": action,
                "reason": "below relevance threshold",
                "threshold": threshold,
                "scoring_method": scoring_method,
                "llm_retries": llm_retries_used,
                "llm_failed": llm_failed,
            }
            if scoring_method == "lexical":
                details["keyword_matches"] = sum(1 for kw in keywords if kw.lower() in text)
                details["total_keywords"] = len(keywords)
            if action == "archive":
                # Issue #79: with a broad union keyword set (issue #68), a
                # relevant item may hit only 1-2 of N keywords → lexical
                # score 8-15 < threshold → previously archived → excluded
                # from digests → empty shells.  Archive only on ZERO lexical
                # evidence (score == 0, no keyword hits at all) — genuine
                # negative signal; weak relevance (1-29 with some hits) is
                # flagged, not archived, so valid content survives.
                #
                # Issue #189: when the LLM scoring path FAILED (no key /
                # provider down) and the fallback lexical score is 0, that 0
                # is "unknown", NOT "irrelevant" — the LLM never judged the
                # item.  Archiving here buries genuinely high-score news
                # (VAST 85 / Harvard 85 / 中科大 65) permanently: a later
                # LLM re-score of 85+ cannot un-archive because kb.py #79
                # preserves the archived status.  Never archive on an
                # LLM-failure fallback — flag it so a re-judge can happen;
                # only archive on a genuine negative signal (LLM judged low,
                # or pure-lexical config with zero keyword evidence).
                if llm_failed:
                    details["archive"] = False
                    details["archived_as_unknown"] = True
                    details["reason"] = (
                        "below relevance threshold (LLM unavailable — "
                        "lexical fallback is unknown, not irrelevant)"
                    )
                elif scoring_method != "lexical" or score_val == 0:
                    details["archive"] = True
                else:
                    details["archive"] = False
                    details["archived_as_flag"] = True

            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                score=float(score_val),
                flagged=True,
                details=details,
            )

        details_pass: dict[str, object] = {
            "hidden": False,
            "action": action,
            "scoring_method": scoring_method,
            "llm_retries": llm_retries_used,
            "llm_failed": llm_failed,
        }
        if scoring_method == "lexical":
            details_pass["keyword_matches"] = sum(1 for kw in keywords if kw.lower() in text)
            details_pass["total_keywords"] = len(keywords)

        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=float(score_val),
            flagged=False,
            details=details_pass,
        )

    # ------------------------------------------------------------------
    # LLM-based scoring (retry loop following G4's pattern)
    # ------------------------------------------------------------------

    def _llm_score(
        self,
        text: str,
        keywords: list[str],
        gate_config: QualityGateConfig,
    ) -> tuple[int | None, int]:
        """Run LLM-based relevance scoring via the shared retry helper.

        Returns ``(score_or_none, attempts_made)``; ``None`` means every
        attempt failed and the caller must fall back to lexical scoring.
        """
        truncated = text[: self._MAX_CONTENT_CHARS]
        keyword_str = ", ".join(keywords[:20])
        retry_models = list(gate_config.retry_models) if gate_config.retry_models else []
        models = [self._model] + retry_models
        llm_api_key, llm_base_url = _llm_credentials()

        def _attempt(attempt: RetryAttempt) -> int | None:
            model = attempt.model or self._model
            try:
                user_content = (
                    f"Rate relevance of this content to keywords "
                    f"{keyword_str} on 0-100 scale. "
                    f"Return only a number.\n\n"
                    f"CONTENT: {truncated}"
                )
                if attempt.index > 0:
                    user_content += (
                        "\n\nPrevious attempt failed to produce a valid "
                        "score (0-100). Please ensure you return ONLY a "
                        "single integer between 0 and 100."
                    )

                if self.llm_call is not None:
                    response = self.llm_call(
                        model=model,
                        messages=[
                            {"role": "system", "content": self.SYSTEM_PROMPT},
                            {"role": "user", "content": user_content},
                        ],
                        # Issue #174: reasoning production models burn the token
                        # budget on the thinking pass — max_tokens=10 left
                        # content empty, so every G3 LLM call "failed" and
                        # degraded to lexical. 512 gives the score room.
                        max_tokens=512,
                        temperature=0.0,
                    )
                else:
                    with agent_stage("g3"):
                        response = call_with_fallback(
                            model=model,
                            messages=[
                                {"role": "system", "content": self.SYSTEM_PROMPT},
                                {"role": "user", "content": user_content},
                            ],
                            # Issue #174: same reasoning-model token budget fix.
                            max_tokens=512,
                            temperature=0.0,
                            timeout=self._timeout,
                            api_key=llm_api_key,
                            base_url=llm_base_url,
                        )
                raw: str = response.choices[0].message.content

                parsed = self._parse_score(raw)
                if parsed is not None:
                    logger.info(
                        "G3 LLM score=%d (attempt %d, model=%s)",
                        parsed,
                        attempt.number,
                        model,
                    )
                    return parsed

                logger.warning(
                    "G3 LLM returned unparseable score (attempt %d): %r",
                    attempt.number,
                    raw[:200],
                )
            except (json.JSONDecodeError, ValueError, KeyError, AttributeError) as exc:
                logger.warning(
                    "G3 LLM parse error (attempt %d, model=%s): %s",
                    attempt.number,
                    model,
                    exc,
                )
            except Exception as exc:
                logger.warning(
                    "G3 LLM call failed (attempt %d, model=%s): %s",
                    attempt.number,
                    model,
                    exc,
                )
            return None

        score, attempts = retry_with_escalation(
            _attempt,
            models=models,
            retries=gate_config.retries,
        )
        if score is None:
            logger.warning(
                "G3 all %d attempt(s) exhausted — falling back to lexical scoring",
                attempts,
            )
        return score, attempts

    # ------------------------------------------------------------------
    # Lexical keyword overlap (fallback)
    # ------------------------------------------------------------------

    @staticmethod
    def _lexical_score(text: str, keywords: list[str]) -> int:
        """Compute a discriminative relevance score using keyword overlap.

        Issue #182 audit-feedback: the old ``matches/keywords*100`` gave
        every item ~100 when a handful of keywords matched, so G3 had no
        discriminative power (all entries scored 100.0).  This version
        rewards:

        - title hits (strong signal) over body-only hits
        - coverage of MULTIPLE distinct keywords over one repeated word
        - phrase-length keywords (specific) over single generic tokens

        Returns 0-100 with a spread that lets the threshold actually cut.
        """
        if not keywords:
            # Issue #16: no keywords → no relevance signal (previously 100).
            return 0
        low = text.lower()
        title, _, body = low.partition("\n")
        title_low = title.strip()
        body_low = low

        matched = 0.0
        distinct = 0
        title_hits = 0
        for kw in keywords:
            k = kw.lower()
            if not k:
                continue
            in_title = k in title_low
            in_body = k in body_low
            if in_title:
                matched += 2.0
                distinct += 1
                title_hits += 1
            elif in_body:
                matched += 1.0
                distinct += 1
        if distinct == 0:
            return 0

        coverage = distinct / len(keywords)
        density = min(matched / max(len(keywords), 1), 2.0)
        score = int(round(min((coverage * 60 + density * 40), 100)))
        # Reserve 100 for high coverage + title hits (rare, meaningful)
        title_ratio = title_hits / max(len(keywords), 1)
        if score >= 100 and not (coverage >= 0.5 and title_ratio >= 0.3):
            score = 96
        return score

    # ------------------------------------------------------------------
    # Score parsing
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_score(raw: str) -> int | None:
        """Parse an LLM response string into a 0-100 integer score.

        Returns ``None`` when no parseable number is found.
        """
        import re

        raw = raw.strip()
        # Direct integer parse
        try:
            score = int(raw)
            return max(0, min(100, score))
        except ValueError:
            pass
        # Extract first 1-3 digit number from the string
        match = re.search(r"\b(\d{1,3})\b", raw)
        if match:
            score = int(match.group(1))
            return max(0, min(100, score))
        return None

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    @staticmethod
    def _get_litellm() -> Any:
        """Lazily import and return the ``litellm`` module.

        Returns ``None`` when the package is not available.
        """
        try:
            import litellm  # noqa: PLC0415 — deferred import

            return litellm
        except (ImportError, ModuleNotFoundError):
            logger.error("litellm is not installed — run 'pip install litellm'")
            return None


# ---------------------------------------------------------------------------
# G4 — Factual Consistency
# ---------------------------------------------------------------------------


class G4FactualConsistency:
    """Check if the extracted summary contradicts the source text.

    This gate sends an LLM prompt comparing the source content with the
    extracted summary (TL;DR) and asks the model to determine whether the
    summary contradicts the source.

    When a *gate_config* with retries is provided to :meth:`check`, the
    gate implements a retry chain with escalating context and different
    models per attempt.  On all retries exhausted the item is blocked and
    diagnostics are written to ``collections/<domain>/_failed/<item_id>.json``.

    Parameters
    ----------
    model : str
        LiteLLM model string (e.g. ``"openrouter/deepseek/deepseek-chat"``).
    collections_path : str | Path, optional
        Root path for the collections directory (default ``"collections"``).
    """

    SYSTEM_PROMPT = get_prompt("g4_factual_system")

    def __init__(
        self,
        model: str = "",
        collections_path: str | Path = "collections",
        json_mode: bool = False,
        timeout: float | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        # Issue #195: an empty model resolves to the deployment's configured
        # judgment model (llm.judgment_model → llm.model → loud error), never
        # a code-constant guess.  Callers with no config pass model explicitly.
        if not model:
            model = _resolve_deployment_judgment_model("g4_factual")
        self._model = model
        self._collections_path = Path(collections_path)
        self._json_mode = json_mode
        self._timeout = timeout
        self._api_key = api_key
        self._base_url = base_url

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    gate_name = "G4-SummaryFactual"
    category = "hard"

    def check(
        self,
        ctx: GateContext | Item | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Compare the item's content with its extraction summary via LLM.

        Accepts a :class:`GateContext` or the legacy
        ``check(item, extraction, gate_config=None)`` form.  When
        ``gate_config.retries`` > 0 the gate runs ``1 + retries`` attempts
        with escalating context and a different model per attempt; when the
        retries are exhausted the item is blocked and ``_failed/``
        diagnostics are written.  Without a retry config the single-call
        advisory path is used.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.item
        extraction = c.extraction
        if item is None or extraction is None:
            raise TypeError("G4-SummaryFactual.check() requires item and extraction")
        gate_config = c.gate_config

        if not extraction.tl_dr:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                flagged=False,
                details={
                    "contradiction": False,
                    "explanation": "No summary to check",
                },
            )

        retries = gate_config.retries if gate_config is not None else 0
        retrying = retries > 0
        retry_models = (
            list(gate_config.retry_models) if gate_config is not None and retrying else []
        )
        if not retry_models and retrying:
            # Issue #1018: no explicit escalation models -> use the
            # deployment's own fallback chain, never a code-constant list.
            retry_models = _resolve_escalation_models(exclude=self._model)
        models = [self._model] + retry_models

        retry_log: list[dict[str, Any]] = []
        last_error: str | None = None

        llm_api_key, llm_base_url = self._api_key, self._base_url
        if llm_api_key is None and llm_base_url is None:
            llm_api_key, llm_base_url = _llm_credentials()

        def _attempt(attempt: RetryAttempt) -> QualityResult | None:
            nonlocal last_error
            model = attempt.model or self._model
            try:
                user_content = f"SOURCE TEXT: {item.content[:4000]}\n\nSUMMARY: {extraction.tl_dr}"
                if attempt.index > 0 and retry_log:
                    prev = retry_log[-1]
                    if prev.get("explanation"):
                        user_content += (
                            f"\n\nPREVIOUS ASSESSMENT: The summary was previously "
                            f"flagged as potentially contradictory:\n"
                            f"{prev['explanation']}\n\n"
                            f"Please re-evaluate carefully."
                        )

                with agent_stage("g4"):
                    response = call_with_fallback(
                        model=model,
                        messages=[
                            {"role": "system", "content": self.SYSTEM_PROMPT},
                            {"role": "user", "content": user_content},
                        ],
                        json_mode=self._json_mode,
                        max_tokens=2000,
                        temperature=0.0,
                        timeout=self._timeout,
                        api_key=llm_api_key,
                        base_url=llm_base_url,
                        disable_thinking=False,
                    )

                raw_content: str = response.choices[0].message.content
                parsed = parse_json_response(raw_content)
                # Issue #1027: a well-formed JSON body without an explicit
                # verdict is NOT a pass.  Treat a missing/null
                # ``contradiction`` as an unjudged response (the except path
                # below records judged=False and blocks storage) instead of
                # defaulting to "no contradiction".
                verdict = parsed.get("contradiction")
                if verdict is None:
                    raise KeyError("missing 'contradiction' field in LLM response")
                contradiction = bool(verdict)
                explanation = str(parsed.get("explanation", ""))

                if not contradiction:
                    return QualityResult(
                        gate_name=self.gate_name,
                        passed=True,
                        score=1.0,
                        flagged=False,
                        details={
                            "contradiction": False,
                            "explanation": explanation,
                            "retry_count": attempt.index,
                            "retries": list(retry_log),
                        },
                    )

                retry_log.append(
                    {
                        "attempt": attempt.number,
                        "model": model,
                        "contradiction": True,
                        "explanation": explanation,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    }
                )
                return None

            except (json.JSONDecodeError, KeyError, AttributeError) as exc:
                logger.warning("G4 malformed LLM response (attempt %d): %s", attempt.number, exc)
                if not retrying:
                    return QualityResult(
                        gate_name=self.gate_name,
                        passed=False,
                        flagged=True,
                        # Issue #195: an unparseable LLM response is NOT a
                        # genuine contradiction verdict — the gate could not
                        # judge.
                        judged=False,
                        details={
                            "contradiction": None,
                            "action": "block",
                            "explanation": f"Failed to parse LLM response: {exc}",
                        },
                    )
                retry_log.append(
                    {
                        "attempt": attempt.number,
                        "model": model,
                        "error": f"Failed to parse LLM response: {exc}",
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    }
                )
                last_error = str(exc)
                return None

            except Exception as exc:
                logger.warning("G4 LLM call failed (attempt %d): %s", attempt.number, exc)
                if not retrying:
                    return QualityResult(
                        gate_name=self.gate_name,
                        passed=False,
                        flagged=True,
                        # Issue #195: an LLM-call failure is NOT a
                        # contradiction verdict — the gate could not judge.
                        judged=False,
                        details={
                            "contradiction": None,
                            "action": "block",
                            "explanation": f"LLM check failed: {exc}",
                        },
                    )
                retry_log.append(
                    {
                        "attempt": attempt.number,
                        "model": model,
                        "error": f"LLM check failed: {exc}",
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    }
                )
                last_error = str(exc)
                return None

        result, attempts = retry_with_escalation(_attempt, models=models, retries=retries)
        if result is not None:
            return result

        if retrying:
            self._write_failed_diagnostics(item, extraction, retry_log, last_error)
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                flagged=True,
                score=0.0,
                # Issue #195: exhausting the retries on LLM FAILURE is not a
                # genuine contradiction verdict — judged=False marks
                # NOT_JUDGED; the hard-gate block stays either way.
                judged=(last_error is None),
                details={
                    "contradiction": last_error is None,
                    "action": "block",
                    "retry_count": len(retry_log),
                    "attempts": attempts,
                    "retries": list(retry_log),
                    "explanation": (
                        f"All {attempts} attempt(s) exhausted. Last error: {last_error}"
                        if last_error
                        else f"All {attempts} attempt(s) exhausted. Summary contradicts source."
                    ),
                },
            )

        fallback_explanation = (
            retry_log[0].get("explanation", "Contradiction detected")
            if retry_log
            else "Contradiction detected"
        )
        return QualityResult(
            gate_name=self.gate_name,
            passed=False,
            flagged=True,
            score=0.0,
            details={
                "contradiction": True,
                "action": "block",
                "explanation": fallback_explanation,
            },
        )

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _write_failed_diagnostics(
        self,
        item: Item,
        extraction: ExtractionResult,
        retries: list[dict[str, Any]],
        final_error: str | None,
    ) -> None:
        """Write blocked-item diagnostics to ``collections/<domain>/_failed/<item_id>.json``."""
        domain = item.domain or "unknown"
        failed_dir = self._collections_path / domain / "_failed"
        failed_dir.mkdir(parents=True, exist_ok=True)

        diagnostics = {
            "item_id": item.id,
            "source_url": item.source_url,
            "retries": retries,
            "final_error": final_error,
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
            "G4 blocked item %s — diagnostics written to %s",
            item.id,
            failed_path,
        )

    @staticmethod
    def _get_litellm() -> Any:
        """Lazily import and return the ``litellm`` module.

        Returns ``None`` when the package is not available (graceful
        degradation for environments where LiteLLM is not installed).
        """
        try:
            import litellm  # noqa: PLC0415 — deferred import

            return litellm
        except (ImportError, ModuleNotFoundError):
            logger.error("litellm is not installed — run 'pip install litellm'")
            return None


# ---------------------------------------------------------------------------
# G5 — Translation Accuracy
# ---------------------------------------------------------------------------


class G5TranslationAccuracy:
    """Check if the translation faithfully represents the source text.

    This gate sends an LLM prompt comparing the source content with its
    translation and asks the model to determine whether the translation
    faithfully preserves meaning, tone, and factual claims.

    The gate is **advisory only** — it never blocks or fails items.

    Parameters
    ----------
    model : str
        LiteLLM model string (e.g. ``"openrouter/deepseek/deepseek-chat"``).
    """

    SYSTEM_PROMPT = get_prompt("g5_translation_system")

    def __init__(
        self,
        model: str = "",
        json_mode: bool = False,
        timeout: float | None = None,
    ) -> None:
        # Issue #195: empty model resolves to the deployment judgment model
        # (llm.judgment_model → llm.model → loud error), never a code guess.
        if not model:
            model = _resolve_deployment_judgment_model("g5_translation")
        self._model = model
        self._json_mode = json_mode
        self._timeout = timeout

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    gate_name = "G5-TranslationAccuracy"
    category = "soft"

    def check(
        self,
        ctx: GateContext | Item | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Compare the item's content with its translation via a single LLM call.

        Accepts a :class:`GateContext` or the legacy
        ``check(item, extraction)`` form.  Unfaithful translations are
        flagged; an LLM failure or malformed response yields
        ``faithful=None`` with ``judged=False``.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.item
        extraction = c.extraction
        if item is None or extraction is None:
            raise TypeError("G5-TranslationAccuracy.check() requires item and extraction")

        translation = (extraction.custom_fields or {}).get("translation", "")

        # No translation to check — trivially accurate
        if not translation:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                flagged=False,
                details={
                    "faithful": True,
                    "explanation": "No translation to check",
                    "issues": [],
                },
            )

        llm_api_key, llm_base_url = _llm_credentials()

        try:
            with agent_stage("g5"):
                response = call_with_fallback(
                    model=self._model,
                    messages=[
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {
                            "role": "user",
                            "content": (
                                f"SOURCE TEXT: {item.content[:4000]}\n\nTRANSLATION: {translation}"
                            ),
                        },
                    ],
                    json_mode=self._json_mode,
                    max_tokens=1500,
                    temperature=0.0,
                    timeout=self._timeout,
                    api_key=llm_api_key,
                    base_url=llm_base_url,
                    disable_thinking=False,
                )

            content: str = response.choices[0].message.content
            parsed = parse_json_response(content)
            faithful = bool(parsed.get("faithful", False))
            explanation = str(parsed.get("explanation", ""))
            issues = list(parsed.get("issues", []))

            return QualityResult(
                gate_name=self.gate_name,
                passed=faithful,
                score=1.0 if faithful else 0.0,
                flagged=not faithful,
                details={
                    "faithful": faithful,
                    "explanation": explanation,
                    "issues": issues,
                },
            )

        except (json.JSONDecodeError, KeyError, AttributeError) as exc:
            logger.warning("G5 malformed LLM response: %s", exc)
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                flagged=True,
                # Issue #195: unparseable LLM response = could not judge.
                judged=False,
                details={
                    "faithful": None,
                    "explanation": f"Failed to parse LLM response: {exc}",
                    "issues": [],
                },
            )

        except Exception as exc:
            logger.warning("G5 LLM call failed: %s", exc)
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                flagged=True,
                # Issue #195: LLM failure (401/timeout/ghost) = could not
                # judge — never a genuine "unfaithful" verdict.
                judged=False,
                details={
                    "faithful": None,
                    "explanation": f"LLM check failed: {exc}",
                    "issues": [],
                },
            )

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    @staticmethod
    def _get_litellm() -> Any:
        """Lazily import and return the ``litellm`` module.

        Returns ``None`` when the package is not available (graceful
        degradation for environments where LiteLLM is not installed).
        """
        try:
            import litellm  # noqa: PLC0415 — deferred import

            return litellm
        except (ImportError, ModuleNotFoundError):
            logger.error("litellm is not installed — run 'pip install litellm'")
            return None


# ---------------------------------------------------------------------------
# G7 — Entity / Number Fact Consistency (deterministic, no LLM)
# ---------------------------------------------------------------------------

#: Honest-hedge phrases.  A sentence containing any of these is NEVER flagged
#: (issues #179/#191): "not disclosed in the available sources" is CORRECT
#: behavior, not a defect.  Matched case-insensitively; the CJK entries match
#: verbatim.
_HEDGE_PHRASES: tuple[str, ...] = (
    "not disclosed",
    "not provided",
    "not available",
    "not specified",
    "not stated",
    "not mentioned",
    "not reported",
    "not given",
    "not clear",
    "not known",
    "no data",
    "no information",
    "undisclosed",
    "unavailable",
    "unknown",
    "未披露",
    "未提供",
    "未明确",
    "未提及",
    "未说明",
    "暂无",
    "不详",
    "未知",
    "尚无",
    "没有提供",
    "无数据",
)

#: ASCII digit runs with optional thousands separators / decimals.  The suffix
#: alternation is ordered longest-first so ``百万`` wins over ``万``.  ``M``
#: (million) is uppercase-only because lowercase ``m`` is ambiguous with
#: minutes/metres.
_NUMBER_RE = re.compile(
    r"(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+)"
    r"(?P<suffix>"
    r"percent|percentage|thousand|million|billion|trillion"
    r"|千万|百万|十亿|万亿|K|M|B|T|k|%|千|万|亿"
    r")?"
)

#: CJK numeral sequences (2+ chars): 十三 / 五百万 / 一百二十三.  Length 2+
#: avoids parsing the ubiquitous single 一 inside ordinary words ("第一").
_CN_NUMERAL_RE = re.compile(
    r"[\u3007\u96f6\u4e00\u4e8c\u4e24\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d"
    r"\u5341\u767e\u5343\u4e07\u4ebf]{2,}"
)

_CN_DIGITS: dict[str, int] = {
    "零": 0,
    "〇": 0,
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}
_CN_UNITS: dict[str, int] = {"十": 10, "百": 100, "千": 1000}
_CN_SECTIONS: dict[str, int] = {"万": 10000, "亿": 100000000}
_SUFFIX_MULTIPLIERS: dict[str, float] = {
    "k": 1e3,
    "thousand": 1e3,
    "千": 1e3,
    "m": 1e6,
    "million": 1e6,
    "百万": 1e6,
    "b": 1e9,
    "billion": 1e9,
    "十亿": 1e9,
    "t": 1e12,
    "trillion": 1e12,
    "万亿": 1e12,
    "万": 1e4,
    "千万": 1e7,
    "亿": 1e8,
}
_PERCENT_SUFFIXES: frozenset[str] = frozenset({"%", "percent", "percentage"})

#: Relative tolerance for "the claim is a rounding of a source value".
#: Deliberately forgiving: the dominant failure mode is flagging a legitimate
#: paraphrase, which is why the gate ships soft/flag-only by default.
_REL_TOLERANCE = 0.05

#: Split after sentence punctuation that is followed by whitespace/end.  The
#: look-ahead keeps decimal points ("48.2") inside one sentence.
_SENTENCE_RE = re.compile(r"(?<=[.!?。！？])(?=\s|$)")


def _parse_chinese_number(text: str) -> float | None:
    """Parse a CJK numeral sequence (十三 / 五百万 / 一百二十三) to a float."""
    total = 0.0
    section = 0.0
    number = 0.0
    for ch in text:
        if ch in _CN_DIGITS:
            number = float(_CN_DIGITS[ch])
        elif ch in _CN_UNITS:
            unit = _CN_UNITS[ch]
            if number == 0:
                number = 1.0
            section += number * unit
            number = 0.0
        elif ch in _CN_SECTIONS:
            unit = _CN_SECTIONS[ch]
            section += number
            if section == 0:
                section = 1.0
            total += section * unit
            section = 0.0
            number = 0.0
        else:
            return None
    return total + section + number


def _extract_numbers(text: str) -> list[tuple[float, bool, str]]:
    """Extract ``(value, is_percent, raw)`` numeric tokens from *text*.

    Normalises thousands separators, K/M/B/T suffixes, percent units, and CJK
    numerals to a single canonical float so `1,200,000`, `1.2 million`, and
    `120万` compare equal.
    """
    found: list[tuple[float, bool, str]] = []
    for match in _NUMBER_RE.finditer(text):
        raw_num = match.group("num")
        raw_suffix = (match.group("suffix") or "").strip()
        try:
            value = float(raw_num.replace(",", ""))
        except ValueError:
            continue
        suffix = raw_suffix.lower()
        raw = match.group(0).strip()
        if suffix in _PERCENT_SUFFIXES:
            found.append((value, True, raw))
        elif suffix in _SUFFIX_MULTIPLIERS:
            found.append((value * _SUFFIX_MULTIPLIERS[suffix], False, raw))
        else:
            found.append((value, False, raw))
    for cn_match in _CN_NUMERAL_RE.finditer(text):
        cn_value = _parse_chinese_number(cn_match.group(0))
        if cn_value is not None:
            found.append((cn_value, False, cn_match.group(0)))
    return found


def _scalar_close(a: float, b: float, tolerance: float) -> bool:
    """True when *a* equals *b*, rounds to it, or is within relative tolerance."""
    if a == b:
        return True
    if b == 0:
        return a == 0
    if abs(a - b) / abs(b) <= tolerance:
        return True
    return any(a == round(b, ndigits) for ndigits in (0, 1, -1, -2))


def _value_matches_source(
    claim: float,
    is_percent: bool,
    source_values: list[tuple[float, bool, str]],
    tolerance: float,
) -> bool:
    """True when *claim* has an equivalent (or percent-equivalent) source value."""
    for source_value, source_percent, _ in source_values:
        if _scalar_close(claim, source_value, tolerance):
            return True
        if source_percent and _scalar_close(claim, source_value / 100.0, tolerance):
            return True
        if (
            not source_percent
            and 0 < source_value <= 1.0
            and _scalar_close(claim, source_value * 100.0, tolerance)
        ):
            return True
    return False


def _is_hedged(sentence: str) -> bool:
    """True when *sentence* is an honest "not in the sources" hedge."""
    low = sentence.lower()
    return any(phrase in low for phrase in _HEDGE_PHRASES)


def _candidate_sentences(extraction: ExtractionResult) -> list[str]:
    """Return the extraction prose units eligible for fact checking."""
    texts: list[str] = []
    if extraction.title:
        texts.append(extraction.title)
    if extraction.tl_dr:
        texts.extend(_SENTENCE_RE.split(extraction.tl_dr))
    for point in extraction.key_points:
        if isinstance(point, str):
            texts.append(point)
    return [text.strip() for text in texts if text and text.strip()]


def _entity_names(extraction: ExtractionResult) -> list[str]:
    """Return named entities from the structured extraction output."""
    names: list[str] = []
    for entity in extraction.entities:
        if isinstance(entity, dict):
            name = entity.get("name") or entity.get("text")
            if isinstance(name, str) and name.strip():
                names.append(name.strip())
        elif isinstance(entity, str) and entity.strip():
            names.append(entity.strip())
    return names


def _prose_entity_claims(extraction: ExtractionResult) -> list[tuple[str, str]]:
    """Multi-token proper-noun claims in the extraction prose (issue #1223).

    G7 already checks the STRUCTURED ``entities`` list against the source, but
    the observed misattribution ("Portuguese Prime Minister Passos Coelho" for
    a source naming only "Seguro") lived in the ``tl_dr`` prose, not in that
    list.  This extracts multi-token Title-Case phrases from the title / TL;DR
    / key points so they can be checked the same way.  Only multi-token
    phrases are considered — a single capitalised word is too often a
    sentence-initial name or an acronym the source spells out, and the
    precision model in :mod:`autoinfo.grounding` deliberately declines those.
    Honest hedges are skipped.  Deterministic, no LLM.
    """
    from autoinfo.grounding import _entity_claims  # noqa: PLC0415 - deferred

    claims: list[tuple[str, str]] = []
    seen: set[str] = set()
    for sentence in _candidate_sentences(extraction):
        if _is_hedged(sentence):
            continue
        for claim in _entity_claims(sentence):
            if " " not in claim or claim in seen:
                continue
            seen.add(claim)
            claims.append((claim, sentence[:240]))
    return claims


def _prose_geo_claims(extraction: ExtractionResult, source_text: str) -> list[tuple[str, str]]:
    """Single-token country / demonym claims the source does not name (#1237).

    G7's prose-entity check (:func:`_prose_entity_claims`) considers only
    multi-token Title-Case runs, so a one-word country substitution ("em
    Portugal" for a Spain story) escaped it.  Country names are the exception
    to the multi-token precision rule: the gazetteer in
    :mod:`autoinfo.grounding` identifies them unambiguously, and the
    extraction prompt already forbids naming a place the article does not
    (``EXTRACTION_ENTITY_FIDELITY_CONSTRAINT``).  Honest hedges are skipped.
    Deterministic, no LLM.
    """
    from autoinfo.grounding import ungrounded_geo_entities  # noqa: PLC0415 - deferred

    claims: list[tuple[str, str]] = []
    for sentence in _candidate_sentences(extraction):
        if _is_hedged(sentence):
            continue
        for canonical in ungrounded_geo_entities(sentence, source_text):
            claims.append((canonical, sentence[:240]))
    return claims


def _entity_supported(name: str, source_lower: str) -> bool:
    """True when *name* (or a significant token of it) appears in the source."""
    normalized = name.lower().strip()
    if not normalized:
        return True
    if normalized in source_lower:
        return True
    # Short all-caps acronyms (IVF, GDP, API): the source may use the expanded
    # form and no dictionary can map it reliably, so never flag them.
    letters = "".join(ch for ch in name if ch.isalpha())
    if letters and letters.isupper() and len(letters) <= 6:
        return True
    tokens = re.findall(r"[a-z0-9]{3,}|[\u4e00-\u9fff]{2,}", normalized)
    if not tokens:
        return True
    for token in tokens:
        if re.fullmatch(r"[a-z0-9]+", token):
            if re.search(rf"\b{re.escape(token)}\b", source_lower):
                return True
        elif token in source_lower:
            return True
    return False


class G7EntityFactConsistency:
    """Deterministic entity / number fact check against the source item.

    Scans the LLM extraction's prose (title, TL;DR, key points) and its
    structured entity names for numeric claims and named entities that do not
    appear anywhere in the source item's title/content.  A number is supported
    when an equivalent value occurs in the source after normalisation:
    thousands separators, K/M/B/T suffixes, percent↔fraction, CJK numerals
    (五百万), and rounding within a 5% relative tolerance.

    **Deterministic.**  No LLM call, no network socket; the same input always
    yields the same verdict.  Complements the LLM-based G4, which can miss a
    fabricated figure that never directly contradicts the source prose.

    **Honest hedges are never flagged** (#179/#191).  A sentence containing
    "not disclosed" / "not provided" / "未披露" / "暂无" is skipped entirely,
    even when it contains a number.

    **Soft by default.**  The dominant failure mode is over-flagging a
    legitimate paraphrase or an unverifiable derivation (e.g. a currency
    conversion whose rate is not in the source).  The gate therefore ships
    ``action="flag"``; operators may raise it to ``block`` per domain via the
    ``quality_gates.G7`` config key.

    **Documented non-goals** — this gate does NOT catch: qualitative claims,
    causal/motive assertions, proper-noun renaming via paraphrase, or numeric
    derivations that are arithmetically valid but absent verbatim (unit
    conversions).  It only proves "the number/name appears in the source".
    """

    gate_name = "G7-EntityFactConsistency"
    category = "soft"

    def __init__(self, *, relative_tolerance: float = _REL_TOLERANCE) -> None:
        self._relative_tolerance = relative_tolerance

    def check(
        self,
        ctx: GateContext | Item | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Flag extraction claims that cannot be traced to the source item.

        Accepts a :class:`GateContext` or the legacy
        ``check(item, extraction, gate_config=None)`` form.  Unsupported
        numeric/entity claims land in ``details["unsupported_claims"]``;
        ``action="block"`` fails the gate, the default ``"flag"`` passes it
        flagged.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        item = c.item
        extraction = c.extraction
        if item is None or extraction is None:
            raise TypeError("G7-EntityFactConsistency.check() requires item and extraction")
        gate_config = c.gate_config
        action = gate_config.action if gate_config is not None else "flag"
        source_lower = f"{item.title}\n{item.content}".lower()
        source_values = _extract_numbers(source_lower)

        unsupported: list[dict[str, object]] = []
        checked = 0
        for sentence in _candidate_sentences(extraction):
            if _is_hedged(sentence):
                continue
            for value, is_percent, raw in _extract_numbers(sentence):
                checked += 1
                if not _value_matches_source(
                    value, is_percent, source_values, self._relative_tolerance
                ):
                    unsupported.append({"kind": "number", "claim": raw, "sentence": sentence[:240]})

        entity_names = _entity_names(extraction)
        for name in entity_names:
            if not _entity_supported(name, source_lower):
                unsupported.append({"kind": "entity", "claim": name})

        # Issue #1223: the misattribution the review found lived in the TL;DR
        # prose, not in the structured entity list.  Check multi-token proper
        # nouns there too (single-token claims are declined for precision).
        for claim, sentence in _prose_entity_claims(extraction):
            if not _entity_supported(claim, source_lower):
                unsupported.append(
                    {"kind": "prose_entity", "claim": claim, "sentence": sentence}
                )

        # Issue #1237: a ONE-WORD country substitution ("em Portugal" for a
        # Spain story) is the precision rule's residual.  Country names are
        # identified unambiguously by the grounding gazetteer, so they are
        # checked even as single tokens.
        for claim, sentence in _prose_geo_claims(
            extraction, f"{item.title}\n{item.content}"
        ):
            unsupported.append(
                {"kind": "geo_entity", "claim": claim, "sentence": sentence}
            )

        total_checked = checked + len(entity_names)
        flagged = bool(unsupported)
        passed = not (flagged and action == "block")
        score = 1.0 if not flagged else max(0.0, 1.0 - len(unsupported) / max(1, total_checked))
        explanation = (
            "All numeric/entity claims trace to the source"
            if not flagged
            else f"{len(unsupported)} claim(s) not found in the source"
        )
        return QualityResult(
            gate_name=self.gate_name,
            passed=passed,
            score=score,
            flagged=flagged,
            details={
                "action": action,
                "checked_claims": total_checked,
                "unsupported_claims": unsupported,
                "explanation": explanation,
            },
        )


# ---------------------------------------------------------------------------
# D1 — Product Completeness
# ---------------------------------------------------------------------------


class D1ProductCompleteness:
    """Verify that a delivered product contains all required sections.

    Checks for the presence and non-emptiness of sections like
    ``key_findings``, ``summary``, and ``recommendations`` in the
    product output dict.

    This gate runs at **output time** for PROCESSED products only.
    It is **skipped** for RAW products.

    Parameters
    ----------
    action_on_failure:
        What to do when the check fails.  One of ``"block"``, ``"fallback"``,
        ``"flag"``.  Defaults to ``"block"``.
    required_sections:
        List of section keys that must be present and non-empty.
        Defaults to ``["key_findings", "summary", "recommendations"]``.
    """

    gate_type: Literal["delivery"] = "delivery"
    gate_name = "D1-ProductCompleteness"
    category = "delivery"

    def __init__(
        self,
        action_on_failure: str = "block",
        required_sections: list[str] | None = None,
    ) -> None:
        self.action_on_failure = action_on_failure
        self.required_sections = required_sections or [
            "key_findings",
            "summary",
            "recommendations",
        ]

    def check(
        self,
        ctx: GateContext | dict[str, Any] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Check the product output in *ctx* for completeness.

        Accepts a :class:`GateContext` or the legacy
        ``check(product_output, context=None)`` form.  RAW products skip the
        check entirely; PROCESSED products must carry every required section.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        product_output = c.product_output or {}
        gate_ctx = c.context or {}
        product_type = product_output.get("product_type") or gate_ctx.get("product_type", "")

        # RAW products skip delivery-gate checks
        if product_type.upper() == "RAW":
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details={
                    "skipped": True,
                    "reason": "RAW product type — delivery gates skipped",
                },
            )

        # Agent-format outputs (JSON-LD: KnowledgeDigest/KnowledgeReport/
        # KnowledgePresentation/... — identified by "@type") use a different
        # content contract than PROCESSED markdown products: the
        # key_findings/summary/recommendations sections do not exist in
        # JSON-LD.  Check the agent-native shape instead: at least one
        # entry with a real source_url (title is optional — KnowledgeDigest
        # carries no top-level title) (issue #217).
        if "@type" in product_output or str(product_output.get("format", "")) == "agent":
            entries = product_output.get("entries") or product_output.get("items") or []
            has_title = bool(str(product_output.get("title") or "").strip())
            ok = len(entries) > 0
            if ok:
                return QualityResult(
                    gate_name=self.gate_name,
                    passed=True,
                    score=1.0,
                    details={
                        "required_sections": ["entries"],
                        "all_present": True,
                        "agent_format": True,
                        "entry_count": len(entries),
                        "has_title": has_title,
                    },
                )
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "agent_format": True,
                    "missing_sections": [],
                    "empty_sections": ["entries"],
                    "error": (
                        f"agent output incomplete: title={'yes' if has_title else 'no'}, "
                        f"entries={len(entries)}"
                    ),
                },
            )

        # Presentation products (markdown/html decks) are complete when the
        # deck carries real slide content; the key_findings/summary/
        # recommendations contract does not apply to decks (issue #217
        # follow-up).
        if product_type == "presentation":
            import re as _re  # noqa: PLC0415

            body = str(product_output.get("body") or "")
            text_len = len(_re.sub(r"<[^>]+>", " ", body).strip())
            if text_len >= 200:
                return QualityResult(
                    gate_name=self.gate_name,
                    passed=True,
                    score=1.0,
                    details={
                        "required_sections": ["body"],
                        "all_present": True,
                        "presentation_format": True,
                        "content_chars": text_len,
                    },
                )
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "presentation_format": True,
                    "missing_sections": [],
                    "empty_sections": ["body"],
                    "error": (f"presentation incomplete: only {text_len} content chars"),
                },
            )

        missing: list[str] = []
        empty: list[str] = []

        for section in self.required_sections:
            val = product_output.get(section)
            if val is None or section not in product_output:
                missing.append(section)
            elif isinstance(val, str) and not val.strip():
                empty.append(section)
            elif isinstance(val, (list, dict)) and len(val) == 0:
                empty.append(section)

        if not missing and not empty:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details={
                    "required_sections": list(self.required_sections),
                    "all_present": True,
                },
            )

        passed = self.action_on_failure != "block"

        # Dispatch D1-BLOCKED alert when gate blocks delivery
        if self.action_on_failure == "block":
            self._dispatch_d1_alert(product_output, gate_ctx, missing, empty)

        return QualityResult(
            gate_name=self.gate_name,
            passed=passed,
            score=0.0,
            flagged=True,
            details={
                "action": self.action_on_failure,
                "missing_sections": missing,
                "empty_sections": empty,
                "required_sections": list(self.required_sections),
                "error": (f"Missing sections: {missing}; empty sections: {empty}"),
            },
        )

    # ------------------------------------------------------------------
    # D1 alert dispatch
    # ------------------------------------------------------------------

    def _dispatch_d1_alert(
        self,
        product_output: dict[str, Any],
        context: dict[str, Any],
        missing: list[str],
        empty: list[str],
    ) -> None:
        """Dispatch a D1-BLOCKED alert via existing alert infrastructure.

        Only called when the gate action_on_failure is ``"block"``.
        Uses :func:`autoinfo.alerts._dispatch_notification` to send the
        alert through configured channels (webhook or email).

        The notification gracefully degrades if no channel is configured.
        """
        try:
            from autoinfo.alerts import _dispatch_notification  # noqa: PLC0415
            from autoinfo.models import AlertRule, Item  # noqa: PLC0415

            domain = str(context.get("domain", product_output.get("domain", "unknown")))
            product_id = str(context.get("product_id", product_output.get("product_id", "unknown")))

            parts: list[str] = []
            if missing:
                parts.append(f"missing sections: {missing}")
            if empty:
                parts.append(f"empty sections: {empty}")
            reason = "; ".join(parts) if parts else "incomplete product"

            rule = AlertRule(
                id="D1-BLOCKED",
                domain=domain,
                channel="webhook",
                enabled=True,
            )
            item = Item(
                id=product_id,
                source_name="D1 gate",
                source_type="delivery_gate",
                source_url="",
                title=f"D1-BLOCKED: {product_id}",
                content=(
                    f"D1 product completeness check blocked delivery. "
                    f"Domain: {domain}. Product: {product_id}. "
                    f"Reason: {reason}"
                ),
                domain=domain,
            )

            result = _dispatch_notification(rule, item, domain)
            logger.warning(
                "D1-BLOCKED alert dispatched: product=%s domain=%s status=%s",
                product_id,
                domain,
                result.get("status", "unknown"),
            )
        except Exception:
            logger.warning("Failed to dispatch D1-BLOCKED alert", exc_info=True)


# ---------------------------------------------------------------------------
# D2 — Format Integrity
# ---------------------------------------------------------------------------


class _HTMLValidator(html.parser.HTMLParser):
    """Minimal HTML validator — tracks tag balance.

    Python's :class:`html.parser.HTMLParser` never raises parse errors
    for malformed HTML (since Python 3.5).  This subclass tracks
    opening/closing tag balance using a stack so that mismatched or
    unclosed tags can be detected.
    """

    _SELF_CLOSING = frozenset(
        {
            "br",
            "hr",
            "img",
            "input",
            "meta",
            "link",
            "area",
            "base",
            "col",
            "embed",
            "source",
            "track",
            "wbr",
        }
    )

    def __init__(self) -> None:
        super().__init__()
        self._tag_stack: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        # Void / self-closing elements are never expected to have a closing tag
        if tag.lower() not in self._SELF_CLOSING:
            self._tag_stack.append(tag.lower())

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if tag_lower in self._SELF_CLOSING:
            return
        if self._tag_stack and self._tag_stack[-1] == tag_lower:
            self._tag_stack.pop()
        elif tag_lower in self._tag_stack:
            # Tag mismatch — close up to the matching open tag
            while self._tag_stack and self._tag_stack[-1] != tag_lower:
                mismatched = self._tag_stack.pop()
                self.errors.append(f"Unclosed tag <{mismatched}> closed by </{tag_lower}>")
            if self._tag_stack:
                self._tag_stack.pop()
        else:
            self.errors.append(f"Unexpected closing tag </{tag_lower}>")

    def is_valid(self) -> bool:
        """Return ``True`` when no tag-balance errors were found."""
        if self._tag_stack:
            for unclosed in self._tag_stack:
                self.errors.append(f"Unclosed tag <{unclosed}>")
        return len(self.errors) == 0


class D2FormatIntegrity:
    """Verify that the rendered output parses correctly for its format.

    For *html* output, attempts to parse with :class:`html.parser.HTMLParser`.
    For *json* output, attempts ``json.loads``.
    For *markdown* output, the check is trivially skipped (Markdown is
    always renderable).

    In addition to format integrity, this gate performs a **ToS delivery
    compliance** check on every entry's source classification (F46):

    - For **RAW** products (API/webhook/export): entries from
      ``"restricted"`` or ``"sensitive"`` sources **block** delivery.
    - For **PROCESSED** products (digest/report/tutorial): entries from
      ``"restricted"`` or ``"sensitive"`` sources are **allowed** but a
      compliance notice is attached.

    This gate runs at **output time** for both RAW and PROCESSED products.
    Format integrity is only checked for PROCESSED products.

    Parameters
    ----------
    action_on_failure:
        What to do when the check fails.  One of ``"block"``, ``"fallback"``,
        ``"flag"``.  Defaults to ``"fallback"``.
    """

    gate_type: Literal["delivery"] = "delivery"

    # ------------------------------------------------------------------
    # Tier → ToS classification mapping (consistent with SourceConfig)
    # ------------------------------------------------------------------
    _TIER_TOS_MAP: dict[int, str] = {1: "open", 2: "licensed", 3: "restricted", 4: "sensitive"}
    _RESTRICTED_TOS: frozenset[str] = frozenset({"restricted", "sensitive"})

    def __init__(
        self,
        action_on_failure: str = "fallback",
        allow_processed_from_restricted: bool = False,
    ) -> None:
        self.action_on_failure = action_on_failure
        # 默认 False = 失败关闭（fail-closed）：受限/敏感来源的内容，即使已被加工成
        # PROCESSED 产物，也一律拦截。要放行必须显式传 True（一次有记录的决策），
        # 以此把「不做违法采集」这条硬约束落成代码强制点，而不是靠自觉。
        self.allow_processed_from_restricted = allow_processed_from_restricted

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def tos_delivery_check(
        self,
        product_output: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> QualityResult:
        """Check ToS delivery compliance for each entry in *product_output*.

        For every entry, determines the source ``tos_classification``.
        If any entry originates from a ``"restricted"`` or ``"sensitive"``
        source:

        - **RAW** products are **blocked**.
        - **PROCESSED** products are **also blocked by default** (fail-closed).
          Pass ``allow_processed_from_restricted=True`` to override — that is a
          deliberate, auditable decision, not a default.

        Parameters
        ----------
        product_output:
            The rendered product output dict.  Must contain
            ``product_type`` and optionally ``entries`` (list of entry
            dicts, each with ``quality_tier`` or ``tos_classification``).

        context:
            Optional context dict (reserved).

        Returns
        -------
        QualityResult
            For RAW blocked: ``passed=False``, ``flagged=True``,
            ``action="block"``, ``tos_blocked=True``.
            For PROCESSED with restricted sources: ``passed=True``,
            ``tos_compliance_notice=True``.
            For no restricted sources: ``passed=True``,
            ``tos_blocked=False``.
        """
        ctx = context or {}
        product_type = product_output.get("product_type") or ctx.get("product_type", "")
        entries: list[dict[str, Any]] = product_output.get("entries", [])

        restricted_entries: list[dict[str, Any]] = []

        for entry in entries:
            # Prefer explicit ``tos_classification`` field; fall back to
            # ``quality_tier`` → tier-to-TOS mapping
            tos: str = entry.get("tos_classification", "")
            if not tos:
                tier: int = entry.get("quality_tier", 1)
                tos = self._TIER_TOS_MAP.get(tier, "open")

            if tos in self._RESTRICTED_TOS:
                restricted_entries.append(
                    {
                        "entry_id": entry.get("entry_id", ""),
                        "title": entry.get("title", ""),
                        "tos_classification": tos,
                        "source_url": entry.get("source_url", ""),
                    }
                )

        if not restricted_entries:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details={"tos_blocked": False},
            )

        classifications = sorted({e["tos_classification"] for e in restricted_entries})
        count = len(restricted_entries)

        if product_type.upper() == "RAW":
            # Single classification → clear message
            if len(classifications) == 1:
                error_msg = (
                    f"Delivery blocked: source tos_classification is "
                    f"{classifications[0]!r} ({count} entry{'s' if count > 1 else ''})"
                )
            else:
                error_msg = (
                    f"Delivery blocked: entries from "
                    f"{', '.join(repr(c) for c in classifications)} sources"
                )
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                score=0.0,
                flagged=True,
                details={
                    "tos_blocked": True,
                    "action": "block",
                    "blocked_count": count,
                    "classifications": classifications,
                    "error": error_msg,
                    "blocked_entries": restricted_entries[:10],
                },
            )

        # PROCESSED —— 默认**拦截**（fail-closed）
        # 返工原因（2026-10-02 独立交叉审查）：原实现把「受限/敏感来源 + PROCESSED」
        # 判为 passed=True、只附一句 compliance notice。提示不拦人：
        # 受限源内容只要经大模型「洗」成 digest/report 就能通过交付门，
        # 与「不做违法采集」这条硬约束直接冲突。
        if not self.allow_processed_from_restricted:
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                score=0.0,
                flagged=True,
                details={
                    "tos_blocked": True,
                    "action": "block",
                    "blocked_count": count,
                    "classifications": classifications,
                    "error": (
                        f"Delivery blocked: PROCESSED product carries {count} "
                        f"item{'s' if count > 1 else ''} from "
                        f"{', '.join(repr(c) for c in classifications)} source(s). "
                        f"Pass allow_processed_from_restricted=True "
                        f"only after an explicit decision."
                    ),
                    "blocked_entries": restricted_entries[:10],
                    "override_available": "allow_processed_from_restricted=True",
                },
            )

        # 显式放行（allow_processed_from_restricted=True）——仍附合规提示
        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=1.0,
            details={
                "tos_blocked": False,
                "tos_compliance_notice": True,
                "override_applied": "allow_processed_from_restricted=True",
                "compliance_message": (
                    f"Contains {count} item{'s apply' if count == 1 else 's'} "
                    f"from restricted/sensitive sources — for internal use only"
                ),
                "restricted_count": count,
                "classifications": classifications,
            },
        )

    gate_name = "D2-FormatIntegrity"
    category = "delivery"

    def check(
        self,
        ctx: GateContext | dict[str, Any] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Check format integrity and ToS delivery compliance on the product in *ctx*.

        Accepts a :class:`GateContext` or the legacy
        ``check(product_output, context=None)`` form.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        product_output = c.product_output or {}
        gate_ctx = c.context or {}
        product_type = product_output.get("product_type") or gate_ctx.get("product_type", "")

        # --- Step 1: ToS delivery compliance check (all product types) ----
        tos_result = self.tos_delivery_check(product_output, gate_ctx)
        tos_details: dict[str, Any] = dict(tos_result.details)

        # ToS blocks RAW delivery from restricted/sensitive sources
        if not tos_result.passed:
            return tos_result

        # --- Step 2: RAW products without ToS concerns → skip format check -
        if product_type.upper() == "RAW":
            details: dict[str, Any] = {
                "skipped": True,
                "reason": "RAW product type — delivery gates skipped",
            }
            details.update(tos_details)
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details=details,
            )

        # --- Step 3: PROCESSED products → format integrity check ---------
        output_format = product_output.get("format", "").lower()
        body = product_output.get("body", "")

        if not body:
            details = {
                "action": self.action_on_failure,
                "format": output_format,
                "error": "Empty body — nothing to validate",
            }
            details.update(tos_details)
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                score=0.0,
                flagged=True,
                details=details,
            )

        # Dispatch to format-specific validator
        if output_format == "html":
            result = self._check_html(body)
        elif output_format == "json":
            result = self._check_json(body)
        elif output_format == "markdown":
            result = self._check_markdown_self_claim(body)
        elif output_format == "pdf":
            result = self._check_pdf(body)
        else:
            result = QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details={
                    "format": output_format,
                    "valid": True,
                    "note": f"Unknown format '{output_format}' — skipped",
                },
            )

        # Merge ToS compliance info into format result
        result.details.update(tos_details)
        return result

    def _check_markdown_self_claim(self, body: str) -> QualityResult:
        """Markdown has no parse step, so D2 checks self-consistency instead.

        Issue #445.  A rendered markdown product must not describe itself
        inaccurately.  Two checks, two severities:

        * A **self-count contradiction** — the product claims a number of
          key findings / sources / entries / slides that the same product does
          not render — is an unconditional hard ``block``, independent of the
          configured ``action_on_failure``.  Both sides of that comparison come
          from the rendered document, so it has no false-positive surface: a
          mismatch proves the stated count and the rendered count were computed
          from different sources, and a product that describes itself
          incorrectly must never be delivered.  Weakening this to ``fallback``
          would re-render the same contradiction as markdown and ship it.
        * A **narrative entity the body never states** is ``flag``-only, with
          the entity names carried in ``details`` so the escalation reaches
          ``DeliveryOutput.warnings`` and the packaged per-product
          ``01-QA-GATES/gate-report-*.json``.  Measured over the 222 real
          product files under ``outputs/`` this fires on ~27% of them, almost
          entirely on legitimate summary prose ("the Smoky Mountains",
          "Southeast Asia"), so it must not block delivery.

        Honours honest uncertainty: :mod:`autoinfo.grounding` exempts hedged
        sentences ("not disclosed in the available sources"), which is
        CORRECT behaviour (#179/#191).
        """
        contradictions = self_count_contradictions(body)
        orphans = self_claim_orphan_entities(body)
        if contradictions:
            return QualityResult(
                gate_name=self.gate_name,
                passed=False,
                score=0.0,
                flagged=True,
                details={
                    "action": "block",
                    "format": "markdown",
                    "valid": False,
                    "self_claim": "count_contradiction",
                    "self_claim_contradictions": contradictions,
                    "self_claim_orphan_entities": orphans,
                    "error": (f"product contradicts its own body: {contradictions[0]}"),
                },
            )
        if orphans:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                flagged=True,
                details={
                    "action": "flag",
                    "format": "markdown",
                    "valid": True,
                    "self_claim": "orphan_entity_escalation",
                    "self_claim_orphan_entities": orphans,
                    "note": (
                        "narrative names entities the body never states — "
                        "escalated for review, not blocked"
                    ),
                },
            )
        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=1.0,
            details={
                "format": "markdown",
                "valid": True,
                "note": "Markdown trivially valid; self-claim counts consistent",
            },
        )

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _check_html(self, body: str) -> QualityResult:
        """Validate *body* as HTML using tag-balance tracking."""
        parser = _HTMLValidator()
        parser.feed(body)
        parser.close()

        if not parser.is_valid():
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "format": "html",
                    "valid": False,
                    "errors": parser.errors,
                    "error": "; ".join(parser.errors),
                },
            )

        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=1.0,
            details={
                "format": "html",
                "valid": True,
            },
        )

    def _check_json(self, body: str) -> QualityResult:
        """Validate *body* as JSON."""
        try:
            json.loads(body)
        except json.JSONDecodeError as exc:
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "format": "json",
                    "valid": False,
                    "error": f"JSON parse error: {exc}",
                },
            )

        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=1.0,
            details={
                "format": "json",
                "valid": True,
            },
        )

    def _check_pdf(self, body: str) -> QualityResult:
        """Validate *body* as PDF using PyMuPDF (fitz).

        Opens the content stream with ``fitz.open(stream=..., filetype="pdf")``.
        On success, logs PDF metadata (page count, title, author).
        On failure (encrypted, corrupt, or unparseable), returns a descriptive
        error message.

        Parameters
        ----------
        body:
            The rendered PDF content as a string or bytes-like object.

        Returns
        -------
        QualityResult
            ``passed=True`` when the PDF is valid and parseable.
            ``passed=False`` with ``error`` details when validation fails.
        """
        try:
            import fitz  # noqa: PLC0415 — deferred import
        except ImportError:
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "format": "pdf",
                    "valid": False,
                    "error": "PyMuPDF (fitz) is not available",
                },
            )

        # Convert string body to bytes for fitz
        content = body.encode("utf-8", errors="replace") if isinstance(body, str) else body

        try:
            doc = fitz.open(stream=content, filetype="pdf")
        except fitz.EmptyFileError as exc:
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "format": "pdf",
                    "valid": False,
                    "error": f"PDF file is empty: {exc}",
                },
            )
        except fitz.FileDataError as exc:
            error_msg = str(exc).lower()
            if "password" in error_msg or "encrypt" in error_msg:
                label = "PDF is encrypted and requires a password"
            else:
                label = "PDF data is corrupt or not a valid PDF"
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "format": "pdf",
                    "valid": False,
                    "error": f"{label}: {exc}",
                },
            )
        except Exception as exc:
            return QualityResult(
                gate_name=self.gate_name,
                passed=self.action_on_failure != "block",
                score=0.0,
                flagged=True,
                details={
                    "action": self.action_on_failure,
                    "format": "pdf",
                    "valid": False,
                    "error": f"PDF validation error: {exc}",
                },
            )

        metadata = doc.metadata or {}
        page_count = doc.page_count
        title = metadata.get("title", "") or ""
        author = metadata.get("author", "") or ""
        doc.close()

        logger.info(
            "D2 PDF validation passed: pages=%d, title=%s, author=%s",
            page_count,
            title,
            author,
        )

        return QualityResult(
            gate_name=self.gate_name,
            passed=True,
            score=1.0,
            details={
                "format": "pdf",
                "valid": True,
                "page_count": page_count,
                "title": title,
                "author": author,
            },
        )


# ---------------------------------------------------------------------------
# D3 — Freshness
# ---------------------------------------------------------------------------


class D3Freshness:
    """Check that all cited items are within a configured recency window.

    Compares each entry's ``collected_at`` date (from the product output)
    against the current UTC time minus the configured recency window.

    Items outside the window are flagged.  Behaviour on failure is
    configurable via *action_on_failure*.

    This gate runs at **output time** for PROCESSED products only.
    It is **skipped** for RAW products.

    Parameters
    ----------
    action_on_failure:
        What to do when the check fails.  One of ``"block"``, ``"fallback"``,
        ``"flag"``.  Defaults to ``"flag"``.
    recency_window_days:
        Number of days defining the recency window.  Items older than
        this are considered stale.  Defaults to 30.
    """

    gate_type: Literal["delivery"] = "delivery"

    def __init__(
        self,
        action_on_failure: str = "flag",
        recency_window_days: int = 30,
    ) -> None:
        self.action_on_failure = action_on_failure
        self.recency_window_days = recency_window_days

    gate_name = "D3-Freshness"
    category = "delivery"

    def check(
        self,
        ctx: GateContext | dict[str, Any] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        """Check that every entry in the product is within the recency window.

        Accepts a :class:`GateContext` or the legacy
        ``check(product_output, context=None)`` form.
        """
        c = _coerce_gate_context(self.gate_name, ctx, args, kwargs)
        product_output = c.product_output or {}
        gate_ctx = c.context or {}
        product_type = product_output.get("product_type") or gate_ctx.get("product_type", "")

        # RAW products skip delivery-gate checks
        if product_type.upper() == "RAW":
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details={
                    "skipped": True,
                    "reason": "RAW product type — delivery gates skipped",
                },
            )

        window_days = gate_ctx.get(
            "recency_window_days",
            self.recency_window_days,
        )
        cutoff = datetime.now(timezone.utc) - timedelta(days=window_days)

        entries = product_output.get("entries", [])
        stale_entries: list[dict[str, Any]] = []

        for entry in entries:
            raw_date = entry.get("collected_at") or entry.get("date") or ""
            if not raw_date:
                continue  # No date — cannot check, skip

            try:
                if isinstance(raw_date, str):
                    # Handle ISO-format strings with/without timezone
                    if raw_date.endswith("Z"):
                        raw_date = raw_date[:-1] + "+00:00"
                    entry_date = datetime.fromisoformat(raw_date)
                elif isinstance(raw_date, datetime):
                    entry_date = raw_date
                else:
                    continue

                # Make naive datetimes UTC-aware for comparison
                if entry_date.tzinfo is None:
                    entry_date = entry_date.replace(tzinfo=timezone.utc)

                if entry_date < cutoff:
                    stale_entries.append(
                        {
                            "title": entry.get("title", "(untitled)"),
                            "collected_at": entry.get("collected_at", str(raw_date)),
                            "age_days": (datetime.now(timezone.utc) - entry_date).days,
                        }
                    )
            except (ValueError, TypeError):
                # Unparseable date — skip
                continue

        if not stale_entries:
            return QualityResult(
                gate_name=self.gate_name,
                passed=True,
                score=1.0,
                details={
                    "recency_window_days": window_days,
                    "cutoff": cutoff.isoformat(),
                    "stale_count": 0,
                    "total_entries": len(entries),
                },
            )

        passed = self.action_on_failure not in ("block",)
        return QualityResult(
            gate_name=self.gate_name,
            passed=passed,
            score=0.0,
            flagged=True,
            details={
                "action": self.action_on_failure,
                "recency_window_days": window_days,
                "cutoff": cutoff.isoformat(),
                "stale_count": len(stale_entries),
                "total_entries": len(entries),
                "stale_entries": stale_entries,
                "error": f"{len(stale_entries)} / {len(entries)} entries are stale",
            },
        )


# ---------------------------------------------------------------------------
# Delivery gate orchestrator
# ---------------------------------------------------------------------------


def run_delivery_gates(
    product_output: dict[str, Any],
    context: dict[str, Any] | None = None,
    delivery_gate_configs: dict[str, dict[str, Any]] | None = None,
) -> dict[str, QualityResult]:
    """Run all configured delivery gates (D1-D3) on *product_output*.

    Parameters
    ----------
    product_output:
        Rendered product output dict to check.
    context:
        Optional context dict.  May contain ``product_type`` (``"RAW"``
        or ``"PROCESSED"``) to control which gates are applied.
    delivery_gate_configs:
        Optional dict mapping gate name (``"D1"``, ``"D2"``, ``"D3"``)
        to config dicts.  Each config may contain:

        - ``enabled`` — if ``False``, the gate is skipped
        - ``action_on_failure`` — ``"block"``, ``"fallback"``, or ``"flag"``

        When ``None``, all three gates run with their default settings.

    Returns
    -------
    dict[str, QualityResult]
        Mapping of ``gate_name`` → :class:`QualityResult`.
    """
    ctx = context or {}
    configs = delivery_gate_configs or {}

    gates: list[tuple[str, Any]] = [
        (
            "D1-ProductCompleteness",
            D1ProductCompleteness(
                action_on_failure=_resolve_dg_action(configs.get("D1", {}), "block"),
            ),
        ),
        (
            "D2-FormatIntegrity",
            D2FormatIntegrity(
                action_on_failure=_resolve_dg_action(configs.get("D2", {}), "fallback"),
                # 默认 False（失败关闭）。要放行「受限/敏感来源 + PROCESSED」，
                # 必须在 D2 配置里显式写 allow_processed_from_restricted: true
                # —— 这是一次有记录的决策，不是默认放行。
                allow_processed_from_restricted=bool(
                    (configs.get("D2", {}) or {}).get("allow_processed_from_restricted", False)
                ),
            ),
        ),
        (
            "D3-Freshness",
            D3Freshness(
                action_on_failure=_resolve_dg_action(configs.get("D3", {}), "flag"),
            ),
        ),
    ]

    results: dict[str, QualityResult] = {}

    for gate_name, gate_instance in gates:
        dg_config = configs.get(gate_name.split("-")[0], {})
        enabled = dg_config.get("enabled", True) if dg_config else True

        if not enabled:
            results[gate_name] = QualityResult(
                gate_name=gate_name,
                passed=True,
                score=1.0,
                details={"skipped": True, "reason": "Gate disabled in config"},
            )
            continue

        results[gate_name] = gate_instance.check(product_output, ctx)

    return results


def _resolve_dg_action(
    config: dict[str, Any],
    default: str,
) -> str:
    """Extract *action_on_failure* from a delivery gate config dict."""
    return str(config.get("action_on_failure", default))


# ---------------------------------------------------------------------------
# Translation Quality Gate Functions (deterministic, no LLM)
# ---------------------------------------------------------------------------


def check_inline_tags(
    source: str,
    target: str,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Gate 1: Verify markdown inline elements preserved in translation."""
    import re

    patterns: dict[str, str] = {
        "code": r"`[^`]+`",
        "link": r"\[([^\]]+)\]\([^)]+\)",
        "image": r"!\[([^\]]*)\]\([^)]+\)",
    }
    if tags:
        patterns = {k: v for k, v in patterns.items() if k in tags}

    def _extract(text: str) -> set[tuple[str, str]]:
        result: set[tuple[str, str]] = set()
        for tag_name, pat in patterns.items():
            for m in re.finditer(pat, text):
                result.add((tag_name, m.group(0)))
        return result

    source_set = _extract(source)
    target_set = _extract(target)
    missing = sorted(source_set - target_set)
    extra = sorted(target_set - source_set)

    return {
        "passed": len(missing) == 0,
        "missing_tags": [f"{t}:{v}" for t, v in missing],
        "extra_tags": [f"{t}:{v}" for t, v in extra],
    }


def check_terminology(
    source: str,  # noqa: ARG001 — unused, kept for API symmetry
    target: str,
    terminology_dict: dict[str, Any],
) -> dict[str, Any]:
    """Gate 2: Check do_not_translate terms and preferred translations.

    Parameters
    ----------
    source:
        Original source text (unused, kept for API symmetry).
    target:
        Translated target text to inspect.
    terminology_dict:
        Mapping of ``term -> {type, preferred, ...}``.
        ``type="do_not_translate"`` — term must appear literally in target.
        ``type="preferred"`` — ``preferred`` value must appear in target.

    Returns
    -------
    dict
        ``passed`` — bool
        ``violations`` — list of ``{term, expected, actual}``
    """
    violations: list[dict[str, str]] = []
    for term, config in terminology_dict.items():
        term_type = config.get("type", "preferred")

        if term_type == "do_not_translate":
            if term.lower() not in target.lower():
                violations.append(
                    {
                        "term": term,
                        "expected": f"present as '{term}'",
                        "actual": "missing or translated",
                    }
                )

        elif term_type == "preferred":
            preferred = config.get("preferred", "")
            if preferred and preferred not in target:
                violations.append(
                    {
                        "term": term,
                        "expected": preferred,
                        "actual": "missing preferred translation",
                    }
                )

    return {"passed": len(violations) == 0, "violations": violations}


def check_length_ratio(
    source: str,
    target: str,
    min_ratio: float = 0.5,
    max_ratio: float = 2.0,
) -> dict[str, Any]:
    """Gate 3: Check target/source length ratio.

    Compute ``ratio = len(target) / max(len(source), 1)``.
    Passes when *ratio* falls within [*min_ratio*, *max_ratio*].

    Returns
    -------
    dict
        ``passed`` — bool
        ``ratio`` — float
    """
    if not source and not target:
        return {"passed": True, "ratio": 1.0}
    if not source:
        return {"passed": False, "ratio": float("inf")}

    ratio = len(target) / len(source)
    passed = min_ratio <= ratio <= max_ratio
    return {"passed": passed, "ratio": round(ratio, 4)}


def check_source_copy(source: str, target: str, threshold: float = 0.9) -> dict[str, Any]:
    """Gate 4: Detect near-identical copy (translation not actually applied).

    Uses character-level :class:`difflib.SequenceMatcher` similarity.
    Fails when similarity >= *threshold*.

    Returns
    -------
    dict
        ``passed`` — bool (``True`` when similarity is **below** threshold)
        ``similarity`` — float 0.0–1.0
    """
    from difflib import SequenceMatcher

    similarity = SequenceMatcher(None, source, target).ratio()
    passed = similarity < threshold
    return {"passed": passed, "similarity": round(similarity, 4)}


# ---------------------------------------------------------------------------
# Gate 5 — LLM-based translation evaluation
# ---------------------------------------------------------------------------


def llm_judge(
    source: str,
    target: str,
    source_lang: str,
    target_lang: str,
    model: str | None = None,
    json_mode: bool = False,
    timeout: float | None = None,
) -> dict[str, Any]:
    """Gate 5: LLM-based quality eval (faithfulness, terminology, style, readability 0-100)."""
    if model is None:
        # Issue #195: resolve the deployment judgment model (never a code
        # constant).  Raises JudgmentModelNotConfiguredError when unconfigured.
        model = _resolve_deployment_judgment_model("llm_judge")
    if timeout is None:
        timeout = _resolve_llm_timeout()

    prompt = (
        f"Evaluate translation {source_lang}->{target_lang}.\n"
        f"Source: {source[:3000]}\nTarget: {target[:3000]}\n"
        "Score 0-100: faithfulness(meaning), terminology(domain terms), "
        "style(tone), readability(fluency). List issues.\n"
        'Return JSON: {"faithfulness":int,"terminology":int,"style":int,'
        '"readability":int,"issues":[str]}'
    )

    llm_api_key, llm_base_url = _llm_credentials()

    try:
        resp = call_with_fallback(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            json_mode=json_mode,
            max_tokens=2000,
            temperature=0.0,
            timeout=timeout,
            api_key=llm_api_key,
            base_url=llm_base_url,
            disable_thinking=False,
        )
        parsed = parse_json_response(resp.choices[0].message.content)
    except Exception as e:
        logger.warning("llm_judge failed: %s", e)
        # Issue #195: an LLM failure is NOT a genuine all-zero verdict — it
        # could not judge.  judged=False lets consumers distinguish
        # NOT_JUDGED from a real score of 0 (never silent PASS).
        return {
            "faithfulness": 0,
            "terminology": 0,
            "style": 0,
            "readability": 0,
            "issues": [f"LLM eval failed: {e}"],
            "judged": False,
            "error": str(e),
        }

    return {
        "faithfulness": max(0, min(100, int(parsed.get("faithfulness", 0)))),
        "terminology": max(0, min(100, int(parsed.get("terminology", 0)))),
        "style": max(0, min(100, int(parsed.get("style", 0)))),
        "readability": max(0, min(100, int(parsed.get("readability", 0)))),
        "issues": list(parsed.get("issues", [])),
        # Issue #195: success path is explicitly judged (consumers can rely
        # on the key being present on BOTH success and failure).
        "judged": True,
    }


def _resolve_llm_model() -> str:
    """Resolve the fully-qualified LLM model from config, or raise if unset.

    Issue #195: the historical ``resolve_model() or
    \"openrouter/deepseek/deepseek-chat\"`` fallback silently called an
    unsupported model on an unconfigured deployment.  Now an unconfigured
    deployment raises a loud JudgmentModelNotConfiguredError instead.
    """
    from autoinfo.config import (  # noqa: PLC0415
        Config,
        JudgmentModelNotConfiguredError,
        get_config_path,
        load_config,
        resolve_llm_model,
    )

    try:
        config_path = get_config_path()
        if config_path:
            config = load_config(config_path)
        else:
            config = Config()
    except Exception:
        config = Config()

    try:
        return resolve_llm_model(config.llm)
    except JudgmentModelNotConfiguredError:
        raise
    except Exception as exc:
        raise JudgmentModelNotConfiguredError(
            f"No LLM model configured: set llm.model in .autoinfo/config.yaml ({exc})"
        ) from exc


def _resolve_llm_timeout() -> float | None:
    """Resolve the per-call LLM timeout from config (``llm.timeout``).

    Returns ``None`` when no config can be loaded — the caller then omits
    the ``timeout`` kwarg and litellm's default (600s) applies.
    """
    from autoinfo.config import Config, get_config_path, load_config  # noqa: PLC0415

    try:
        config_path = get_config_path()
        if config_path:
            config = load_config(config_path)
        else:
            config = Config()
        return float(config.llm.timeout)
    except Exception:
        return None


def _run_translation_gates(
    source: str,
    target: str,
    source_lang: str,
    target_lang: str,
    terminology_dict: dict[str, Any] | None = None,
    model: str | None = None,
    json_mode: bool = False,
    timeout: float | None = None,
    judge: Callable[..., dict[str, Any]] | None = None,
    *,
    short_circuit_on_precheck: bool = False,
) -> tuple[dict[str, dict[str, Any]], dict[str, Any] | None]:
    """Run the five translation gates — the single translation-QA path.

    Gates 1-4 are deterministic; gate 5 is the LLM judge.  Returns the gate
    outcome dict and the composite score, or ``(gates, None)`` when
    *short_circuit_on_precheck* is set and a deterministic gate failed (the
    LLM judge is not paid for in that case).
    """
    from autoinfo.translation_qa import calculate_quality_score  # noqa: PLC0415

    gates: dict[str, dict[str, Any]] = {
        "inline_tags": check_inline_tags(source, target),
        "terminology": check_terminology(source, target, terminology_dict or {}),
        "length_ratio": check_length_ratio(source, target),
        "source_copy": check_source_copy(source, target),
    }
    if short_circuit_on_precheck and any(not g["passed"] for g in gates.values()):
        return gates, None

    gates["llm_judge"] = (judge or llm_judge)(
        source,
        target,
        source_lang,
        target_lang,
        model,
        json_mode=json_mode,
        timeout=timeout,
    )
    scores = gates["llm_judge"]
    composite = calculate_quality_score(
        faithfulness=float(scores["faithfulness"]),
        terminology=float(scores["terminology"]),
        style=float(scores["style"]),
        readability=float(scores["readability"]),
    )
    return gates, composite


def check_translation_accuracy(
    item: Item,
    extraction: ExtractionResult,
    *,
    terminology_dict: dict[str, Any] | None = None,
    json_mode: bool = False,
    timeout: float | None = None,
    judge: Callable[..., dict[str, Any]] | None = None,
) -> QualityResult:
    """Canonical G5 check: deterministic pre-checks then the LLM judge.

    This is the single implementation used by the processing pipeline; it
    returns a :class:`QualityResult` with the same details keys the pipeline
    has always persisted (``gates``, ``composite_score``, ``faithful``).
    """
    translation = (extraction.custom_fields or {}).get("translation", "")
    if not translation:
        return QualityResult(
            gate_name="G5-TranslationAccuracy",
            passed=True,
            flagged=False,
            details={
                "faithful": True,
                "explanation": "No translation to check",
                "issues": [],
            },
        )

    source_text = item.content or ""
    source_lang = item.language or "en"
    target_lang = (extraction.custom_fields or {}).get("target_language", "zh")
    gates, composite = _run_translation_gates(
        source_text,
        translation,
        source_lang,
        target_lang,
        terminology_dict,
        model=None,
        json_mode=json_mode,
        timeout=timeout,
        judge=judge,
        short_circuit_on_precheck=True,
    )

    if composite is None:
        failed_gates = [name for name, result in gates.items() if not result["passed"]]
        return QualityResult(
            gate_name="G5-TranslationAccuracy",
            passed=False,
            flagged=True,
            score=0.0,
            details={
                "faithful": False,
                "explanation": (
                    "Deterministic pre-checks failed: "
                    + ", ".join(failed_gates)
                    + " — LLM judge skipped"
                ),
                "issues": [],
                "gates": gates,
                "composite_score": 0.0,
            },
        )

    judge_gate = gates["llm_judge"]
    if judge_gate.get("judged", True) is False:
        return QualityResult(
            gate_name="G5-TranslationAccuracy",
            passed=False,
            flagged=True,
            score=0.0,
            judged=False,
            details={
                "faithful": None,
                "explanation": (
                    "LLM judge unavailable — G5 not judged: " + str(judge_gate.get("error", ""))
                ),
                "issues": judge_gate.get("issues", []),
                "gates": gates,
                "composite_score": 0.0,
            },
        )

    composite_score = float(composite.get("composite", 0.0))
    faithful = composite_score >= 50.0
    return QualityResult(
        gate_name="G5-TranslationAccuracy",
        passed=faithful,
        flagged=not faithful,
        score=composite_score / 100.0,
        details={
            "faithful": faithful,
            "explanation": "5-gate pipeline evaluation",
            "issues": judge_gate.get("issues", []),
            "gates": gates,
            "composite_score": composite_score,
        },
    )


def run_translation_quality_gates(
    source: str,
    target: str,
    source_lang: str,
    target_lang: str,
    terminology_dict: dict[str, Any] | None = None,
    model: str | None = None,
    timeout: float | None = None,
) -> dict[str, Any]:
    """Run all 5 translation quality gates and compute the composite score.

    Thin wrapper over :func:`_run_translation_gates` (the single
    translation-QA implementation).  Gates 1-4 are deterministic; gate 5 is
    the LLM judge.
    """
    gates, composite = _run_translation_gates(
        source,
        target,
        source_lang,
        target_lang,
        terminology_dict,
        model=model,
        timeout=timeout,
    )
    return {"gates": gates, "composite_score": composite}


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------


#: Canonical execution/report order of the collection-time quality gates.
#: Mirrors the gate catalog order in ``docs/dev/specs/quality-gates.md`` §3
#: (G0 → G1 → G1-ToS → G2 → G3); ``tests/quality/test_gate_registry.py``
#: asserts the two stay in sync.
QUALITY_GATE_ORDER: tuple[str, ...] = (
    "G0-SchemaIntegrity",
    "G1-SourceAuthority",
    "G1-TosCompliance",
    "G2-Dedup",
    "G3-RelevanceScoring",
)


def _build_gate_registry(
    llm_model: str | None,
    llm_timeout: float | None,
) -> dict[str, Gate]:
    """Instantiate the collection-time gates keyed by canonical name."""
    registry: dict[str, Gate] = {
        "G0-SchemaIntegrity": G0SchemaIntegrity(),
        "G1-SourceAuthority": G1SourceAuthority(),
        "G1-TosCompliance": G1TosCompliance(),
        "G2-Dedup": G2Dedup(),
        "G3-RelevanceScoring": G3RelevanceScoring(model=llm_model, timeout=llm_timeout),
    }
    return {name: registry[name] for name in QUALITY_GATE_ORDER}


def run_quality_gates(
    item: Item,
    context: dict[str, Any] | None = None,
    gate_config: dict[str, QualityGateConfig] | None = None,
    llm_timeout: float | None = None,
    llm_model: str | None = None,
    precomputed: dict[str, QualityResult] | None = None,
    skip_gates: set[str] | None = None,
) -> dict[str, QualityResult]:
    """Run the collection-time quality gates on *item*, in canonical order.

    Execution is registry-driven via :data:`QUALITY_GATE_ORDER`
    (G0 → G1 → G1-ToS → G2 → G3).  G4, G5 and G7 run later in the
    processing pipeline.

    Parameters
    ----------
    item:
        The collected item to check.
    context:
        Optional dictionary that may contain ``source_config``,
        ``existing_entries``, ``topic_keywords`` and ``threshold``.
    gate_config:
        Optional mapping of gate name → :class:`QualityGateConfig`.
    llm_timeout / llm_model:
        Per-call timeout and production model forwarded to G3.
    precomputed:
        Optional gate-name → :class:`QualityResult` map of results already
        produced by the caller.  Those gates are NOT re-run (issue #583:
        the pipeline's pre-extraction G0 decision is reused here).
    skip_gates:
        Optional set of gate names to skip entirely — they are neither run
        nor reported (issue #1019: the pipeline's concurrent G3 owns the
        gate, so the serial pass must not compute a throwaway lexical score).

    Returns
    -------
    dict[str, QualityResult]
        Mapping of ``gate_name`` → :class:`QualityResult`.
    """
    ctx = context or {}

    if gate_config is not None and not isinstance(gate_config, dict):
        logger.warning("Invalid gate_config type '%s', ignoring", type(gate_config).__name__)
        gate_config = None

    source_config: dict[str, Any] | None = ctx.get("source_config")
    existing_entries: list[KBEntry] = ctx.get("existing_entries", [])
    topic_keywords: list[str] = ctx.get("topic_keywords", [])
    threshold: int = ctx.get("threshold", 30)

    g3_config = gate_config.get("G3-RelevanceScoring") if gate_config else None
    if g3_config is not None and g3_config.threshold is not None:
        threshold = int(g3_config.threshold)

    gate_arguments: dict[str, dict[str, Any]] = {
        "G0-SchemaIntegrity": {"raw_item": item.to_dict()},
        "G1-SourceAuthority": {"source_config": source_config},
        "G1-TosCompliance": {"source_config": source_config},
        "G2-Dedup": {"existing_entries": existing_entries},
        "G3-RelevanceScoring": {"topic_keywords": topic_keywords, "threshold": threshold},
    }

    registry = _build_gate_registry(llm_model, llm_timeout)
    results: dict[str, QualityResult] = {}
    for name in QUALITY_GATE_ORDER:
        if skip_gates and name in skip_gates:
            continue
        if precomputed and name in precomputed:
            results[name] = precomputed[name]
            continue
        gate = registry[name]
        gate_cfg = gate_config.get(name) if gate_config else None
        results[name] = gate.check(
            GateContext(item=item, gate_config=gate_cfg, context=ctx, **gate_arguments[name])
        )
    return results


# ---------------------------------------------------------------------------
# Cross-collection dedup & merge (F53)
# ---------------------------------------------------------------------------


def find_similar_items(query: str, threshold: float = 0.8) -> list[dict[str, Any]]:
    """Find items similar to *query* using SequenceMatcher from difflib.

    Searches all KB entries (up to 1000) and returns those whose
    title+content similarity ratio meets or exceeds *threshold*.

    Parameters
    ----------
    query:
        Text to match against KB entries (title + content combined).
    threshold:
        Minimum SequenceMatcher ratio (0.0–1.0) to consider similar.
        Default 0.8.

    Returns
    -------
    list[dict]
        Up to 20 results, sorted by similarity descending. Each entry:
        ``{"entry_id": str, "similarity": float, "title": str}``.
    """
    from difflib import SequenceMatcher

    from autoinfo.kb import KBStore

    store = KBStore()
    all_entries_result = store.search_knowledge_base(query="", limit=1000)
    entries: list[dict[str, Any]] = (
        all_entries_result.get("entries", [])
        if isinstance(all_entries_result, dict)
        else all_entries_result
    )

    similar: list[dict[str, Any]] = []
    query_lower = query.lower()

    for entry in entries:
        title = str(entry.get("title", ""))
        content = str(entry.get("content", ""))
        text = (content + " " + title).lower()
        similarity = SequenceMatcher(None, query_lower, text).ratio()

        if similarity >= threshold:
            similar.append(
                {
                    "entry_id": str(entry.get("entry_id", "")),
                    "similarity": float(similarity),
                    "title": title,
                }
            )

    return sorted(similar, key=lambda x: x["similarity"], reverse=True)[:20]


def merge_items(item_ids: list[str], strategy: str = "simple") -> dict[str, Any]:
    """Merge multiple KB entries into one.

    Retrieves each entry by ID and combines their content according
    to *strategy*.  The merged result is returned as a dict for review —
    it is **not** automatically saved to the KB.

    Parameters
    ----------
    item_ids:
        List of KB entry IDs to merge.
    strategy:
        Merge strategy:

        - ``"simple"`` — concatenate content blocks with ``---`` separators
        - ``"title_first"`` — use first item's title as heading, then render
          each item as a subsection.

        Default ``"simple"``.

    Returns
    -------
    dict
        ``{status, entry, original_items, strategy_used}`` on success,
        or ``{error}`` when fewer than 2 items are found.
    """
    from datetime import datetime, timezone

    from autoinfo.kb import KBStore

    store = KBStore()

    items: list[dict[str, Any]] = []
    for eid in item_ids:
        entry = store.get_entry(eid)
        if entry:
            items.append(entry)

    if len(items) < 2:
        return {"error": "Need at least 2 items to merge"}

    if strategy == "simple":
        merged_content = "\n\n---\n\n".join(str(i.get("content", "")) for i in items)
    elif strategy == "title_first":
        merged_content = "# " + str(items[0].get("title", "")) + "\n\n"
        for idx, item in enumerate(items):
            title = str(item.get("title", f"Part {idx + 1}"))
            merged_content += f"## {title}\n\n"
            merged_content += str(item.get("content", "")) + "\n\n"
    else:
        merged_content = "\n\n---\n\n".join(str(i.get("content", "")) for i in items)

    merged_entry: dict[str, Any] = {
        "title": f"Merge of {len(items)} items",
        "content": merged_content,
        "merged_from": item_ids,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return {
        "status": "merged",
        "entry": merged_entry,
        "original_items": len(item_ids),
        "strategy_used": strategy,
    }
