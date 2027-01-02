"""LLM extraction pipeline — structured information extraction from collected items.

Uses LiteLLM to call configured models (default: deepseek/deepseek-chat via OpenRouter)
and extract structured fields (TL;DR, key points, entities, relevance score) from
raw article content. All LLM calls go through :func:`litellm.completion`.

Typical usage::

    from autoinfo.llm import LLMExtractor
    from autoinfo.models import Item

    extractor = LLMExtractor()
    item = Item(id="1", source_name="pubmed", title="...", content="...", collected_at="...")
    result = extractor.extract(item)
    print(result.tl_dr)
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import random
import re
import sys
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Optional

from autoinfo.config import (
    JUDGMENT_TASKS,
    Config,
    _resolve_task_llm_config,
    get_config_path,
    load_config,
    resolve_fallback_api_key,
    resolve_primary_api_key,
)
from autoinfo.defaults import DEFAULT_LLM_TIMEOUT as DEFAULT_LLM_TIMEOUT
from autoinfo.defaults import DEFAULT_MODEL as DEFAULT_MODEL
from autoinfo.defaults import DEFAULT_PROVIDER as DEFAULT_PROVIDER
from autoinfo.models import ExtractionResult, Item
from autoinfo.prompts import get_prompt

logger = logging.getLogger(__name__)

# Issue #426: the prompt text lives in data/prompts/extraction_system.md.
SYSTEM_PROMPT = get_prompt("extraction_system")

FIELD_DESCRIPTIONS: dict[str, str] = {
    "tl_dr": '"tl_dr": "2-3 sentence summary of the article"',
    "key_points": '"key_points": ["3-5 most important findings or takeaways"]',
    "entities": (
        '"entities": [{"name": "Entity name", '
        '"type": "concept|person|org|drug|technology|procedure"}]'
    ),
    # Issue #1224: this description used to read "indicating relevance to
    # medical research" — a hard-coded demo-domain phrase that leaked into every
    # non-medical extraction prompt and made the model echo cross-domain
    # boilerplate into summaries ("It contains no medical or health-related
    # information." in a Portuguese politics digest).  The description must be
    # domain-agnostic; the domain lives in the collector config, not here.
    "relevance_score": (
        '"relevance_score": integer 0-100 indicating the article\'s relevance '
        "to the configured domain and topic"
    ),
}

# Issue #1223: the extraction prompt carried no entity-fidelity rule, so the
# model invented a name/title absent from the source (observed: a Portuguese
# digest summary attributed a statement to "Portuguese Prime Minister Passos
# Coelho" when the article named only "Seguro").  Issue #1224: the same prompt
# let the model describe the article's domain instead of its content.  This
# constraint is appended to the extraction system prompt so every domain gets
# the same discipline (the deterministic backstop is G7's prose-entity check).
EXTRACTION_ENTITY_FIDELITY_CONSTRAINT: str = (
    "Write the summary and key points ONLY from the article's own text. Every "
    "person, organisation, place, date and number you name must already appear "
    "in the article; never add, substitute, or upgrade a name, title, or place "
    "the article does not state (do not attach a famous surname or an office "
    "to a person the article names only by surname, and do not place an event "
    "in a country the article does not name). Keep each entity attached to the "
    "role and organisation the article states: never merge two entities into "
    "one, never write 'Name A (Name B)' for a single entity, and never attach "
    "an event to an organisation of a different type (a bank is not a hospital). "
    "Keep the source's exact wording and grammatical form for every name and "
    "quantity: never change the article, gender, number or preposition the "
    "source attaches to a name, and never state a different number or count "
    "from the one the source's title or text states. "
    "Do not describe the article's "
    "topic domain, and never add boilerplate about what the article does or "
    "does not cover \u2014 summarise what it says, not the prompt."
)

# Supported entity types for knowledge graph extraction.
ENTITY_TYPES: list[str] = [
    "concept",
    "person",
    "org",
    "drug",
    "technology",
    "procedure",
]

# Fields always included when no custom schema is provided.
DEFAULT_SCHEMA: list[str] = ["tl_dr", "key_points", "entities", "relevance_score"]

# Default fields that are ALWAYS included in extraction prompts, even when
# custom schema fields are specified.
DEFAULT_FIELDS: list[str] = ["tl_dr", "key_points", "entities", "relevance_score"]

# ---------------------------------------------------------------------------
# Per-provider shared rate limiting + 429/5xx jittered backoff
# ---------------------------------------------------------------------------

# Default concurrency per (provider, base_url); override via the
# AUTOINFO_LLM_MAX_CONCURRENCY environment variable (read once at
# semaphore creation).
DEFAULT_MAX_CONCURRENCY = 4

# Bounded retry loop: at most 3 total attempts (2 retries) per chain entry.
MAX_LLM_ATTEMPTS = 3

# Hard wall-clock budget for retries across the whole chain.  Backoff sleeps
# (plus any time already spent in failed requests) may never extend past this
# deadline; once it is exhausted the last error surfaces instead of retrying.
# Override with AUTOINFO_LLM_RETRY_BUDGET (seconds) for tests / tight jobs.
MAX_LLM_RETRY_BUDGET_SECONDS = 90.0
LLM_RETRY_BUDGET_ENV = "AUTOINFO_LLM_RETRY_BUDGET"

# Offline fake LLM (#1008): AUTOINFO_FAKE_LLM=1 short-circuits every LLM call
# at call_with_fallback, before litellm is imported or any request is built.
FAKE_LLM_ENV = "AUTOINFO_FAKE_LLM"
_FAKE_LLM_TRUTHY = frozenset({"1", "true", "yes", "on"})

# BYOM (#1310/#1325): ``engine=agent`` (default, external harness answers
# via plan.jsonl / answers.jsonl, no network) vs ``engine=llm`` (live provider,
# requires the optional ``[llm]`` extra).
LLM_ENGINE_ENV = "AUTOINFO_LLM_ENGINE"
BYOM_PLAN_ENV = "AUTOINFO_BYOM_PLAN"
BYOM_ANSWERS_ENV = "AUTOINFO_BYOM_ANSWERS"
AGENT_ENGINE = "agent"
LLM_ENGINE = "llm"

LLM_EXTRA_MISSING_MESSAGE = (
    "LLM engine requires the optional extra: pip install autoinfo[llm]"
)
_AGENT_PLAN_LOCK = threading.Lock()
_agent_stage: ContextVar[str] = ContextVar("autoinfo_agent_stage", default=LLM_ENGINE)


class AgentAnswerPending(BaseException):
    """Signal that an ``engine=agent`` request has no answer yet (#1310).

    Derives from :class:`BaseException` on purpose: it is a control-flow
    signal that must unwind past broad ``except Exception`` handlers in the
    extraction / quality gates (which would otherwise swallow it as a failed
    LLM call and store a placeholder).  The pipeline catches it explicitly,
    marks the item pending, writes nothing and counts no failure.
    """

    def __init__(self, req_id: str, stage: str = LLM_ENGINE) -> None:
        self.req_id = req_id
        self.stage = stage
        super().__init__(f"agent answer pending: {req_id} (stage={stage})")


@contextmanager
def agent_stage(stage: str) -> Iterator[None]:
    """Tag the ``stage`` recorded in ``plan.jsonl`` for calls inside the block."""
    token = _agent_stage.set(stage or LLM_ENGINE)
    try:
        yield
    finally:
        _agent_stage.reset(token)


class MissingLLMExtraError(RuntimeError):
    """Raised when ``engine=llm`` is selected without the optional ``[llm]`` extra."""


def litellm_available() -> bool:
    """Return ``True`` when the optional ``litellm`` package can be imported."""
    if "litellm" in sys.modules:
        return sys.modules["litellm"] is not None
    import importlib.util  # noqa: PLC0415 — deferred import

    return importlib.util.find_spec("litellm") is not None


def resolve_llm_engine(config: Any = None, engine: str | None = None) -> str:
    """Resolve the LLM engine: explicit arg -> env -> config.llm.engine -> ``agent``."""
    raw = (engine or "").strip().lower()
    if not raw:
        raw = os.environ.get(LLM_ENGINE_ENV, "").strip().lower()
    if not raw and config is not None:
        raw = str(getattr(getattr(config, "llm", None), "engine", "") or "").strip().lower()
    return raw or AGENT_ENGINE


def agent_engine_enabled(config: Any = None) -> bool:
    """Return ``True`` only when the agent answer source is explicitly selected."""
    return resolve_llm_engine(config) == AGENT_ENGINE


def _agent_plan_path() -> Path:
    raw = os.environ.get(BYOM_PLAN_ENV, "").strip()
    if raw:
        return Path(raw)
    return Path.cwd() / ".autoinfo" / "byom" / "plan.jsonl"


def _agent_answers_path() -> Path:
    raw = os.environ.get(BYOM_ANSWERS_ENV, "").strip()
    if raw:
        return Path(raw)
    return Path.cwd() / ".autoinfo" / "byom" / "answers.jsonl"


def agent_provenance() -> dict[str, Any]:
    """Describe who produced agent-engine answers (E2 criterion, #1310)."""
    answers = _agent_answers_path()
    digest = ""
    try:
        if answers.is_file():
            digest = hashlib.sha256(answers.read_bytes()).hexdigest()
    except OSError:
        digest = ""
    return {
        "engine": AGENT_ENGINE,
        "agent": os.environ.get("AUTOINFO_BYOM_AGENT", "") or "harness",
        "answers_sha256": digest,
        "answers_path": str(answers),
        "at": datetime.now(timezone.utc).isoformat(),
    }


def agent_req_id(
    messages: list[dict[str, str]],
    *,
    max_tokens: int,
    temperature: float,
    json_mode: bool,
) -> str:
    """Stable request id: sha256 of canonical JSON of the deterministic params."""
    payload = {
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "json_mode": json_mode,
    }
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _load_agent_answers(path: Path) -> dict[str, str]:
    """Read ``answers.jsonl`` (``{"req_id","text"}`` lines); malformed lines are skipped."""
    answers: dict[str, str] = {}
    try:
        if not path.is_file():
            return answers
        text = path.read_text(encoding="utf-8")
    except OSError:
        return answers
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        try:
            row = json.loads(stripped)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(row, dict):
            continue
        req_id = row.get("req_id")
        answer_text = row.get("text")
        if isinstance(req_id, str) and req_id and isinstance(answer_text, str):
            answers[req_id] = answer_text
    return answers


def _append_agent_plan(
    path: Path,
    *,
    req_id: str,
    stage: str,
    messages: list[dict[str, str]],
    max_tokens: int,
    temperature: float,
    json_mode: bool,
) -> None:
    """Append one plan entry unless *req_id* is already present (idempotent)."""
    entry = {
        "req_id": req_id,
        "stage": stage,
        "messages": messages,
        "params": {
            "max_tokens": max_tokens,
            "temperature": temperature,
            "json_mode": json_mode,
        },
    }
    with _AGENT_PLAN_LOCK:
        existing: set[str] = set()
        try:
            if path.is_file():
                for line in path.read_text(encoding="utf-8").splitlines():
                    stripped = line.strip()
                    if not stripped:
                        continue
                    try:
                        row = json.loads(stripped)
                    except (json.JSONDecodeError, ValueError):
                        continue
                    if isinstance(row, dict) and isinstance(row.get("req_id"), str):
                        existing.add(str(row["req_id"]))
        except OSError:
            existing = set()
        if req_id in existing:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _agent_response(req_id: str, text: str) -> Any:
    """LiteLLM-shaped response carrying only the fields callers read."""
    return SimpleNamespace(
        id=f"agent-{req_id[:12]}",
        model="agent/byom",
        choices=[
            SimpleNamespace(
                index=0,
                finish_reason="stop",
                message=SimpleNamespace(
                    role="assistant",
                    content=text,
                    tool_calls=None,
                ),
            )
        ],
        usage=SimpleNamespace(prompt_tokens=0, completion_tokens=0, total_tokens=0),
    )


def _agent_answer(
    messages: list[dict[str, str]],
    *,
    max_tokens: int,
    temperature: float,
    json_mode: bool,
    stage: str,
) -> Any:
    req_id = agent_req_id(
        messages,
        max_tokens=max_tokens,
        temperature=temperature,
        json_mode=json_mode,
    )
    answers = _load_agent_answers(_agent_answers_path())
    if req_id in answers:
        return _agent_response(req_id, answers[req_id])
    _append_agent_plan(
        _agent_plan_path(),
        req_id=req_id,
        stage=stage,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
        json_mode=json_mode,
    )
    raise AgentAnswerPending(req_id, stage)

# Deterministic, non-empty JSON for every consumer that parses a response
# (extractor, G4/G5 judges, synthesis).  Fake mode exercises the lifecycle
# offline; it is never a quality judgment.
_FAKE_LLM_CONTENT = json.dumps(
    {
        "tl_dr": "FAKE_LLM: deterministic placeholder summary (no model was called).",
        "key_points": ["FAKE_LLM placeholder key point."],
        "entities": [{"name": "FAKE_LLM", "type": "concept"}],
        "relevance_score": 100,
        "contradiction": False,
        "explanation": "FAKE_LLM: deterministic placeholder verdict.",
        "faithfulness": 100,
        "terminology": 100,
        "style": 100,
        "readability": 100,
        "faithfulness_score": 100,
        "composite_score": 100,
        "issues": [],
        "verdict": "pass",
        "title": "FAKE_LLM placeholder title",
        "summary": "FAKE_LLM: deterministic placeholder summary.",
        "executive_summary": "FAKE_LLM: deterministic placeholder executive summary.",
        "sections": [{"title": "FAKE_LLM", "content": "Deterministic placeholder section."}],
        "key_findings": ["FAKE_LLM placeholder finding."],
        "recommendations": [],
        "implications": [],
        "action_required": [],
        "risks": [],
        "key_metrics": [],
        "translation": "FAKE_LLM: deterministic placeholder translation.",
    },
    ensure_ascii=False,
    sort_keys=True,
)


def fake_llm_enabled() -> bool:
    """Whether ``AUTOINFO_FAKE_LLM`` requests the offline deterministic stub.

    Public so callers that gate on a usable LLM credential (e.g. the process
    pre-flight) can honor fake mode without duplicating the truthiness rules.
    """
    return os.environ.get(FAKE_LLM_ENV, "").strip().lower() in _FAKE_LLM_TRUTHY


def _fake_llm_response() -> Any:
    """Build a LiteLLM-shaped response without touching the network."""
    return SimpleNamespace(
        id="fake-llm",
        model="fake/deterministic",
        choices=[
            SimpleNamespace(
                index=0,
                finish_reason="stop",
                message=SimpleNamespace(
                    role="assistant",
                    content=_FAKE_LLM_CONTENT,
                    tool_calls=None,
                ),
            )
        ],
        usage=SimpleNamespace(prompt_tokens=0, completion_tokens=0, total_tokens=0),
    )


def _retry_budget_seconds() -> float:
    """Resolve the retry budget (env override, default 90s)."""
    raw = os.environ.get(LLM_RETRY_BUDGET_ENV, "")
    if raw:
        try:
            return max(0.0, float(raw))
        except ValueError:
            pass
    return MAX_LLM_RETRY_BUDGET_SECONDS


# Exponential backoff: base 1.0s, factor 2, cap 8s, jitter +/-25%.
BACKOFF_BASE_SECONDS = 1.0
BACKOFF_FACTOR = 2.0
BACKOFF_CAP_SECONDS = 8.0
BACKOFF_JITTER = 0.25

# Provider-specified waits (Retry-After header / "retry in N seconds") are
# honored, but never beyond this cap: a bogus huge hint must not stall a run.
RETRY_AFTER_MAX_SECONDS = 60.0

# Registry of shared semaphores keyed by (provider, base_url).  Get-or-create
# is guarded by a module-level lock so concurrent first-time callers never
# create duplicate semaphores for the same provider endpoint.
_PROVIDER_SEMAPHORES: dict[tuple[str, str], threading.Semaphore] = {}
_PROVIDER_SEMAPHORES_LOCK = threading.Lock()


def _max_concurrency() -> int:
    """Resolve the per-provider concurrency (env override, default 4).

    ``AUTOINFO_LLM_MAX_CONCURRENCY`` is read at registry creation time;
    values below 1 clamp to 1, unparsable values fall back to the default.
    """
    raw = os.environ.get("AUTOINFO_LLM_MAX_CONCURRENCY", "")
    if raw.isdigit():
        return max(1, int(raw))
    return DEFAULT_MAX_CONCURRENCY


def get_provider_semaphore(provider: str, base_url: str) -> threading.Semaphore:
    """Get-or-create the shared semaphore for a ``(provider, base_url)`` pair.

    All concurrent LLM callers of the same provider endpoint share this
    semaphore, bounding in-flight requests per provider — there is no single
    global process-wide lock.
    """
    key = (provider, base_url)
    with _PROVIDER_SEMAPHORES_LOCK:
        semaphore = _PROVIDER_SEMAPHORES.get(key)
        if semaphore is None:
            semaphore = threading.Semaphore(_max_concurrency())
            _PROVIDER_SEMAPHORES[key] = semaphore
        return semaphore


def _error_status(exc: Exception) -> int | None:
    """Extract an HTTP status from a provider error, when one is present.

    Handles LiteLLM ``HTTPException`` subclasses (``status_code``), stubs and
    providers exposing only ``status``, and ``httpx``-style errors carrying a
    ``response`` object with ``status_code``.
    """
    for attr in ("status_code", "status"):
        status = getattr(exc, attr, None)
        if isinstance(status, int):
            return status
        if isinstance(status, str) and status.isdigit():
            return int(status)
    response = getattr(exc, "response", None)
    if response is not None:
        status = getattr(response, "status_code", None)
        if isinstance(status, int):
            return status
    return None


def _is_connection_error(exc: Exception) -> bool:
    """Whether *exc* means the endpoint could not be reached at all.

    LiteLLM surfaces a dead endpoint as ``InternalServerError: Connection
    error`` (HTTP 500), which the status-only check would retry like a
    transient 5xx.  A connection failure is not transient within one call:
    retrying only burns the caller's time budget, so it must fail fast.
    """
    name = type(exc).__name__.lower()
    if "connectionerror" in name or "connecterror" in name:
        return True
    text = str(exc).lower()
    return any(
        token in text
        for token in (
            "connection error",
            "connection refused",
            "connection reset",
            "connection aborted",
            "connect error",
            "network error",
            "network is unreachable",
            "name or service not known",
            "failed to resolve",
            "nodename nor servname",
            "temporary failure in name resolution",
            "no route to host",
            "getaddrinfo",
            "max retries exceeded",
        )
    )


def _is_retryable_error(exc: Exception) -> bool:
    """Whether *exc* warrants a retry: HTTP 429 or any 5xx status.

    Any other status (including non-retryable 4xx like 400/403/404) or an
    error without an HTTP status surfaces immediately — no retry.

    Authentication/permission failures are never retried even when the
    provider SDK mislabels its client-side credential error as HTTP 500
    (LiteLLM's ``AuthenticationError`` reports ``status_code=500`` when the
    key is absent).  Retrying cannot supply a missing key; it only burns the
    caller's time budget.

    Connection failures (endpoint unreachable) are never retried either,
    even though LiteLLM reports them as HTTP 500 (#1008) — see
    :func:`_is_connection_error`.
    """
    name = type(exc).__name__.lower()
    if "authentication" in name or "permission" in name or "unauthorized" in name:
        return False
    if _is_connection_error(exc):
        return False
    status = _error_status(exc)
    if status is None:
        return False
    if status == 429:
        return True
    return 500 <= status <= 599


# Provider 429 messages often embed the suggested wait: "Please retry in 10
# seconds" (English) or "请 10 秒后重试" (Chinese).
_RETRY_AFTER_TEXT_PATTERNS = (
    re.compile(r"retry in (\d+(?:\.\d+)?) seconds?", re.IGNORECASE),
    re.compile(r"(\d+)\s*秒后重试"),
)


def _retry_after_seconds(exc: Exception) -> float | None:
    """Provider-suggested wait before retrying, when the error carries one.

    Prefers the ``Retry-After`` response header (case-insensitive key; only a
    plain numeric-seconds value is usable -- HTTP-date values yield ``None``),
    then falls back to the wait embedded in the error text.  Missing,
    unparsable or non-positive hints return ``None``.
    """
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None)
    if headers is not None:
        raw = None
        try:
            items = headers.items()
        except AttributeError:
            items = ()
        for key, value in items:
            if str(key).lower() == "retry-after":
                raw = value
                break
        if raw is not None:
            try:
                seconds = float(str(raw).strip())
            except ValueError:
                return None
            return seconds if seconds > 0 else None
    text = str(exc)
    for pattern in _RETRY_AFTER_TEXT_PATTERNS:
        match = pattern.search(text)
        if match:
            seconds = float(match.group(1))
            return seconds if seconds > 0 else None
    return None


def _backoff_delay(attempt: int) -> float:
    """Jittered exponential backoff delay for retry *attempt* (0-based).

    ``base 1.0s * factor 2**attempt``, capped at 8s, with +/-25% uniform
    jitter so concurrent retriers do not stampede in lockstep.
    """
    raw = min(BACKOFF_BASE_SECONDS * (BACKOFF_FACTOR**attempt), BACKOFF_CAP_SECONDS)
    jitter = raw * BACKOFF_JITTER
    return max(0.0, raw - jitter + random.uniform(0.0, 2.0 * jitter))


# ---------------------------------------------------------------------------
# Thinking-disable parameter shape (per gateway)
# ---------------------------------------------------------------------------
#
# "Disable thinking" is NOT a standardized OpenAI request parameter: every
# gateway spells it differently, and an unrecognized body parameter is either a
# hard 400 (``BadRequestError: "thinking" is not supported``) or a *silent
# no-op*.  Sending the wrong shape therefore either breaks every LLM call or
# quietly burns the shared ``max_tokens`` budget on hidden reasoning.
#
# Two conventions are in the wild:
#
#   ``anthropic``     ``{"thinking": {"type": "disabled"}}`` — DeepSeek R1/V4
#                     endpoints and most OpenAI-compatible relays.  This is
#                     the historical AutoInfo shape and stays the default.
#   ``chat_template`` ``{"chat_template_kwargs": {"enable_thinking": False}}``
#                     — vLLM / SGLang / AMD Radeon gateways.  These *accept*
#                     a bare ``{"enable_thinking": False}`` but IGNORE it;
#                     only the ``chat_template_kwargs`` wrapper takes effect.
#
# The shape is resolved in exactly ONE place (:func:`thinking_disable_body`),
# reached from :func:`_completion_request` — no call site writes the literal.
#
# Why the *gateway* is the discriminator rather than ``llm.provider``:
# ``provider: openai`` means "any OpenAI-compatible endpoint" and is used by
# BOTH conventions — e.g. ``https://opencode.ai/zen/go/v1`` serves DeepSeek and
# requires the ``anthropic`` shape, while the AMD Radeon host rejects it.
# Resolution is therefore base_url host → provider → documented default, and an
# unmapped gateway keeps today's byte-identical request so no existing
# deployment regresses.  A retry-based probe was considered and rejected: it
# would silently mask a real misconfiguration instead of failing loudly.

THINKING_SHAPE_ANTHROPIC = "anthropic"
THINKING_SHAPE_CHAT_TEMPLATE = "chat_template"

# The only place the disable parameter is spelled out, per shape id.
THINKING_DISABLE_BODIES: dict[str, dict[str, Any]] = {
    THINKING_SHAPE_ANTHROPIC: {"thinking": {"type": "disabled"}},
    THINKING_SHAPE_CHAT_TEMPLATE: {"chat_template_kwargs": {"enable_thinking": False}},
}

# Documented default: the pre-existing behavior every unmapped gateway keeps.
DEFAULT_THINKING_SHAPE = THINKING_SHAPE_ANTHROPIC

# Gateways that reject ``thinking`` outright, keyed by base_url host
# (lower-cased, scheme/credentials/port/path stripped).  Measured against the
# AMD Radeon gateway (developer.amd.com.cn/radeon/api/v1, Qwen3.8-27B,
# provider ``openai``): ``thinking`` → 400 ``"thinking" is not supported``;
# ``chat_template_kwargs`` → reasoning_tokens 0 and ~8x lower latency.
THINKING_SHAPE_BY_GATEWAY_HOST: dict[str, str] = {
    "developer.amd.com.cn": THINKING_SHAPE_CHAT_TEMPLATE,
}

# Provider-scoped declarations for gateways configured under their own name
# rather than under ``provider: openai``.  Consulted only after the host map,
# which is the stronger signal (the same provider string fronts both
# conventions).
THINKING_SHAPE_BY_PROVIDER: dict[str, str] = {
    "amd": THINKING_SHAPE_CHAT_TEMPLATE,
    "sglang": THINKING_SHAPE_CHAT_TEMPLATE,
    "vllm": THINKING_SHAPE_CHAT_TEMPLATE,
}


def _gateway_host(base_url: str) -> str:
    """Return the lower-cased host of *base_url*.

    Scheme, credentials, port and path are stripped, so
    ``https://user@Developer.AMD.com.cn:443/radeon/api/v1`` yields
    ``developer.amd.com.cn``.  Returns ``""`` when *base_url* carries no host.
    """
    after_scheme = base_url.strip().partition("://")[2]
    host_and_port = after_scheme.partition("/")[0]
    host = host_and_port.rpartition("@")[2]
    return host.partition(":")[0].lower()


def thinking_disable_body(provider: str, base_url: str) -> dict[str, Any]:
    """Return the ``extra_body`` that disables thinking on this gateway.

    Resolution order — ``base_url`` host, then *provider*, then
    :data:`DEFAULT_THINKING_SHAPE` (the historical Anthropic-style shape).  An
    unmapped gateway therefore keeps today's byte-identical request.

    The body is deep-copied so no caller can mutate the shared registry and
    leak a changed shape into a later request.
    """
    shape = (
        THINKING_SHAPE_BY_GATEWAY_HOST.get(_gateway_host(base_url))
        or THINKING_SHAPE_BY_PROVIDER.get(provider.strip().lower())
        or DEFAULT_THINKING_SHAPE
    )
    return deepcopy(THINKING_DISABLE_BODIES[shape])


# ---------------------------------------------------------------------------
# Extractor
# ---------------------------------------------------------------------------


class LLMExtractor:
    """Extract structured fields from a collected :class:`Item` using an LLM.

    Parameters
    ----------
    config : Config, optional
        Application configuration.  If omitted the extractor tries to load the
        config from the default paths (``.autoinfo/config.yaml`` or
        ``~/.autoinfo/config.yaml``).  When neither exists an empty config is
        used and the provider/model fall back to their defaults.
    """

    def __init__(self, config: Optional[Config] = None) -> None:
        if config is None:
            config_path = get_config_path()
            if config_path is not None:
                config = load_config(config_path)
            else:
                config = Config()

        # Per-task model routing: extraction/classification resolves through
        # the "extraction" task config (deepseek-v4-flash this release).  The
        # base config is returned as-is when no task config exists, so
        # historical defaults are preserved exactly.
        config = Config(llm=_resolve_task_llm_config(config, "extraction"))

        self._config = config
        self._json_mode = config.llm.json_mode
        self._reasoning_model = config.llm.reasoning_model
        self._timeout = float(config.llm.timeout or DEFAULT_LLM_TIMEOUT)

        provider = config.llm.provider or DEFAULT_PROVIDER
        model = config.llm.model or DEFAULT_MODEL
        self._model = config.llm.resolve_model() or f"{provider}/{model}"
        self._base_url = config.llm.base_url

        # If the config carries an API key, let the environment variable take
        # it — LiteLLM reads OPENROUTER_API_KEY automatically for OpenRouter
        # calls, OPENAI_API_KEY for OpenAI calls, etc.
        # Fall back to the AUTOINFO_LLM_API_KEY env var when the config key is
        # empty or is an unresolved ${ENV} placeholder (fixes #119: llm.py
        # previously ignored AUTOINFO_LLM_API_KEY entirely, while
        # _is_llm_configured / _resolve_llm_config in mcp/validation.py
        # honored it — inconsistent key resolution).
        resolved_key = config.llm.api_key or ""
        if (
            isinstance(resolved_key, str)
            and resolved_key.startswith("${")
            and resolved_key.endswith("}")
        ):
            resolved_key = os.environ.get(resolved_key[2:-1], "")
        if not resolved_key:
            resolved_key = os.environ.get("AUTOINFO_LLM_API_KEY", "")
        if resolved_key:
            env_key = f"{provider.upper()}_API_KEY"
            os.environ.setdefault(env_key, resolved_key)

        # Build fallback model chain from config.llm.fallback.
        # Each entry is a dict with "model" (provider/model string) and
        # optional "base_url".  API keys are set via env vars so that
        # LiteLLM picks them up automatically at call time.
        self._fallback_models: list[dict[str, str]] = []
        for fb in config.llm.fallback:
            fb_provider = fb.provider or provider
            fb_model = fb.model or model
            fb_full = f"{fb_provider}/{fb_model}"
            # Skip duplicates (e.g. same model already in chain)
            if fb_full == self._model:
                continue
            # Set API key env var for this fallback provider
            if fb.api_key:
                env_key = f"{fb_provider.upper()}_API_KEY"
                os.environ.setdefault(env_key, fb.api_key)
            fb_burl = fb.base_url or ""
            self._fallback_models.append(
                {
                    "model": fb_full,
                    "base_url": fb_burl,
                }
            )

    def _should_use_json_mode(self) -> bool:
        """Return True only when json_mode is enabled AND not a reasoning model.

        Reasoning models (e.g. DeepSeek-R1) do not support
        ``response_format={"type": "json_object"}``.  When the config flag
        ``reasoning_model`` is set, json_object is *always* skipped, even if
        ``json_mode`` is ``True``.
        """
        return self._json_mode and not self._reasoning_model

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract(
        self,
        item: Item,
        schema: Optional[list[str]] = None,
    ) -> ExtractionResult:
        """Extract structured fields from *item*.

        Returns an :class:`ExtractionResult` with the parsed fields.  If the
        LLM call or JSON parsing fails the result contains empty/default values
        (no exception is raised).
        """
        try:
            return self._call_llm(item, schema)
        except Exception as exc:
            logger.error("LLM extraction failed for item %s: %s", item.id, exc)
            return ExtractionResult(item_id=item.id, title=item.title)

    def dry_run(
        self,
        item: Item,
        schema: Optional[list[str]] = None,
    ) -> str:
        """Return the full prompt that *would* be sent to the LLM.

        No API call is made — useful for debugging and prompt iteration.
        """
        system, user = self._build_prompt(item, schema)
        return f"System:\n{system}\n\nUser:\n{user}"

    def extract_with_retry(
        self,
        item: Item,
        max_retries: int = 2,
        schema: Optional[list[str]] = None,
    ) -> ExtractionResult:
        """Extract with retry logic.

        On failure the method logs a warning, waits 1 second, and retries.
        If all attempts fail a :class:`RuntimeError` is raised.

        Raises
        ------
        RuntimeError
            When extraction fails after *max_retries* + 1 attempts.
        """
        last_exception: Optional[Exception] = None

        for attempt in range(max_retries + 1):
            try:
                return self._call_llm(item, schema)
            except Exception as exc:
                last_exception = exc
                logger.warning(
                    "LLM extraction attempt %d/%d failed: %s",
                    attempt + 1,
                    max_retries + 1,
                    exc,
                )
                if attempt < max_retries:
                    time.sleep(1)

        raise RuntimeError(
            f"LLM extraction failed after {max_retries + 1} attempts (no fallback configured)"
            if not self._fallback_models
            else f"LLM extraction failed after {max_retries + 1} attempts "
            f"(all primary + fallback models exhausted)"
        ) from last_exception

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _build_prompt(
        self,
        item: Item,
        schema: Optional[list[str]] = None,
    ) -> tuple[str, str]:
        """Build (system_prompt, user_prompt) for the given *item*.

        Default fields (TL;DR, key points, entities, relevance score) are
        **always** included in the prompt.  When *schema* is provided any
        additional field names not in the default set are treated as custom
        fields and appended with an "Extract additionally" instruction.
        When *schema* is ``None`` only the default fields are requested.
        """
        if schema is None:
            fields = DEFAULT_SCHEMA
            custom = []
        else:
            fields = DEFAULT_FIELDS[:]
            custom = [f for f in schema if f not in DEFAULT_FIELDS]

        lines = [
            SYSTEM_PROMPT,
            "",
            EXTRACTION_ENTITY_FIDELITY_CONSTRAINT,
            "",
            "Extract the following fields:",
        ]
        for field in fields:
            desc = FIELD_DESCRIPTIONS.get(field, f'"{field}": <value>')
            lines.append(f"  - {desc}")

        # Append entity type guidance when entities are requested
        if "entities" in fields:
            lines.append("")
            lines.append("Entity types: " + ", ".join(ENTITY_TYPES))

        if custom:
            lines.append("")
            lines.append("Extract additionally:")
            for cf in custom:
                # Auto-generate description from field name
                desc = cf.replace("_", " ").replace("-", " ").title()
                lines.append(f'  - "{cf}": {desc}')

        lines.append("")
        lines.append("Return all fields in a single JSON object.")

        system = "\n".join(lines)
        user = (
            f"Title: {item.title}\n\n"
            f"Content: {item.content}\n\n"
            "Extract structured information from this article."
        )
        return system, user

    @staticmethod
    def _get_litellm() -> Any:
        """Lazily import and return the ``litellm`` module.

        Returns ``None`` when the package is not available (graceful
        degradation for environments where LiteLLM is not installed).
        """
        try:
            import logging as _logging
            import sys as _sys

            import litellm  # noqa: PLC0415 — deferred import

            # Keep LiteLLM's debug/error chatter (Give Feedback / Get Help
            # stack, debug info) off of stdout — it would corrupt the CLI's
            # redirected product payload. Issue #180. We silence the debug
            # banner outright and pin the "LiteLLM" logger to stderr with
            # propagate disabled so nothing escapes to stdout.
            litellm.suppress_debug_info = True
            _litellm_logger = _logging.getLogger("LiteLLM")
            _litellm_logger.propagate = False
            _handlers_changed = False
            for _handler in list(_litellm_logger.handlers):
                if isinstance(_handler, _logging.StreamHandler):
                    try:
                        _handler.setStream(_sys.stderr)
                    except ValueError:
                        # ``StreamHandler.setStream`` flushes the OLD stream
                        # before installing the new one, so a handler still
                        # pointing at a stream that was closed underneath it
                        # (e.g. a pytest capture stream from a previous test)
                        # raises ``ValueError: I/O operation on closed file``
                        # — which would abort every LLM call. Drop the dead
                        # handler; the rebuild below installs a live one.
                        _litellm_logger.removeHandler(_handler)
                        continue
                    _handlers_changed = True
            if not _handlers_changed:
                _stderr_handler = _logging.StreamHandler(_sys.stderr)
                _litellm_logger.addHandler(_stderr_handler)

            return litellm
        except (ImportError, ModuleNotFoundError):
            logger.error(LLM_EXTRA_MISSING_MESSAGE)
            return None

    def _call_llm(
        self,
        item: Item,
        schema: Optional[list[str]] = None,
    ) -> ExtractionResult:
        """Execute the LLM completion and parse the result.

        Delegates the primary + fallback chain walk to
        :func:`call_with_fallback` (issue #147 — single shared helper for
        every LLM call path).  Raises :class:`RuntimeError` only after
        **all** models have failed; the caller (``extract`` /
        ``extract_with_retry``) decides how to handle that final failure.

        Issue #934: a truncated response (``finish_reason=length`` or JSON
        cut off mid-object) gets **one** escalated retry
        (:data:`_EXTRACTION_MAX_TOKENS` → :data:`_EXTRACTION_ESCALATION_MAX_TOKENS`)
        instead of silently ingesting the empty parse.  A non-truncation
        parse failure keeps the historical single-attempt behaviour at the
        base budget.
        """
        system, user_prompt = self._build_prompt(item, schema)

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt},
        ]
        json_mode = self._should_use_json_mode()

        parsed: dict[str, Any] = {}
        usage: dict[str, Any] = {}
        for attempt in range(2):
            effective_max_tokens = (
                _EXTRACTION_ESCALATION_MAX_TOKENS if attempt > 0 else _EXTRACTION_MAX_TOKENS
            )
            response = call_with_fallback(
                messages=messages,
                base_url=self._base_url,
                max_tokens=effective_max_tokens,
                temperature=0.1,
                json_mode=json_mode,
                reasoning_model=self._reasoning_model,
                timeout=self._timeout,
                config=self._config,
            )

            if hasattr(response, "usage") and response.usage is not None:
                usage = {
                    "prompt_tokens": getattr(response.usage, "prompt_tokens", 0),
                    "completion_tokens": getattr(response.usage, "completion_tokens", 0),
                    "total_tokens": getattr(response.usage, "total_tokens", 0),
                }

            choice = response.choices[0]
            content: str = choice.message.content
            parse_errors: list[str] = []
            parsed = self._parse_response(content, errors=parse_errors)
            if parsed:
                break

            finish_reason = getattr(choice, "finish_reason", None)
            if not isinstance(finish_reason, str):
                finish_reason = None
            truncated = finish_reason == "length" or looks_truncated_json(content)
            if not truncated:
                # Historical behaviour: a non-truncation parse failure is a
                # single attempt at the base budget (no retry to re-roll).
                break
            if attempt == 0:
                logger.warning(
                    "LLM extraction response truncated (finish_reason=%s) — "
                    "retrying once with escalated max_tokens=%d",
                    finish_reason,
                    _EXTRACTION_ESCALATION_MAX_TOKENS,
                )
            # attempt 1 truncated too: fall through with the empty parse —
            # the lenient contract below still applies, now visibly.

        custom_field_names: list[str] = []
        if schema is not None:
            custom_field_names = [f for f in schema if f not in DEFAULT_FIELDS]

        custom_fields: dict[str, Any] = {}
        for cf in custom_field_names:
            if cf in parsed:
                custom_fields[cf] = parsed[cf]

        return ExtractionResult(
            item_id=item.id,
            title=item.title,
            tl_dr=_coerce_text(parsed.get("tl_dr", "")),
            key_points=_coerce_str_list(parsed.get("key_points", [])),
            entities=_coerce_entities(parsed.get("entities", [])),
            relevance_score=_coerce_relevance_score(parsed.get("relevance_score", 0)),
            custom_fields=custom_fields,
            usage=usage,
        )

    @staticmethod
    def _parse_response(
        content: str | None,
        errors: list[str] | None = None,
    ) -> dict[str, Any]:
        """Parse the LLM response as JSON via :func:`parse_json_response`.

        Returns an empty dict when all strategies fail or content is ``None``
        — the historical lenient contract for extraction.  The raising
        contract lives in the public :func:`parse_json_response`.  When
        *errors* is a list, one message per failure mode is appended so the
        caller can tell an unparseable (possibly truncated) response apart
        from a legitimately empty one (issue #934).
        """
        if content is None:
            logger.warning("LLM returned None content — empty response")
            if errors is not None:
                errors.append("LLM returned None content")
            return {}
        try:
            parsed = parse_json_response(content)
        except json.JSONDecodeError as exc:
            logger.warning("Failed to parse LLM response as JSON: %.200s", content or "")
            if errors is not None:
                errors.append(f"JSONDecodeError: {exc.msg}")
            return {}
        if isinstance(parsed, dict):
            return parsed
        logger.warning("LLM response parsed but is not a JSON object: %.200s", content or "")
        if errors is not None:
            errors.append("parsed JSON is not an object")
        return {}


def _coerce_text(value: Any) -> str:
    """Coerce an LLM-returned scalar to ``str`` without raising (issue #725).

    Models occasionally return a non-string shape for text fields (a number,
    a nested object, ``null``).  Callers treat ``tl_dr`` as text, so degrade
    to a stringified value instead of an ``AttributeError`` mid-pipeline.
    """
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return str(value)


def _coerce_str_list(value: Any) -> list[str]:
    """Coerce an LLM-returned ``key_points`` field to ``list[str]`` (#725).

    Downstream consumers call ``.split()`` on every element, so a bare string
    or a list of dicts would crash them.  A bare string becomes a single
    element; non-string list elements are dropped (logged at debug).
    """
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value.strip() else []
    if isinstance(value, (list, tuple)):
        return [v for v in value if isinstance(v, str) and v.strip()]
    return []


def _coerce_entities(value: Any) -> list[dict[str, Any]]:
    """Coerce an LLM-returned ``entities`` field to ``list[dict]`` (#725).

    The contract is ``[{"name": ..., "type": ...}]``, but models return bare
    strings (``"Entity A, Entity B"``) or lists of strings often enough that
    ``entity.get("name")`` crashed the process worker with ``'str' object has
    no attribute 'get'``.  Normalization rules:

    - ``dict`` elements are kept, with ``name`` coerced to ``str``;
    - ``str`` elements become ``{"name": element}``;
    - a top-level bare string is split on common delimiters (ASCII/CJK comma,
      semicolons, newlines) into one entity per fragment;
    - anything else is dropped.
    """
    if value is None:
        return []
    if isinstance(value, str):
        fragments = re.split(r"[,;；、，\n]+", value)
        return [{"name": f.strip()} for f in fragments if f.strip()]
    if not isinstance(value, (list, tuple)):
        return []
    entities: list[dict[str, Any]] = []
    for element in value:
        if isinstance(element, dict):
            name = element.get("name")
            if name is None or not str(name).strip():
                continue
            entity = dict(element)
            entity["name"] = str(name).strip()
            entities.append(entity)
        elif isinstance(element, str):
            if element.strip():
                entities.append({"name": element.strip()})
    return entities


def _coerce_relevance_score(value: Any) -> float:
    """Coerce an LLM-returned ``relevance_score`` to a 0-100 float (#725).

    ``float("high")`` raised ``ValueError`` and failed the whole item; any
    non-numeric shape (verbal labels, ``null``) now degrades to ``0.0``.
    """
    try:
        return max(0.0, min(100.0, float(value)))
    except (TypeError, ValueError):
        return 0.0


def parse_json_response(content: str | None) -> Any:
    """Parse LLM output as JSON, tolerating markdown and prose noise.

    Strategies, in order:

    1. Direct :func:`json.loads` (plain JSON object or array).
    2. Extract JSON from a markdown fenced code block (`` ```json ... ``` ``
       or a bare `` ``` ... ``` ``).
    3. Extract the first ``{…}`` brace-delimited block from surrounding
       prose.

    Parameters
    ----------
    content:
        The raw LLM response text, or ``None`` when the model returned no
        content.

    Returns
    -------
    Any
        The parsed JSON value (typically a ``dict`` or ``list``).

    Raises
    ------
    json.JSONDecodeError
        When *content* is ``None`` (empty response) or none of the three
        strategies yields valid JSON.  Callers decide the failure policy —
        e.g. retry/block (quality gates) or a graceful error envelope
        (MCP tools).
    TypeError
        When *content* is not a string (mirrors :func:`json.loads`).
    """
    if content is None:
        raise json.JSONDecodeError("LLM returned no parseable content", "", 0)
    if not isinstance(content, str):
        raise TypeError(f"LLM response content must be a string, got {type(content).__name__}")

    # Strategy 1 — direct JSON
    try:
        return _json_loads(content)
    except (json.JSONDecodeError, TypeError):
        pass

    # Strategy 1b — text-level repair, then direct JSON (issue #533)
    repaired = _repair_json_text(content)
    if repaired != content:
        try:
            return _json_loads(repaired)
        except (json.JSONDecodeError, TypeError):
            pass

    # Strategy 2 — markdown fenced code block
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", content)
    if match:
        for candidate in _repair_candidates(match.group(1)):
            try:
                return _json_loads(candidate)
            except (json.JSONDecodeError, TypeError):
                continue

    # Strategy 3 — bare JSON object anywhere in the text
    match = re.search(r"\{[\s\S]*\}", content)
    if match:
        for candidate in _repair_candidates(match.group(0)):
            try:
                return _json_loads(candidate)
            except (json.JSONDecodeError, TypeError):
                continue

    raise json.JSONDecodeError("Failed to parse LLM response as JSON", content, 0)


# ---------------------------------------------------------------------------
# Truncation detection (issue #934)
# ---------------------------------------------------------------------------

#: Base extraction completion budget (the historical literal ``4000``).
_EXTRACTION_MAX_TOKENS = 4000

#: Escalated budget for a retry after a truncated response — the same ×2
#: step the digest-synthesis rescue uses (#931: 8000 → 16000).
_EXTRACTION_ESCALATION_MAX_TOKENS = 8000


def looks_truncated_json(content: str | None) -> bool:
    """Return True when *content* looks like a JSON object cut off mid-stream.

    Heuristic for an LLM response whose generation stopped before the JSON
    closed: an unterminated string, an unbalanced brace/bracket, or a
    dangling escape at the end.  Prose before the opening brace is skipped.
    Non-JSON content (no brace at all) is not truncation.

    Single shared implementation for every call path (#934): the extraction
    pipeline (:class:`LLMExtractor`) and the output layer (digest synthesis,
    issue #931) must agree on what counts as truncation.
    """
    if not content:
        return False
    start = content.find("{")
    if start == -1:
        return False
    in_string = False
    escaped = False
    depth_obj = 0
    depth_arr = 0
    for ch in content[start:]:
        if escaped:
            escaped = False
            continue
        if in_string:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            depth_obj += 1
        elif ch == "}":
            depth_obj -= 1
        elif ch == "[":
            depth_arr += 1
        elif ch == "]":
            depth_arr -= 1
    return in_string or escaped or depth_obj > 0 or depth_arr > 0


# ---------------------------------------------------------------------------
# JSON tolerance helpers (issue #533)
# ---------------------------------------------------------------------------

#: Pre-existing JSON keywords that a bare-word repair must never overwrite.
_JSON_LITERALS = frozenset({"true", "false", "null"})

#: A bare (unquoted) object key: ``{key:`` or ``,key:``.
_BARE_KEY_RE = re.compile(r"([{,]\s*)([A-Za-z_][A-Za-z0-9_]*)(\s*:)")

#: A bare identifier in value position: after ``:``, ``,`` or ``[`` and before
#: ``,``, ``}`` or ``]``.  Example: ``{"score": wiggle}``.
_BARE_VALUE_RE = re.compile(r"([:,\[]\s*)([A-Za-z_][A-Za-z0-9_]*)(\s*[,}\]])")

#: ``NaN`` / ``Infinity`` / ``-Infinity`` as a bare token.
_NAN_INF_RE = re.compile(r"(?<![\w\"'])-?(?:NaN|Infinity)(?![\w\"'])")

#: A single-quoted JSON string (``'key'`` / ``'value'``).
_SINGLE_QUOTED_RE = re.compile(r"'((?:[^'\\]|\\.)*)'")

#: Trailing comma before a closing brace/bracket.
_TRAILING_COMMA_RE = re.compile(r",(\s*[}\]])")

#: A ``+`` sign on a number in value position (``: +5`` -> ``: 5``).
_PLUS_NUMBER_RE = re.compile(r"([:,\[]\s*)\+(\d)")

#: A bare percentage in value position (``: 30%`` -> ``: "30%"``).
_BARE_PERCENT_RE = re.compile(r"([:,\[]\s*)(-?\d+(?:\.\d+)?%)(\s*[,}\]])")


def _json_loads(text: str) -> Any:
    """``json.loads`` that degrades non-standard ``NaN``/``Infinity`` to ``None``.

    Python's decoder accepts ``NaN``/``Infinity`` and maps them to non-finite
    floats even though JSON forbids them; AutoInfo treats such values as
    unparseable and yields ``None`` instead (issue #533).
    """
    return json.loads(text, parse_constant=lambda _token: None)


def _repair_bare_key(match: re.Match[str]) -> str:
    return f'{match.group(1)}"{match.group(2)}"{match.group(3)}'


def _repair_bare_value(match: re.Match[str]) -> str:
    if match.group(2) in _JSON_LITERALS:
        return match.group(0)
    return f"{match.group(1)}null{match.group(3)}"


def _repair_single_quotes(match: re.Match[str]) -> str:
    inner = match.group(1).replace("\\'", "'")
    return f'"{inner}"'


def _repair_json_text(text: str) -> str:
    """Best-effort repair of *illegal values inside* a JSON-looking string.

    Only handles mechanical, unambiguous defects — trailing commas, single
    quotes, ``NaN``/``Infinity``, a leading ``+``, a bare percentage, an
    unquoted key, and a bare identifier in value position (``null``).  It is
    deliberately conservative: when a defect cannot be repaired with certainty
    the original (still-broken) text is returned unchanged rather than
    guessed at, so :func:`parse_json_response` falls through to its other
    strategies and, ultimately, still raises ``json.JSONDecodeError``.

    Never raises.
    """
    text = _SINGLE_QUOTED_RE.sub(_repair_single_quotes, text)
    text = _TRAILING_COMMA_RE.sub(r"\1", text)
    text = _NAN_INF_RE.sub("null", text)
    text = _PLUS_NUMBER_RE.sub(r"\1\2", text)
    text = _BARE_PERCENT_RE.sub(r'\1"\2"\3', text)
    text = _BARE_KEY_RE.sub(_repair_bare_key, text)
    text = _BARE_VALUE_RE.sub(_repair_bare_value, text)
    return text


def _repair_candidates(text: str) -> list[str]:
    """Return *text* and its repaired form for trial ``json.loads`` calls."""
    repaired = _repair_json_text(text)
    if repaired == text:
        return [text]
    return [text, repaired]


def salvage_fields(
    payload: dict[str, Any],
    required: dict[str, type] | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Coerce *payload* fields to an expected type schema.

    For every field declared in *required*:

    - a value already of the expected type (or losslessly convertible to it,
      e.g. ``"30%"`` -> ``30.0`` for ``float``) is kept/coerced;
    - a missing field, or a value that cannot be converted without data loss,
      is set to ``None`` and its name is appended to ``invalid_fields``.

    The input is never mutated — a shallow copy is returned.  With
    ``required=None`` the copy is returned unchanged and no field is checked.

    Parameters
    ----------
    payload:
        The parsed JSON object to sanitise.
    required:
        Field name -> expected Python type.  ``None`` disables checking.

    Returns
    -------
    tuple[dict, list[str]]
        ``(payload', invalid_fields)``.
    """
    if not isinstance(payload, dict):
        raise TypeError(f"salvage_fields expected a dict, got {type(payload).__name__}")

    result: dict[str, Any] = dict(payload)
    invalid_fields: list[str] = []
    if required is None:
        return result, invalid_fields

    for field_name, expected in required.items():
        if field_name not in result:
            invalid_fields.append(field_name)
            result[field_name] = None
            continue
        coerced, ok = _coerce_field_value(result[field_name], expected)
        if ok:
            result[field_name] = coerced
        else:
            result[field_name] = None
            invalid_fields.append(field_name)

    return result, invalid_fields


def _parse_numeric_string(value: str) -> float | None:
    """Parse ``"30"`` / ``"30%"`` / ``"1,200"`` into a float, else ``None``."""
    text = value.strip().replace(",", "")
    if text.endswith("%"):
        text = text[:-1]
    text = text.strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _coerce_field_value(value: Any, expected: type | None) -> tuple[Any, bool]:
    """Losslessly coerce *value* to *expected*.

    Returns ``(coerced, True)`` on success and ``(None, False)`` when the
    conversion would lose information (or is undefined).
    """
    if expected is None or value is None:
        return value, True

    if expected is bool:
        return (value, True) if isinstance(value, bool) else (None, False)

    if isinstance(value, bool):
        if expected is str:
            return ("true" if value else "false"), True
        return None, False

    if expected is float:
        if isinstance(value, float):
            return value, True
        if isinstance(value, int):
            return float(value), True
        if isinstance(value, str):
            parsed = _parse_numeric_string(value)
            if parsed is not None:
                return parsed, True
        return None, False

    if expected is int:
        if isinstance(value, int):
            return value, True
        if isinstance(value, float):
            return (int(value), True) if value.is_integer() else (None, False)
        if isinstance(value, str):
            parsed = _parse_numeric_string(value)
            if parsed is not None and float(parsed).is_integer():
                return int(parsed), True
        return None, False

    if expected is str:
        if isinstance(value, str):
            return value, True
        if isinstance(value, (int, float)):
            return str(value), True
        return None, False

    if expected is list:
        if isinstance(value, list):
            return value, True
        if isinstance(value, tuple):
            return list(value), True
        return None, False

    if expected is dict:
        return (value, True) if isinstance(value, dict) else (None, False)

    if isinstance(value, expected):
        return value, True
    return None, False


def repair_json_once(
    raw_text: str | None,
    *,
    error: BaseException,
    llm_call: Callable[[str], str],
) -> Any:
    """Ask the model once to re-emit a malformed JSON response.

    A single repair attempt is assembled from the bad output plus the concrete
    parse *error*; *llm_call* (injected by the caller, so tests can stub it and
    production can reuse its existing channel) performs the call.  The returned
    text is parsed through :func:`parse_json_response`.

    The contract is one attempt only.  If the repair call fails or still does
    not yield valid JSON, an exception ``error``'s message (carrying the
    offending field, if any) is surfaced; a ``JSONDecodeError`` keeps that type
    so callers can keep branching on it.

    Parameters
    ----------
    raw_text:
        The malformed LLM response.
    error:
        The original parse failure to echo back to the model.
    llm_call:
        ``prompt -> response_text``.

    Returns
    -------
    Any
        The parsed repaired JSON value.

    Raises
    ------
    json.JSONDecodeError
        If *error* is a ``JSONDecodeError`` (message enriched with the repair
        failure).
    BaseException
        Otherwise the original *error*, re-raised with a chained cause.
    """
    prompt = (
        "The following text was meant to be a single valid JSON value but "
        "could not be parsed.\n\n"
        f"Parse error: {error}\n\n"
        f"Text:\n{raw_text}\n\n"
        "Return ONLY the corrected JSON value. No prose, no markdown fences, "
        "no explanation."
    )
    try:
        repaired_text = llm_call(prompt)
        return parse_json_response(repaired_text)
    except Exception as repair_error:
        message = (
            "repair_json_once failed after one repair attempt "
            f"(original error: {error}; repair attempt error: {repair_error})"
        )
        if isinstance(error, json.JSONDecodeError):
            raise json.JSONDecodeError(message, error.doc, error.pos) from repair_error
        try:
            error.add_note(message)
        except AttributeError:  # pragma: no cover - Python < 3.11
            pass
        raise error from repair_error


def _completion_request(
    entry: dict[str, str],
    messages: list[dict[str, str]],
    *,
    max_tokens: int,
    temperature: float,
    json_mode: bool,
    reasoning_model: bool,
    timeout: float | None,
    disable_thinking: bool = True,
) -> dict[str, Any]:
    """Build the LiteLLM completion kwargs for a single chain *entry*.

    ``response_format`` is added only when ``json_mode`` is set **and** the
    effective reasoning-model flag is ``False`` — reasoning providers
    reject the parameter, so callers rely on the prompt plus
    :func:`parse_json_response` instead (issue #178).

    ``disable_thinking`` (default True for reasoning models) sends the
    gateway-correct disable body resolved by :func:`thinking_disable_body`, so
    the model's chain-of-thought does not consume the shared ``max_tokens``
    budget — on DeepSeek-style reasoning endpoints the reasoning pass runs
    *before* the content pass, so a small budget (e.g. 2000) can be exhausted
    by thinking alone, truncating the JSON output mid-object
    (finish_reason=length).  Judgment gates pass ``disable_thinking=False`` and
    therefore send no disable body at all.
    """
    kwargs: dict[str, Any] = {
        "model": entry["model"],
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "api_base": entry["base_url"] or None,
        "api_key": entry["api_key"] or None,
        "timeout": timeout,
    }
    if reasoning_model and disable_thinking:
        # Gated on the reasoning flag only: non-reasoning providers reject the
        # parameter outright.  The shape is per-gateway, never spelled out here.
        #
        # The kwarg MUST be ``extra_body``: that is LiteLLM's passthrough for
        # provider-specific body params.  ``additional_body`` is an OpenAI SDK
        # name that LiteLLM does not recognise -- it is silently dropped, so a
        # disable body sent under that name never reaches the gateway and the
        # model keeps reasoning (measured: reasoning_tokens stayed at 45 and the
        # shared max_tokens budget was exhausted, finish_reason=length).
        kwargs["extra_body"] = thinking_disable_body(entry["provider"], entry["base_url"])
    if json_mode and not reasoning_model:
        kwargs["response_format"] = {"type": "json_object"}
    return kwargs


def _litellm_model_name(raw: str, provider: str) -> str:
    """Normalize a configured model name into the LiteLLM candidate (#791).

    A name that already carries a provider prefix is sent as-is (never
    re-prefixed — ``openai/openai/x`` makes the gateway answer "no category
    route found"); a bare name is never sent alone — LiteLLM rejects it with
    "LLM Provider NOT provided", so a bare name always becomes
    ``{provider}/{bare}`` as the first candidate.  Empty input keeps the
    historical no-config default: ``DEFAULT_MODEL`` is itself namespaced
    (e.g. ``deepseek/deepseek-chat``) and keeps its ``{provider}/`` wrap.
    """
    if not raw:
        return f"{provider}/{DEFAULT_MODEL}"
    return raw if "/" in raw else f"{provider}/{raw}"


# ---------------------------------------------------------------------------
# Choke-point cost metering (#863)
# ---------------------------------------------------------------------------

_cost_attributes: ContextVar[dict[str, str]] = ContextVar("autoinfo_cost_attributes", default={})
"""Per-thread attribution for ``cost_log`` rows (#863) — domain / item_id."""


@contextmanager
def cost_attributes(**attrs: str) -> Iterator[None]:
    """Attach attribution metadata to every LLM call made inside the block.

    The choke-point metering in :func:`call_with_fallback` reads this
    per-thread context when writing ``cost_log`` rows, so callers that know
    their attribution (e.g. the process pipeline's extraction step) keep
    ``domain`` / ``item_id`` on their cost rows.  Callers that don't set the
    context are still metered — with empty attribution, which is strictly
    better than the pre-#863 behavior where the G3 relevance judge and any
    direct :class:`LLMExtractor` usage were invisible to budget-alert /
    cost-dashboard entirely.
    """
    merged = {**_cost_attributes.get(), **attrs}
    token = _cost_attributes.set(merged)
    try:
        yield
    finally:
        _cost_attributes.reset(token)


def _log_response_cost(model: str, response: Any) -> None:
    """Best-effort ``cost_log`` metering at the single LLM choke point (#863).

    Logs one ``llm_tokens`` row per successful provider response that carries
    integer token counters.  Never raises: metering must not be able to break
    an LLM call, and MagicMock-style test doubles (whose auto-created
    ``usage`` attributes are not ints) are skipped by the int guard instead
    of being logged as garbage.
    """
    try:
        usage = getattr(response, "usage", None)
        if usage is None and isinstance(response, dict):
            usage = response.get("usage")
        if usage is None:
            return
        if isinstance(usage, dict):
            prompt_tokens = usage.get("prompt_tokens")
            completion_tokens = usage.get("completion_tokens")
        else:
            prompt_tokens = getattr(usage, "prompt_tokens", None)
            completion_tokens = getattr(usage, "completion_tokens", None)
        if not isinstance(prompt_tokens, int) or not isinstance(completion_tokens, int):
            return
        if prompt_tokens <= 0 and completion_tokens <= 0:
            return
        attrs = _cost_attributes.get() or {}
        # Local import: cost.py sits below llm.py in the dependency graph and
        # must never import llm.py back (mirrors the process.py seam).
        from autoinfo.cost import CostMeter  # noqa: PLC0415

        CostMeter().log_llm_tokens(
            model=model,
            input_tokens=int(prompt_tokens),
            output_tokens=int(completion_tokens),
            domain=attrs.get("domain", ""),
            item_id=attrs.get("item_id", ""),
        )
    except Exception as exc:  # metering is best-effort — never break the call
        logger.warning("cost_log metering skipped for model %s: %s", model, exc)


def call_with_fallback(
    messages: list[dict[str, str]],
    *,
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    max_tokens: int | None = None,
    temperature: float = 0.1,
    json_mode: bool = False,
    reasoning_model: bool | None = None,
    timeout: float | None = None,
    config: Config | None = None,
    disable_thinking: bool = True,
    task: str | None = None,
    engine: str | None = None,
) -> Any:
    """Call LiteLLM through the configured primary + fallback model chain.

    Walks ``[primary] + config.llm.fallback`` — when the primary model
    fails each configured fallback is tried in order and the first
    successful response is returned.  Raises :class:`RuntimeError` once
    every model has failed.

    *model* overrides the config-derived primary.  *base_url* / *api_key*
    are passed through to LiteLLM only when explicitly provided —
    otherwise credentials resolve from the environment (``${ENV}``
    placeholders in fallback keys are expanded).  Fallback entries always
    come from *config* (or the on-disk config when *config* is ``None``).
    *json_mode* adds ``response_format={"type": "json_object"}`` unless
    the effective reasoning-model flag is set (see below).

    *reasoning_model* marks the model as a reasoning model that rejects
    ``response_format`` (e.g. DeepSeek-R1).  When ``None`` (default) the
    value inherits from ``config.llm.reasoning_model``; an explicit bool
    wins.  When ``json_mode`` is ``True`` and the effective flag is
    ``True``, ``response_format`` is suppressed and callers rely on the
    prompt plus :func:`parse_json_response` (issue #178).

    For a reasoning model, chain-of-thought is disabled per call by default via
    the gateway-correct body from :func:`thinking_disable_body` (DeepSeek-style
    ``thinking={"type": "disabled"}`` by default; vLLM/SGLang-style
    ``chat_template_kwargs={"enable_thinking": False}`` for mapped gateways).
    ``disable_thinking=False`` sends no disable body at all — the judgment
    gates' deliberate re-enable.

    *max_tokens* defaults to ``config.llm.max_tokens`` when set, else the
    historical 2000.  A task-level ``llm.tasks[<task>].max_tokens``
    resolved via :func:`autoinfo.config._resolve_task_llm_config` therefore
    reaches the request payload (issue #178).

    *task* routes the call through
    :func:`autoinfo.config._resolve_task_llm_config` before any value is
    read from the config: the resolved config's ``model`` and
    ``max_tokens`` become the effective defaults.  An explicit *model* /
    *max_tokens* parameter always wins over the resolved task values.
    Judgment task names (G4/G5/llm_judge) resolve their model to the
    effective judgment model (``llm.judgment_model`` → ``llm.model``
    → loud :class:`autoinfo.config.JudgmentModelNotConfiguredError`, issue
    #195) — a drifted ``llm.tasks`` entry can never re-route a judgment
    call.  ``None`` (default) keeps the historical behavior with no task
    resolution.

    Every actual provider call is guarded by a per-provider shared
    semaphore (keyed ``(provider, base_url)``, default width 4, override
    ``AUTOINFO_LLM_MAX_CONCURRENCY``) and retried on HTTP 429 / 5xx with
    jittered exponential backoff — at most ``MAX_LLM_ATTEMPTS`` attempts
    (2 retries) per chain entry, base 1.0s / factor 2 / cap 8s / +/-25%
    jitter.  The last error of the final attempt surfaces.

    Retries also share one wall-clock budget (default 60s, override
    ``AUTOINFO_LLM_RETRY_BUDGET``): once the deadline is exhausted the call
    stops retrying instead of sleeping through a long backoff chain.  See
    :func:`_retry_budget_seconds`.
    """
    if fake_llm_enabled():
        # #1008: offline deterministic stub.  Short-circuit BEFORE litellm is
        # imported or a request is built, so a machine with no key / a dead
        # endpoint can still run the full process -> export lifecycle.
        logger.info("AUTOINFO_FAKE_LLM=1: returning deterministic fake LLM response")
        return _fake_llm_response()

    if config is None:
        config_path = get_config_path()
        try:
            config = load_config(config_path) if config_path is not None else Config()
        except Exception:
            config = Config()

    if task:
        config = Config(llm=_resolve_task_llm_config(config, task))

    if reasoning_model is None:
        reasoning_model = config.llm.reasoning_model
    if max_tokens is None:
        max_tokens = config.llm.max_tokens or 2000

    # BYOM (#1310/#1325): engine=agent (default) answers from plan/answers
    # files without any network call or credential.  engine=llm keeps the path
    # below (requires the optional ``[llm]`` extra).
    effective_engine = resolve_llm_engine(config, engine)
    if effective_engine == AGENT_ENGINE:
        stage = task or _agent_stage.get()
        return _agent_answer(
            messages,
            max_tokens=max_tokens,
            temperature=temperature,
            json_mode=json_mode,
            stage=stage,
        )
    if effective_engine != LLM_ENGINE:
        raise ValueError(
            f"Unknown LLM engine {effective_engine!r}: expected 'llm' or 'agent'"
        )

    _litellm = LLMExtractor._get_litellm()
    if _litellm is None:
        raise MissingLLMExtraError(LLM_EXTRA_MISSING_MESSAGE)

    if timeout is None:
        # Issue #849: timeout=None reaches litellm and lets a dead endpoint
        # hang the connection for its own 600s default — the amplifier of the
        # Windows full-suite hang.  Always resolve an explicit budget:
        # config.llm.timeout first, else the historical default.
        timeout = float(config.llm.timeout or DEFAULT_LLM_TIMEOUT)

    provider = config.llm.provider or DEFAULT_PROVIDER
    # Issue #791: normalize once at candidate construction — see
    # :func:`_litellm_model_name`.
    primary = _litellm_model_name(model or config.llm.resolve_model() or "", provider)

    # Primary api_key precedence (shared with llm_fallback_health, config.py):
    # explicit parameter -> config.llm.api_key -> ${ENV} expansion ->
    # AUTOINFO_LLM_API_KEY (#166/#119).
    primary_key = resolve_primary_api_key(api_key or "", config)
    primary_base_url = base_url or (config.llm.base_url or "")

    chain: list[dict[str, str]] = [
        {
            "model": primary,
            # Effective provider for rate-limiting keying (shared semaphore).
            "provider": provider,
            # Primary base_url defaults to config.llm.base_url (issue #147
            # follow-up: callers like cefr/quality/qa/keywords pass no base_url,
            # so without this the primary silently hits the provider default
            # endpoint (e.g. api.openai.com) instead of the configured one).
            "base_url": primary_base_url,
            "api_key": primary_key,
        }
    ]
    for fb in config.llm.fallback:
        fb_provider = fb.provider or provider
        # Issue #791: same normalization as the primary — a prefixed
        # fallback model passes through untouched (no double prefix), a
        # bare one gets the effective fallback provider.
        fb_full = _litellm_model_name(fb.model or config.llm.model or "", fb_provider)
        if fb_full == primary:
            continue
        fb_key, key_status = resolve_fallback_api_key(
            fallback_api_key=fb.api_key or "",
            fallback_base_url=fb.base_url or "",
            primary_api_key=primary_key,
            primary_base_url=primary_base_url,
        )
        if key_status == "cross_endpoint_no_key":
            # The primary key must never be transmitted to a different
            # vendor's gateway (director decision: same-gateway only).
            logger.warning(
                "LLM fallback %s will run without an API key: its endpoint %r "
                "differs from the primary endpoint %r, so the primary key is not "
                "inherited; set an explicit api_key (or ${ENV} reference) on the "
                "fallback entry",
                fb_full,
                fb.base_url or "(provider default)",
                primary_base_url or "(none)",
            )
        elif key_status == "no_primary_key":
            logger.warning(
                "LLM fallback %s has no usable API key: it shares the primary "
                "gateway but no primary key is configured (set "
                "AUTOINFO_LLM_API_KEY or llm.api_key)",
                fb_full,
            )
        chain.append(
            {
                "model": fb_full,
                "provider": fb_provider,
                "base_url": fb.base_url or "",
                "api_key": fb_key,
            }
        )

    attempted: list[str] = []
    last_exception: Optional[Exception] = None

    # One deadline for the whole chain: elapsed request time + backoff sleeps
    # may never extend past the budget (#1008).
    retry_budget = _retry_budget_seconds()
    retry_deadline = time.monotonic() + retry_budget

    for entry in chain:
        attempted.append(entry["model"])
        # Shared per-provider semaphore: bounds concurrent in-flight calls to
        # this (provider, base_url) across every LLM caller in the process.
        semaphore = get_provider_semaphore(entry["provider"], entry["base_url"])
        entry_error: Optional[Exception] = None
        for attempt in range(MAX_LLM_ATTEMPTS):
            try:
                with semaphore:
                    response = _litellm.completion(
                        **_completion_request(
                            entry,
                            messages,
                            max_tokens=max_tokens,
                            temperature=temperature,
                            json_mode=json_mode,
                            reasoning_model=reasoning_model,
                            timeout=timeout,
                            disable_thinking=disable_thinking,
                        )
                    )
                if entry["model"] != primary:
                    logger.info(
                        "Fallback to %s succeeded after primary %s failed",
                        entry["model"],
                        primary,
                    )
                # #863: single choke-point cost metering — every successful
                # provider response leaves one llm_tokens row in cost_log
                # (G3 judge / G4 / G5 / direct-extractor / synthesis paths
                # included); scattered per-path logging would double-count.
                _log_response_cost(entry["model"], response)
                return response
            except Exception as exc:
                entry_error = exc
                last_exception = exc
                # Only HTTP 429 / 5xx retry (jittered backoff, up to
                # MAX_LLM_ATTEMPTS total); everything else surfaces
                # immediately and the chain moves to the next model.
                if not _is_retryable_error(exc) or attempt >= MAX_LLM_ATTEMPTS - 1:
                    break
                delay = _backoff_delay(attempt)
                suggested = _retry_after_seconds(exc)
                if suggested is not None:
                    delay = max(delay, min(suggested, RETRY_AFTER_MAX_SECONDS))
                remaining = retry_deadline - time.monotonic()
                if remaining <= 0.0 or delay > remaining:
                    logger.warning(
                        "LLM retry budget exhausted (%.1fs) for model %s after "
                        "%d attempt(s); not retrying",
                        retry_budget,
                        entry["model"],
                        attempt + 1,
                    )
                    break
                logger.warning(
                    "LLM model %s attempt %d/%d failed (%s); retrying in %.2fs",
                    entry["model"],
                    attempt + 1,
                    MAX_LLM_ATTEMPTS,
                    exc,
                    delay,
                )
                time.sleep(delay)
        logger.warning(
            "LLM model %s failed (attempted %d/%d): %s",
            entry["model"],
            len(attempted),
            len(chain),
            entry_error,
        )

    # Judgment gate calls (G4/G5/llm_judge) must NEVER fail silently: when
    # every chain model is exhausted, raise the error to ERROR level so a
    # broken judgment gate is visible instead of quietly passing entries
    # through.  The RuntimeError still propagates to the caller, which
    # decides gate policy.
    if task in JUDGMENT_TASKS:
        logger.error(
            "Judgment task %r failed after exhausting all %d model(s) "
            "[%s] — G4/G5 gate may be impaired. Last error: %s",
            task,
            len(attempted),
            ", ".join(attempted),
            last_exception,
        )

    raise RuntimeError(
        f"All LLM models (primary + fallback) failed: {', '.join(attempted)}"
        f" — last error: {last_exception}"
    ) from last_exception
