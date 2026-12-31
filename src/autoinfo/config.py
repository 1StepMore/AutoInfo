"""YAML-based configuration loading, validation, and command guard.

Provides dataclasses for project/LLM/domain configuration, YAML parsing
with env var resolution, validation, and the ``ensure_config_exists``
guard used by CLI commands.
"""

from __future__ import annotations

import logging
import os
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Final

import yaml

from autoinfo.decision_rules import load_rule
from autoinfo.defaults import DEFAULT_LLM_TIMEOUT, DEFAULT_PROVIDER, DEFAULT_TIMEOUT_SECONDS
from autoinfo.defaults import DEFAULT_MODEL as _DEFAULT_MODEL
from autoinfo.defaults import DEFAULT_TTL_DAYS as _DEFAULT_TTL_DAYS

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Source type registry — single source of truth
# ---------------------------------------------------------------------------

# Every source type ``_build_handler`` can dispatch (``api`` covers PubMed and
# the generic HTTP API), plus ``webhook`` (inbound push, delivered via the
# webhook receiver, not ``_build_handler``) and six forward-declared types
# (T7-T10). Adding a type requires updating BOTH this set and ``_build_handler``
# — enforced by the parity test in ``tests/test_source_dispatch.py``.
VALID_SOURCE_TYPES: frozenset[str] = frozenset(
    {
        "akshare",
        "api",
        "ap_api",
        "apple_podcasts",
        "bilibili",
        "core",
        "dblp",
        "edx_sitemap",
        "email",
        "email_imap",
        "gdelt",
        "hackernews",
        "huggingface",
        "kaggle",
        "nyt",
        "openalex",
        "pdf",
        "quandl",
        "reddit",
        "reuters_mcp",
        "rss",
        "sec_edgar",
        "spotify",
        "ssrn",
        "unpaywall",
        "web",
        "webhook",
        "yahoo_finance",
        "youtube",
    }
)

# Source type -> env var names that supply its credential(s).  Single source
# of truth for source-key requirements (D4), consumed by ``alerts.py``
# (B3 credential-missing detection) and ``mcp/server.py`` (key status,
# ``init_project`` next_steps, ``add_source`` requires_key derivation).
# Union of the two historical maps (``alerts._SOURCE_KEY_ENV`` and
# ``mcp.server._SOURCE_KEY_REQUIREMENTS``): every collector whose
# ``requires_key()`` is True (ap_api, reuters_mcp, unpaywall, youtube) plus
# the collect-time key guards (nyt, spotify, quandl, kaggle, core) and the
# email/email_imap guards.  Values are env var NAMES — raw key values never
# appear here.
SOURCE_KEY_ENV_VARS: dict[str, tuple[str, ...]] = {
    "ap_api": ("AUTOINFO_AP_API_KEY",),
    "nyt": ("AUTOINFO_NYT_API_KEY",),
    "quandl": ("AUTOINFO_QUANDL_API_KEY",),
    "reuters_mcp": ("AUTOINFO_REUTERS_API_KEY",),
    "unpaywall": ("AUTOINFO_UNPAYWALL_EMAIL",),
    "youtube": ("AUTOINFO_YOUTUBE_API_KEY",),
    "spotify": ("AUTOINFO_SPOTIFY_CLIENT_ID", "AUTOINFO_SPOTIFY_CLIENT_SECRET"),
    "core": ("AUTOINFO_CORE_API_KEY",),
    "kaggle": ("KAGGLE_USERNAME", "KAGGLE_KEY"),
    "email": ("AUTOINFO_EMAIL_PASSWORD",),
    "email_imap": ("AUTOINFO_EMAIL_PASSWORD",),
}

# ---------------------------------------------------------------------------
# Placeholder-credential detection (#664)
#
# A ``requires_key: true`` source whose configured credential is a literal
# placeholder (``YOUR_TWELVEDATA_KEY``) is *unconfigured*, not configured —
# sending the placeholder verbatim is a guaranteed 401/400 on every run.
# Shared single point (D4) consumed by ``alerts.py`` (B3 detection) and
# ``collectors/http_api.py`` (pre-request gate).
# ---------------------------------------------------------------------------

_PLACEHOLDER_CREDENTIAL_RE = re.compile(
    r"""^(?:
        your[-_][a-z0-9_]*          # YOUR_TWELVEDATA_KEY / your-key
      | insert[-_][a-z0-9_]*        # INSERT_KEY_HERE
      | <[^>]*>                     # <your key here>
      | \*{3,}                      # ****
      | x{3,}                       # xxx
      | changeme | placeholder | dummy | example[-_]?key | none
    )$""",
    re.IGNORECASE | re.VERBOSE,
)

# Credential-ish settings locations scanned by both consumers, beyond the
# canonical ``api_key``: keys may ride in static ``params`` (Twelve Data
# ``apikey``, Finnhub ``token``) or static ``headers`` (``Authorization``).
CREDENTIAL_SETTING_KEYS: tuple[str, ...] = ("api_key", "password", "client_id", "token")
CREDENTIAL_PARAM_KEYS: tuple[str, ...] = ("apikey", "api_key", "token", "key", "access_token")
CREDENTIAL_HEADER_KEYS: tuple[str, ...] = ("authorization", "x-api-key")


def is_placeholder_credential(value: str) -> bool:
    """Return True when *value* is an obvious placeholder, not a real key (#664).

    Deterministic and conservative: only literal placeholder shapes
    (``YOUR_*``, ``<...>``, ``xxx``, ``changeme``, …) match.  A value that
    merely *looks short or weak* is still treated as configured — key
    strength is not detectable and must never silently disable a source.
    """
    v = (value or "").strip()
    return bool(v) and bool(_PLACEHOLDER_CREDENTIAL_RE.match(v))


def iter_credential_settings(settings: dict[str, Any] | None) -> list[tuple[str, str]]:
    """Return ``(path, value)`` for every non-empty credential-ish setting.

    Covers the canonical top-level keys (``api_key``/``password``/
    ``client_id``/``token``), their equivalents inside static ``params``
    (``apikey``, ``token``, …) and static ``headers``
    (``Authorization``/``X-API-Key`` — the ``Bearer `` prefix is stripped so
    ``Bearer ${ENV}`` / ``Bearer <placeholder>`` inspect cleanly).
    """
    if not isinstance(settings, dict):
        return []
    found: list[tuple[str, str]] = []
    for key in CREDENTIAL_SETTING_KEYS:
        v = settings.get(key)
        if isinstance(v, str) and v.strip():
            found.append((key, v.strip()))
    params = settings.get("params")
    if isinstance(params, dict):
        for key in CREDENTIAL_PARAM_KEYS:
            v = params.get(key)
            if isinstance(v, str) and v.strip():
                found.append((f"params.{key}", v.strip()))
    headers = settings.get("headers")
    if isinstance(headers, dict):
        for key in CREDENTIAL_HEADER_KEYS:
            v = headers.get(key)
            if isinstance(v, str) and v.strip():
                v = v.strip()
                if v.lower().startswith("bearer "):
                    v = v[7:].strip()
                if v:
                    found.append((f"headers.{key}", v))
    return found


# quality_tier -> tos_classification mapping (source of truth for
# ``SourceConfig.__post_init__`` tier auto-mapping and YAML parsing).
TIER_TOS_MAP: dict[int, str] = {
    1: "open",
    2: "licensed",
    3: "restricted",
    4: "sensitive",
}

# Top-level keys belonging to ``SourceConfig`` itself; everything else in a
# source dict is treated as custom ``settings``.
SOURCE_CORE_KEYS: frozenset[str] = frozenset(
    {
        "name",
        "type",
        "url",
        "quality_tier",
        "tos_classification",
        "fetch_depth",
        "requires_key",
        "requires_app_review",
        "app_review_ack",
        # Goal doc 2026-11-06 #2: source two-state model.  ``enabled`` was
        # historically a settings-dict parasite — invisible to the schema,
        # ``list_sources``, and config round-trips.  It is now a first-class
        # SourceConfig field; legacy yaml still parses unchanged.
        "enabled",
    }
)

# Allowed ``action`` values for hard and soft quality gates.
HARD_GATE_ACTIONS: frozenset[str] = frozenset({"block", "retry"})
SOFT_GATE_ACTIONS: frozenset[str] = frozenset({"retry", "flag", "skip", "archive"})

# Issue #1017: only these gates actually drive a retry chain in the pipeline
# (the ``retry_with_escalation`` call sites in ``quality.py``).  A gate that
# declares ``retries > 0`` outside this set is inert configuration — the
# validator warns instead of failing, so existing configs keep loading while
# no longer pretending the setting does something.
_RETRY_CAPABLE_GATES: frozenset[str] = frozenset({"G0", "G3", "G4"})

# ---------------------------------------------------------------------------
# Per-task LLM routing (config-driven, never a vendor/model code constant)
# ---------------------------------------------------------------------------
#
# Issue #195 (2026-09-03): judgment-model resolution is now config-first.
# The release pin (openai/deepseek-v4-flash) ships as the default value of
# ``llm.judgment_model`` in default_config.yaml — NOT as a code constant.
# A deployment whose gateway serves a different model edits that one YAML
# line; a deployment with NO configured model fails loudly at the first
# judgment attempt instead of guessing (the #127 ghost-model failure mode
# becomes structurally impossible: an unset model raises, it never resolves
# to a code constant that no deployment configured).
#
# History (why the pin keeps moving, recorded for the config reader):
#   2026-08-25  NVIDIA free-tier Llama Nemotron Super 49B — the prior bare
#               deepseek-v4-flash was unsupported on the Command Code
#               provider endpoint.
#   2026-09-01  openai/stealth/ox-alpha resolved to a GHOST model (issue
#               #127) — no config/base_url/key exists for it, so every
#               G4/G5/llm_judge call failed AuthenticationError and the
#               hard gate silently never judged.
#   2026-09-03  openai/deepseek-v4-flash moved from code constant to the
#               default_config.yaml ``llm.judgment_model`` shipped default
#               (#195).

# Task names whose model ALWAYS resolves to the effective judgment model
# (``llm.judgment_model`` → ``llm.model`` → hard error), regardless of any
# ``llm.tasks[<name>].model`` runtime drift.
JUDGMENT_TASKS: frozenset[str] = frozenset({"g4_factual", "g5_translation", "llm_judge"})


class JudgmentModelNotConfiguredError(RuntimeError):
    """Raised when a judgment task (G4/G5/llm_judge) needs an LLM model but
    the deployment configured none.

    Issue #195: judgment resolution is ``llm.judgment_model`` →
    ``llm.model`` → this error.  A judgment gate must NEVER silently fall
    back to a guessed model (the #127 ghost-model failure mode) — an
    unconfigured deployment fails loudly with an actionable message.
    """


class ConfigNotFoundError(FileNotFoundError):
    """Raised when a project config file is missing.

    Issue #364: a missing config is an expected, actionable state — not an
    internal failure.  Subclassing :class:`FileNotFoundError` keeps every
    existing ``except FileNotFoundError`` caller working while allowing MCP
    error classification to surface ``CONFIG_NOT_FOUND`` instead of the
    generic ``INTERNAL_ERROR``.
    """


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclass
class ProjectConfig:
    name: str = ""
    project_name: str = ""
    created_at: str = ""


@dataclass
class LLMConfig:
    provider: str = ""
    model: str = ""
    api_key: str = ""
    base_url: str = ""
    json_mode: bool = False
    reasoning_model: bool = False
    # Seconds per litellm call; overrides litellm's 600s default (config.yaml ``llm.timeout``).
    timeout: float = DEFAULT_LLM_TIMEOUT
    # Tokens per litellm call; ``None`` keeps the historical 2000 default.
    # Task-level overrides land here via :func:`_resolve_task_llm_config`.
    max_tokens: int | None = None
    fallback: list[LLMConfig] = field(default_factory=list)
    tasks: dict[str, LLMTaskConfig] = field(default_factory=dict)
    # Deployment override for the judgment model (G4/G5/llm_judge).  When
    # set via ``llm.judgment_model`` in config.yaml, judgment tasks resolve
    # to this value; when empty they fall through to ``llm.model`` (the
    # deployment's own working model) and raise
    # :class:`JudgmentModelNotConfiguredError` when that is unset too (issue
    # #195 — never guess a code-constant model).  ``llm.tasks[<judgment>].model``
    # is NEVER honored (drift guardrail — see :func:`_resolve_task_llm_config`).
    judgment_model: str = ""
    # BYOM engine selector (#1310/#1325): ``agent`` (default, external harness
    # answers via plan/answers files) or ``llm`` (live provider, needs [llm]).
    engine: str = "agent"

    def resolve_model(self, default_provider: str | None = None) -> str:
        """Return the fully-qualified model string for LiteLLM.

        ``model`` may already carry a provider prefix (e.g.
        ``openai/deepseek-v4-flash``) or be a bare model name (e.g.
        ``gpt-4``).  When bare, the provider is prepended.  This avoids
        double-prefixing (``openai/openai/...``) when callers configure a
        prefixed model while also passing ``provider``.

        *default_provider* supplies the provider prefix when ``self.provider``
        is empty — used by callers that inherit a provider from elsewhere
        (e.g. an empty-provider fallback entry inheriting the primary
        provider).  When omitted the historical ``'openrouter'`` fallback is
        kept, so the no-argument call is fully backward compatible.
        """
        model = self.model or ""
        if "/" in model or not model:
            return model
        provider = self.provider or default_provider or "openrouter"
        return f"{provider}/{model}"


@dataclass
class LLMTaskConfig:
    """Per-task LLM model override.

    Attributes match :class:`LLMConfig` fields that make sense to
    override per-task (model, provider, max_tokens).  An empty string
    means "inherit from the base LLMConfig".
    """

    model: str = ""
    provider: str = ""
    max_tokens: int = 0


@dataclass
class SourceConfig:
    name: str = ""
    type: str = "api"
    url: str = ""
    quality_tier: int = 1
    tos_classification: str = "open"
    fetch_depth: str = "abstract"
    requires_key: bool = False
    # 平台是否要求「应用/接口审核通过」才可正当采集（如 B 站反爬 + 需应用审核）。
    # 以前只在 bilibili handler 上有个 staticmethod、yaml 里也写了，但**没有任何消费者**；
    # 且 yaml 那个键会掉进 settings 无人读 —— 等于死声明。现提升为一等字段 + 有强制点。
    requires_app_review: bool = False
    # 显式确认：已就该源完成应用/接口审核（或已确认可正当使用）。
    # 只有它为 True（或环境变量 AUTOINFO_APP_REVIEW_ACK=1）时，该源才允许采集。
    app_review_ack: bool = False
    # Goal doc 2026-11-06 #2: 显式停用是一等状态（MCP enable_source /
    # disable_source 维护，写审计）。False = 显式停用，采集层直接排除；
    # 历史 yaml 里寄生在 settings 的 enabled 键在解析时提升到本字段。
    enabled: bool = True
    settings: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Auto-map ``tos_classification`` from ``quality_tier`` when not explicitly set.

        The heuristic: if the current value is ``"open"`` (the dataclass default)
        but the tier maps to something different, the caller did not provide an
        explicit value, so we derive from the tier.

        ``requires_key`` is also coerced to a bool so string YAML values such as
        ``"true"`` / ``"false"`` never leak through as truthy strings.
        ``requires_app_review`` / ``app_review_ack`` get the same coercion —
        a YAML ``"false"`` must not read as truthy and silently open the gate.
        """
        mapped = TIER_TOS_MAP.get(self.quality_tier, "open")
        if self.tos_classification == "open" and mapped != "open":
            self.tos_classification = mapped
        self.requires_key = _as_bool(self.requires_key)
        self.requires_app_review = _as_bool(self.requires_app_review)
        self.app_review_ack = _as_bool(self.app_review_ack)
        self.enabled = _as_bool(self.enabled)


@dataclass
class TopicConfig:
    name: str = ""
    keywords: list[str] = field(default_factory=list)
    group: str = ""
    relevance_threshold: int = 30


# ---------------------------------------------------------------------------
# Domain freshness defaults — single source of truth (issue #366)
# ---------------------------------------------------------------------------
#
# The domain -> default-TTL mapping used to live only in
# ``DomainConfig.__post_init__``, so consumers without a config file fell back
# to a hardcoded ``ttl_days = 90`` and judged the SAME domain stale
# differently depending on whether a project config was present.  These
# module-level constants are the one place the mapping lives; every consumer
# resolves through :func:`resolve_domain_freshness`.

DEFAULT_TTL_DAYS = _DEFAULT_TTL_DAYS
DEFAULT_FRESHNESS_THRESHOLD = 0.5
DOMAIN_DEFAULT_TTL_DAYS: dict[str, int] = {
    "medical-research": 180,
    "ai-commercial": 30,
    "financial-intelligence": 7,
    "tech-ai-developer": 90,
    "language-learning": 365,
}


def extract_field_name(entry: object) -> str:
    """Return the field name for a plain-str or rich-dict ``extract_fields`` entry.

    ``extract_fields`` is declared as ``list[str]`` but real domain configs
    (e.g. the bundled ``online-video`` demo) use a rich format where each entry
    is a mapping such as ``{"name": ..., "type": ..., "description": ...}``.
    Consumers that only need the name must resolve it here so a dict entry never
    reaches a hash lookup or ``str.join`` (issue #979).

    Returns ``""`` when no name can be resolved; callers skip empty names.
    """
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict):
        name = entry.get("name")
        return name if isinstance(name, str) else ""
    name = getattr(entry, "name", None)
    return name if isinstance(name, str) else ""


def normalize_extract_fields(
    entries: object,
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    """Split raw ``extract_fields`` entries into names + rich specs (#979).

    Domain YAML may declare ``extract_fields`` in two shapes:

    * plain strings — ``extract_fields: [title, author]``;
    * rich mappings — ``extract_fields: [{name: title, type: string,
      description: ..., required: true}]`` (the bundled ``online-video`` demo
      uses this form).

    ``DomainConfig.extract_fields`` stays ``list[str]`` because every consumer
    (``llm.extract(item, schema: list[str])``, ``str.join``, hash lookups)
    depends on names only.  This normalizer enforces that invariant once, at
    construction time, and returns the rich metadata separately so display and
    documentation surfaces (``get_domain_schema``, ``domain show``) can still
    show ``type`` / ``description`` / ``required``.

    Unknown entry types are skipped with a warning rather than raising, so a
    malformed config stays loadable (backward compatibility).
    """
    names: list[str] = []
    specs: dict[str, dict[str, Any]] = {}
    if isinstance(entries, str) or not isinstance(entries, (list, tuple)):
        if entries:
            logger.warning(
                "Ignoring extract_fields: expected a list, got %s", type(entries).__name__
            )
        return names, specs
    for entry in entries:
        if isinstance(entry, str):
            if entry:
                names.append(entry)
            continue
        if isinstance(entry, dict):
            name = entry.get("name")
            if not isinstance(name, str) or not name:
                logger.warning("Ignoring extract_fields entry without a usable name: %r", entry)
                continue
            names.append(name)
            specs[name] = {k: v for k, v in entry.items() if k != "name"}
            continue
        logger.warning(
            "Ignoring extract_fields entry of unsupported type %s: %r",
            type(entry).__name__,
            entry,
        )
    return names, specs


@dataclass
class DomainConfig:
    name: str = ""
    description: str = ""
    active: bool = True
    sources: list[SourceConfig] = field(default_factory=list)
    topics: list[TopicConfig] = field(default_factory=list)
    extract_fields: list[str] = field(default_factory=list)
    #: Rich metadata for ``extract_fields`` entries declared in the mapping form,
    #: keyed by field name and holding the entry minus ``name`` (``type``,
    #: ``description``, ``required``, ...).  Display / documentation only — it is
    #: never fed to the LLM prompt (``llm.extract`` takes names, not specs) (#979).
    extract_field_specs: dict[str, dict[str, Any]] = field(default_factory=dict)
    search_mode: str = "keyword"  # keyword | hybrid
    webhook_urls: list[str] = field(default_factory=list)
    quality_gates: dict[str, QualityGateConfig] = field(default_factory=dict)
    delivery_gates: dict[str, DeliveryGateConfig] = field(default_factory=dict)
    ttl_days: int | None = None  # None = unset; __post_init__ resolves the default (#425)
    freshness_threshold: float = 0.5
    # Default output language (issue #317): when a product is generated for
    # this domain without an explicit ``language`` param, entries are filtered
    # to this language so mixed-language domains (e.g. ai-commercial) come out
    # single-language.  Empty (default) preserves legacy no-filter behavior.
    default_language: str = ""
    # Gloss/learner language (issue #162): for language-learning domains, the
    # language used for vocabulary/gloss translations in tutorials (the
    # learner's native language).  Empty defaults to English.
    gloss_language: str = ""
    # Product relevance floor (issue #166): entries whose stored
    # relevance_score is below this threshold are excluded from PRODUCT
    # aggregation (digest/report/tutorial/presentation + cross-domain),
    # catching off-topic items that pass the substring exclude_keywords
    # blacklist.  0 (default) = disabled (no behavior change).  Entries
    # without a stored relevance_score pass (fail-open).
    min_product_relevance: int = 0
    # Keyword auto-discovery (#179): defaults keep pre-#179 behavior.
    auto_keyword_discovery: bool = True
    max_auto_keywords: int = 100
    auto_keyword_min_length: int = 2
    # Cross-domain noise filter (#319): per-domain blacklist of keywords whose
    # presence in an entry's title/summary/tags excludes it from product
    # generation (digest/report) BEFORE LLM synthesis.  Empty by default —
    # no behavior change for domains that don't declare it.
    exclude_keywords: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Resolve an unset TTL to the domain default, else the global default (#425).

        The sentinel is None, not the value 90: a value-based sentinel cannot
        distinguish "unset" from "explicitly configured as 90", and silently
        overwrote the latter with the domain default.
        """
        if self.ttl_days is None:
            self.ttl_days = DOMAIN_DEFAULT_TTL_DAYS.get(self.name, DEFAULT_TTL_DAYS)
        # Enforce the ``list[str]`` invariant here rather than at each
        # construction site: config loading, ``domain import`` and programmatic
        # callers all funnel through this dataclass (#979).
        names, discovered_specs = normalize_extract_fields(self.extract_fields)
        self.extract_fields = names
        if discovered_specs:
            merged = dict(discovered_specs)
            merged.update(self.extract_field_specs)
            self.extract_field_specs = merged


@dataclass
class CEFRConfig:
    """CEFR (Common European Framework of Reference) classification settings."""

    enabled: bool = False
    languages: list[str] = field(default_factory=lambda: ["en", "zh", "ja"])
    model: str = ""


@dataclass
class EmailConfig:
    """Email notification / collection settings."""

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""
    from_addr: str = ""
    to_addrs: list[str] = field(default_factory=list)
    enabled: bool = False


@dataclass
class QualityGateConfig:
    """Configuration for a single quality gate (G0-G5 or custom).

    Attributes match the YAML schema in ``founder-expectations.md`` §4.4.

    A domain may also configure the ``CurationGate`` entry (promotion
    admission): ``threshold`` is the shared G1/G3 bar (default 30) and
    ``enabled`` toggles the G4 factual re-check (default ``True``).  When
    the entry is absent, those defaults apply (see ``autoinfo.promotion``).
    """

    name: str = ""
    category: str = "soft"  # "hard" | "soft"
    #: Number of EXTRA attempts after the first one.  Total attempts =
    #: ``1 + max(retries, 0)`` — so ``0`` means a single attempt and ``3``
    #: means four.  This is the unified semantics enforced by
    #: :func:`autoinfo.quality.retry_with_escalation` (issue #583).
    retries: int = 0
    retry_models: list[str] = field(default_factory=list)
    action: str = "flag"  # hard: block | retry; soft: retry | flag | skip | archive
    threshold: float | None = None
    window_days: int = 0  # G2 dedup time window (0 = no window limit)
    source_score_map: dict[int, float] = field(default_factory=dict)
    # Optional G1 tier→score override. When non-empty, replaces the module-level
    # SOURCE_TIER_SCORE_MAP for this gate. Example: {1: 95, 2: 75, 3: 55, 4: 25}.
    enabled: bool = True


@dataclass
class DeliveryGateConfig:
    """Configuration for a delivery gate (D1-D3).

    Checked at product output time for PROCESSED products.
    """

    name: str = ""
    enabled: bool = True
    action_on_failure: str = "block"  # block | fallback | flag


@dataclass
class LLMRateConfig:
    """Per-model LLM token pricing."""

    input_per_1k: float = 0.0
    output_per_1k: float = 0.0


@dataclass
class ApiCallRateConfig:
    """Per-source-type API call pricing."""

    per_call: float = 0.0


@dataclass
class StorageRateConfig:
    """Storage pricing — per item + per MB."""

    per_item: float = 0.0
    per_mb: float = 0.0


@dataclass
class CostRatesConfig:
    """Cost rate configuration for LLM tokens, API calls, and storage.

    Used by :class:`autoinfo.cost.CostMeter` to compute estimated costs.
    """

    llm: dict[str, LLMRateConfig] = field(default_factory=dict)
    api_calls: dict[str, ApiCallRateConfig] = field(default_factory=dict)
    storage: StorageRateConfig = field(default_factory=StorageRateConfig)

    @classmethod
    def defaults(cls) -> CostRatesConfig:
        """Return a :class:`CostRatesConfig` with sensible default rates."""
        return cls(
            llm={
                "deepseek/deepseek-chat": LLMRateConfig(
                    input_per_1k=0.00015, output_per_1k=0.00060
                ),
                "gpt-4o-mini": LLMRateConfig(input_per_1k=0.00015, output_per_1k=0.00060),
            },
            api_calls={
                "pubmed": ApiCallRateConfig(per_call=0.005),
                "rss": ApiCallRateConfig(per_call=0.001),
                "web": ApiCallRateConfig(per_call=0.002),
            },
            storage=StorageRateConfig(per_item=0.001, per_mb=0.01),
        )


@dataclass
class CostAlertsConfig:
    """Budget alert thresholds and auto-remediation configuration.

    Attributes
    ----------
    budget_thresholds:
        Percentage thresholds (0-100+) at which budget alerts fire.
        Defaults to ``[50.0, 75.0, 90.0, 100.0]``.
    auto_remediation_enabled:
        Whether auto-remediation is active (V2 — not implemented).
    alert_webhook:
        Optional webhook URL for budget alert notifications.
    """

    budget_thresholds: list[float] = field(default_factory=lambda: [50.0, 75.0, 90.0, 100.0])
    auto_remediation_enabled: bool = False
    alert_webhook: str = ""


def parse_cors_origins(raw: Any) -> tuple[str, ...]:
    """Parse ``rest_api.cors_origins`` — a YAML list or a comma-separated string.

    Whitespace-only entries are dropped; an unset/empty value yields ``()``,
    which the serve path treats as "deny all cross-origin requests".
    """
    if not raw:
        return ()
    if isinstance(raw, str):
        raw = raw.split(",")
    return tuple(str(origin).strip() for origin in raw if str(origin).strip())


@dataclass
class RestAPIConfig:
    """REST API server settings."""

    enabled: bool = True
    port: int = 8741
    host: str = "127.0.0.1"
    #: Browser origins allowed to call the API cross-origin.  Empty denies all
    #: cross-origin requests.  A loopback bind keeps allow-all regardless (the
    #: ADR-0012 trust boundary is the OS process plus loopback HTTP); a
    #: non-loopback bind never serves ``*`` — it serves exactly this list.
    cors_origins: tuple[str, ...] = ()


@dataclass
class FreeTierConfig:
    """Free-tier limits (todo 11 — aligned with storefront _PRODUCT_PRICING)."""

    max_domains: int = 1
    max_products: int = 1
    frequency: str = "weekly"
    allow_custom: bool = False


@dataclass
class VectorSearchConfig:
    """Vector / hybrid search settings (FTS5 + embeddings)."""

    enabled: bool = False
    model: str = ""
    hybrid_weight_fts5: float = 0.7
    hybrid_weight_vector: float = 0.3


@dataclass
class CronConfig:
    """Scheduled task (cron) settings."""

    auto_install: bool = False
    install_path: str = ""


@dataclass
class MultiUserConfig:
    """Multi-user / multi-tenant settings."""

    enabled: bool = False
    default_user_id: str = "default"


@dataclass
class OutputConfig:
    """Output generation settings.

    Attributes
    ----------
    pdf_timeout:
        Maximum seconds to allow for a single weasyprint PDF render
        (default 120).  Large knowledge bases may exceed this on slow
        machines — raise it via ``output.pdf_timeout`` in config.yaml.
    source_tier_badge:
        When True (default), digest and report templates render a
        ``[curated]`` / ``[fresh]`` badge per entry based on its
        ``source_tier`` (03-Wiki vs 02-Draft).  Disable via
        ``output.source_tier_badge: false`` in config.yaml.
    ref_limit:
        Maximum number of KB references rendered in a digest/report
        (default 60, issue #11).  References are sorted by (has non-empty
        summary desc, ``relevance_score`` desc) and capped at this limit at
        the context-build site.  Override per call via the ``ref_limit``
        parameter on ``generate_report`` / ``generate_digest``.
    """

    pdf_timeout: float = DEFAULT_TIMEOUT_SECONDS
    source_tier_badge: bool = True
    ref_limit: int = 60


@dataclass
class CurrencyConfig:
    """Currency conversion settings.

    Attributes
    ----------
    rmb_usd_rate:
        The canonical RMB→USD exchange rate (7.0).  Used by ALL product
        synthesis prompt injection so every product converts an RMB-denominated
        amount with the SAME rate — change it once here, never per-product
        (issue #203).  ``0`` or negative disables the annotation.
    """

    rmb_usd_rate: float = 7.0


@dataclass
class TTSConfig:
    """Text-to-Speech engine settings.

    Attributes
    ----------
    engine:
        TTS engine to use. ``"local"`` (default, edge-tts, free and
        works where api.openai.com is unreachable — #210),
        ``"openai"`` for OpenAI TTS API,
        ``"whisper"`` for OpenAI Whisper model via TTS API,
        ``"azure"`` for Azure Speech Service (SSML over REST).
    local_voice:
        Voice for the local engine (edge-tts).  See
        https://github.com/rany2/edge-tts#voices-list
        for available voices.  Defaults to ``"en-US-JennyNeural"``.
    azure_voice:
        Voice for the Azure engine.  Defaults to
        ``"zh-CN-XiaoxiaoNeural"``; the SSML language is inferred from
        the voice prefix (e.g. ``zh-CN``).
    azure_region:
        Azure Speech region, e.g. ``"eastasia"``.  Defaults to the
        ``AZURE_SPEECH_REGION`` environment variable.  The subscription
        key is always read from ``AZURE_SPEECH_KEY`` (never stored here).
    """

    engine: str = "local"
    local_voice: str = "en-US-JennyNeural"
    azure_voice: str = "zh-CN-XiaoxiaoNeural"
    azure_region: str = field(default_factory=lambda: os.environ.get("AZURE_SPEECH_REGION", ""))


@dataclass
class Config:
    project: ProjectConfig = field(default_factory=ProjectConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    domains: list[DomainConfig] = field(default_factory=list)
    cefr: CEFRConfig = field(default_factory=CEFRConfig)
    email: EmailConfig = field(default_factory=EmailConfig)
    rest_api: RestAPIConfig = field(default_factory=RestAPIConfig)
    free_tier: FreeTierConfig = field(default_factory=FreeTierConfig)
    vector_search: VectorSearchConfig = field(default_factory=VectorSearchConfig)
    cron: CronConfig = field(default_factory=CronConfig)
    multi_user: MultiUserConfig = field(default_factory=MultiUserConfig)
    quality_gates: dict[str, QualityGateConfig] = field(default_factory=dict)
    delivery_gates: dict[str, DeliveryGateConfig] = field(default_factory=dict)
    cost_rates: CostRatesConfig = field(default_factory=CostRatesConfig)
    cost_alerts: CostAlertsConfig = field(default_factory=CostAlertsConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    currency: CurrencyConfig = field(default_factory=CurrencyConfig)


# ---------------------------------------------------------------------------
# Env var resolution
# ---------------------------------------------------------------------------

_ENV_VAR_PATTERN = re.compile(r"\$\{([^}]+)\}")


def _as_bool(value: Any) -> bool:
    """Coerce a YAML-ish value to a bool, tolerating strings.

    PyYAML already parses ``true``/``false`` as Python bools, but a value
    written as a quoted string (``"true"``) or an integer (``1``) would
    otherwise be truthy in surprising ways.
    """
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    if isinstance(value, (int, float)):
        return value != 0
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def _resolve_env_vars(value: str) -> str:
    """Replace ``${VAR_NAME}`` placeholders with environment variable values.

    #792: a reference to a variable that is NOT SET still resolves to ""
    (same rule as the primary key, #119/#166) but now says so at load time —
    the variable NAME is logged, never any value, so a silently-disabled
    fallback key (or any other silently-empty field) is visible in seconds
    instead of surfacing as a vendor's "api key not found" three hops later.
    """

    def _replace(match: re.Match[str]) -> str:
        name = match.group(1)
        resolved = os.environ.get(name, "")
        if not resolved:
            logger.warning(
                'config reference "${%s}" resolved to empty — variable not '
                "set (#792); if this is an LLM api_key, the affected entry "
                "cannot authenticate",
                name,
            )
        return resolved

    return _ENV_VAR_PATTERN.sub(_replace, value)


def _resolve_env_vars_recursively(obj: Any) -> Any:
    """Walk an object tree and resolve env vars in all string fields."""
    if isinstance(obj, str):
        return _resolve_env_vars(obj)
    if isinstance(obj, dict):
        return {k: _resolve_env_vars_recursively(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_resolve_env_vars_recursively(item) for item in obj]
    return obj


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

# Short quality-gate keys (used by the default config and older YAML files)
# mapped to the canonical long keys the pipeline looks up (e.g. process.py,
# quality.py).  ``G1-TosCompliance`` is already the long form and passes
# through unchanged.
_GATE_CONFIG_KEY_MAP: dict[str, str] = {
    "G0": "G0-SchemaIntegrity",
    "G1": "G1-SourceAuthority",
    "G1-TosCompliance": "G1-TosCompliance",
    "G2": "G2-Dedup",
    "G3": "G3-RelevanceScoring",
    "G4": "G4-SummaryFactual",
    "G5": "G5-TranslationAccuracy",
    "G7": "G7-EntityFactConsistency",
}


def _normalize_gate_config_keys(raw: dict[str, Any]) -> dict[str, Any]:
    """Map short quality-gate keys to their canonical long form.

    Accepts a dict whose keys are either short (``"G0"``) or long
    (``"G0-SchemaIntegrity"``) gate identifiers.  Short keys are rewritten to
    the long form the pipeline looks up; long keys pass through unchanged.
    When both forms appear for the same gate, the long key wins.
    """
    normalized: dict[str, Any] = {}
    for key, value in raw.items():
        normalized[_GATE_CONFIG_KEY_MAP.get(str(key), str(key))] = value
    return normalized


def load_config(path: Path | str) -> Config:
    """Parse *path* as YAML and return a :class:`Config` instance.

    Raises
    ------
    ConfigNotFoundError
        If *path* does not exist.  Subclass of :class:`FileNotFoundError`,
        so existing ``except FileNotFoundError`` callers are unaffected.
    yaml.YAMLError
        If the YAML is malformed.  The error message includes the file path
        and line number.
    """
    path = Path(path)

    if not path.exists():
        raise ConfigNotFoundError(f"Config file not found: {path}")

    raw: dict[str, Any]
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        line = f" (line {mark.line + 1})" if mark is not None else ""
        raise yaml.YAMLError(f"Invalid YAML in {path}{line}: {exc}") from exc

    raw = _resolve_env_vars_recursively(raw)
    return _dict_to_config(raw)


def _dict_to_config(raw: dict[str, Any]) -> Config:
    """Convert a nested dict (from YAML) into a :class:`Config` tree."""
    project_raw: dict[str, Any] = raw.get("project", {}) or {}
    llm_raw: dict[str, Any] = raw.get("llm", {}) or {}

    # --- Parse llm.fallback (list of LLMConfig) ---
    fallback_raw: list[dict[str, Any]] = llm_raw.get("fallback", []) or []
    fallback = [
        LLMConfig(
            provider=str(f.get("provider", "")),
            model=str(f.get("model", "")),
            api_key=str(f.get("api_key", "")),
            base_url=str(f.get("base_url", "")),
            json_mode=bool(f.get("json_mode", False)),
            reasoning_model=bool(f.get("reasoning_model", False)),
            timeout=float(f.get("timeout", DEFAULT_LLM_TIMEOUT)),
        )
        for f in fallback_raw
    ]

    # Issue #791: a model that already carries a provider prefix is used
    # as-is (the prefix is never prepended again at the call sites), so
    # this combination is legitimate but easy to get wrong by accident —
    # say so at load time instead of leaving it silent.
    _llm_provider = str(llm_raw.get("provider", ""))
    _llm_model = str(llm_raw.get("model", ""))
    if _llm_model and _llm_provider and "/" in _llm_model:
        logger.warning(
            "llm.model %r already carries a provider prefix while llm.provider=%r "
            "is also set; the prefixed model is used as-is, the provider is not "
            "prepended again (#791)",
            _llm_model,
            _llm_provider,
        )
    for _fb in fallback_raw:
        _fb_model = str(_fb.get("model", ""))
        _fb_provider = str(_fb.get("provider", "")) or _llm_provider
        if _fb_model and _fb_provider and "/" in _fb_model:
            logger.warning(
                "llm.fallback model %r already carries a provider prefix; it is "
                "used as-is, the provider is not prepended again (#791)",
                _fb_model,
            )

    # --- Parse llm.tasks (dict of LLMTaskConfig) ---
    tasks_raw: dict[str, Any] = llm_raw.get("tasks", {}) or {}
    tasks: dict[str, LLMTaskConfig] = {}
    for task_name, task_cfg_raw in tasks_raw.items():
        tc = task_cfg_raw or {}
        tasks[str(task_name)] = LLMTaskConfig(
            model=str(tc.get("model", "")),
            provider=str(tc.get("provider", "")),
            max_tokens=int(tc.get("max_tokens", 0)),
        )

    domains_raw: list[dict[str, Any]] = raw.get("domains", []) or []

    domains = []
    for d in domains_raw:
        sources_raw: list[dict[str, Any]] = d.get("sources", []) or []
        sources = []
        for s in sources_raw:
            tier = s.get("quality_tier", 1)
            tos = s.get("tos_classification")
            if not tos:
                tos = TIER_TOS_MAP.get(tier, "open")
            raw_settings = {k: v for k, v in s.items() if k not in SOURCE_CORE_KEYS}
            # Flatten YAML's nested 'settings' key into the top level
            inner = raw_settings.pop("settings", None)
            if isinstance(inner, dict):
                raw_settings.update(inner)
            sources.append(
                SourceConfig(
                    name=s.get("name", ""),
                    type=s.get("type", "api"),
                    url=s.get("url", ""),
                    quality_tier=tier,
                    tos_classification=tos,
                    fetch_depth=s.get("fetch_depth", "abstract"),
                    requires_key=s.get("requires_key", False),
                    requires_app_review=s.get("requires_app_review", False),
                    app_review_ack=s.get("app_review_ack", False),
                    enabled=s.get("enabled", True),
                    settings=raw_settings,
                )
            )
        topics_raw: list[dict[str, Any]] = d.get("topics", []) or []
        topics = [
            TopicConfig(
                name=t.get("name", ""),
                keywords=t.get("keywords", []),
                group=t.get("group", ""),
                relevance_threshold=int(t.get("relevance_threshold", 30)),
            )
            for t in topics_raw
        ]
        # --- Parse per-domain quality_gates ---
        domain_qg_raw: dict[str, Any] = _normalize_gate_config_keys(
            d.get("quality_gates", {}) or {}
        )
        domain_quality_gates: dict[str, QualityGateConfig] = {}
        for gate_name, gc_raw in domain_qg_raw.items():
            gc = gc_raw or {}
            domain_quality_gates[str(gate_name)] = QualityGateConfig(
                name=str(gate_name),
                category=str(gc.get("category", "soft")),
                retries=int(gc.get("retries", 0)),
                retry_models=list(gc.get("retry_models", [])),
                action=str(gc.get("action", "flag")),
                threshold=gc.get("threshold", None),
                window_days=int(gc.get("window_days", 0)),
                enabled=_as_bool(gc.get("enabled", True)),
            )
        # --- Parse per-domain delivery_gates ---
        domain_dg_raw: dict[str, Any] = d.get("delivery_gates", {}) or {}
        domain_delivery_gates: dict[str, DeliveryGateConfig] = {}
        for dg_name, dc_raw in domain_dg_raw.items():
            dc = dc_raw or {}
            domain_delivery_gates[str(dg_name)] = DeliveryGateConfig(
                name=str(dg_name),
                enabled=bool(dc.get("enabled", True)),
                action_on_failure=str(dc.get("action_on_failure", "block")),
            )
        domains.append(
            DomainConfig(
                name=d.get("name", ""),
                active=bool(d.get("active", True)),
                sources=sources,
                topics=topics,
                extract_fields=d.get("extract_fields", []),
                search_mode=str(d.get("search_mode", "keyword")),
                webhook_urls=list(d.get("webhook_urls", [])),
                quality_gates=domain_quality_gates,
                delivery_gates=domain_delivery_gates,
                auto_keyword_discovery=_as_bool(d.get("auto_keyword_discovery", True)),
                max_auto_keywords=int(d.get("max_auto_keywords", 100)),
                auto_keyword_min_length=int(d.get("auto_keyword_min_length", 2)),
                default_language=str(d.get("default_language", "")),
                gloss_language=str(d.get("gloss_language", "")),
                min_product_relevance=int(d.get("min_product_relevance", 0)),
                exclude_keywords=list(d.get("exclude_keywords", [])),
                ttl_days=(int(d["ttl_days"]) if d.get("ttl_days") is not None else None),
                freshness_threshold=float(
                    d.get("freshness_threshold", DEFAULT_FRESHNESS_THRESHOLD)
                ),
            )
        )

    # --- Parse v1.5 sections: quality_gates & delivery_gates ---
    quality_gates_raw: dict[str, Any] = _normalize_gate_config_keys(
        raw.get("quality_gates", {}) or {}
    )
    quality_gates: dict[str, QualityGateConfig] = {}
    for gate_name, gc_raw in quality_gates_raw.items():
        gc = gc_raw or {}
        quality_gates[str(gate_name)] = QualityGateConfig(
            name=str(gate_name),
            category=str(gc.get("category", "soft")),
            retries=int(gc.get("retries", 0)),
            retry_models=list(gc.get("retry_models", [])),
            action=str(gc.get("action", "flag")),
            threshold=gc.get("threshold", None),
            window_days=int(gc.get("window_days", 0)),
            enabled=_as_bool(gc.get("enabled", True)),
        )

    delivery_gates_raw: dict[str, Any] = raw.get("delivery_gates", {}) or {}
    delivery_gates: dict[str, DeliveryGateConfig] = {}
    for dg_name, dc_raw in delivery_gates_raw.items():
        dc = dc_raw or {}
        delivery_gates[str(dg_name)] = DeliveryGateConfig(
            name=str(dg_name),
            enabled=bool(dc.get("enabled", True)),
            action_on_failure=str(dc.get("action_on_failure", "block")),
        )

    # --- Parse cost_rates section ---
    cost_rates_raw: dict[str, Any] = raw.get("cost_rates", {}) or {}
    llm_rates_raw: dict[str, Any] = cost_rates_raw.get("llm", {}) or {}
    llm_rates: dict[str, LLMRateConfig] = {}
    for model_name, rate_cfg in llm_rates_raw.items():
        rc = rate_cfg or {}
        llm_rates[str(model_name)] = LLMRateConfig(
            input_per_1k=float(rc.get("input_per_1k", 0.0)),
            output_per_1k=float(rc.get("output_per_1k", 0.0)),
        )
    api_calls_raw: dict[str, Any] = cost_rates_raw.get("api_calls", {}) or {}
    api_call_rates: dict[str, ApiCallRateConfig] = {}
    for source_name, rate_cfg in api_calls_raw.items():
        rc = rate_cfg or {}
        api_call_rates[str(source_name)] = ApiCallRateConfig(
            per_call=float(rc.get("per_call", 0.0)),
        )
    storage_raw: dict[str, Any] = cost_rates_raw.get("storage", {}) or {}
    storage_rate = StorageRateConfig(
        per_item=float(storage_raw.get("per_item", 0.001)),
        per_mb=float(storage_raw.get("per_mb", 0.01)),
    )

    # --- Parse cost_alerts section ---
    cost_alerts_raw: dict[str, Any] = raw.get("cost_alerts", {}) or {}
    cost_alerts = CostAlertsConfig(
        budget_thresholds=list(cost_alerts_raw.get("budget_thresholds", [50.0, 75.0, 90.0, 100.0])),
        auto_remediation_enabled=bool(cost_alerts_raw.get("auto_remediation_enabled", False)),
        alert_webhook=str(cost_alerts_raw.get("alert_webhook", "")),
    )

    # --- Parse new v1.2 sections ---
    def _dict_or_empty(key: str) -> dict[str, Any]:
        return raw.get(key, {}) or {}

    cefr_raw = _dict_or_empty("cefr")
    email_raw = _dict_or_empty("email")
    rest_api_raw = _dict_or_empty("rest_api")
    free_tier_raw = _dict_or_empty("free_tier")
    vector_search_raw = _dict_or_empty("vector_search")
    cron_raw = _dict_or_empty("cron")
    multi_user_raw = _dict_or_empty("multi_user")
    tts_raw = _dict_or_empty("tts")
    output_raw = _dict_or_empty("output")
    currency_raw = _dict_or_empty("currency")

    return Config(
        project=ProjectConfig(
            name=str(project_raw.get("name", "")),
            project_name=str(project_raw.get("project_name", "")),
            created_at=str(project_raw.get("created_at", "")),
        ),
        llm=LLMConfig(
            provider=str(llm_raw.get("provider", "")),
            model=str(llm_raw.get("model", "")),
            api_key=str(llm_raw.get("api_key", "")),
            base_url=str(llm_raw.get("base_url", "")),
            json_mode=bool(llm_raw.get("json_mode", False)),
            reasoning_model=bool(llm_raw.get("reasoning_model", False)),
            timeout=float(llm_raw.get("timeout", DEFAULT_LLM_TIMEOUT)),
            max_tokens=int(llm_raw["max_tokens"]) if llm_raw.get("max_tokens") else None,
            fallback=fallback,
            tasks=tasks,
            judgment_model=str(llm_raw.get("judgment_model", "")),
            engine=str(llm_raw.get("engine", "agent") or "agent"),
        ),
        domains=domains,
        cefr=CEFRConfig(
            enabled=bool(cefr_raw.get("enabled", False)),
            languages=list(cefr_raw.get("languages", ["en", "zh", "ja"])),
            model=str(cefr_raw.get("model", "")),
        ),
        email=EmailConfig(
            smtp_host=str(email_raw.get("smtp_host", "")),
            smtp_port=int(email_raw.get("smtp_port", 587)),
            smtp_user=str(email_raw.get("smtp_user", "")),
            smtp_pass=str(email_raw.get("smtp_pass", "")),
            from_addr=str(email_raw.get("from_addr", "")),
            to_addrs=list(email_raw.get("to_addrs", [])),
            enabled=bool(email_raw.get("enabled", False)),
        ),
        rest_api=RestAPIConfig(
            enabled=bool(rest_api_raw.get("enabled", True)),
            port=int(rest_api_raw.get("port", 8741)),
            host=str(rest_api_raw.get("host", "127.0.0.1")),
            cors_origins=parse_cors_origins(rest_api_raw.get("cors_origins")),
        ),
        free_tier=FreeTierConfig(
            max_domains=int(free_tier_raw.get("max_domains", 1)),
            max_products=int(free_tier_raw.get("max_products", 1)),
            frequency=str(free_tier_raw.get("frequency", "weekly")),
            allow_custom=_as_bool(free_tier_raw.get("allow_custom", False)),
        ),
        vector_search=VectorSearchConfig(
            enabled=bool(vector_search_raw.get("enabled", False)),
            model=str(vector_search_raw.get("model", "")),
            hybrid_weight_fts5=float(vector_search_raw.get("hybrid_weight_fts5", 0.7)),
            hybrid_weight_vector=float(vector_search_raw.get("hybrid_weight_vector", 0.3)),
        ),
        cron=CronConfig(
            auto_install=bool(cron_raw.get("auto_install", False)),
            install_path=str(cron_raw.get("install_path", "")),
        ),
        multi_user=MultiUserConfig(
            enabled=bool(multi_user_raw.get("enabled", False)),
            default_user_id=str(multi_user_raw.get("default_user_id", "default")),
        ),
        quality_gates=quality_gates,
        delivery_gates=delivery_gates,
        cost_rates=CostRatesConfig(
            llm=llm_rates,
            api_calls=api_call_rates,
            storage=storage_rate,
        ),
        cost_alerts=cost_alerts,
        tts=TTSConfig(
            # Issue #210/#218: default must match TTSConfig.engine ("local").
            # The dataclass default alone is bypassed by this YAML parser.
            engine=str(tts_raw.get("engine", "local")),
            local_voice=str(tts_raw.get("local_voice", "en-US-JennyNeural")),
        ),
        output=OutputConfig(
            pdf_timeout=float(output_raw.get("pdf_timeout", DEFAULT_TIMEOUT_SECONDS)),
            source_tier_badge=_as_bool(output_raw.get("source_tier_badge", True)),
            ref_limit=int(output_raw.get("ref_limit", 60)),
        ),
        currency=CurrencyConfig(
            rmb_usd_rate=float(currency_raw.get("rmb_usd_rate", 7.0)),
        ),
    )


# ---------------------------------------------------------------------------
# Config path discovery
# ---------------------------------------------------------------------------


def get_config_path() -> Path | None:
    """Locate the configuration file.

    Checks (in order):
    1. ``$PWD/.autoinfo/config.yaml``
    2. ``~/.autoinfo/config.yaml``

    Returns ``None`` when neither file exists.
    """
    candidates = [
        Path.cwd() / ".autoinfo" / "config.yaml",
        Path.home() / ".autoinfo" / "config.yaml",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    return None


def resolve_domain_freshness(domain: str) -> tuple[int, float]:
    """Single source of truth for (ttl_days, freshness_threshold) of a domain.

    Reads the config file when present and the domain is configured; otherwise
    falls back to DOMAIN_DEFAULT_TTL_DAYS / DEFAULT_TTL_DAYS.  Never raises:
    a missing/unreadable config is the normal no-project case.
    """
    try:
        config_path = get_config_path()
        if config_path and config_path.is_file():
            cfg = load_config(config_path)
            for dc in cfg.domains:
                if dc.name == domain:
                    ttl_days = (
                        dc.ttl_days
                        if dc.ttl_days is not None
                        else DOMAIN_DEFAULT_TTL_DAYS.get(domain, DEFAULT_TTL_DAYS)
                    )
                    logger.debug(
                        "resolve_domain_freshness(%r): ttl_days=%d "
                        "freshness_threshold=%s from config %s",
                        domain,
                        ttl_days,
                        dc.freshness_threshold,
                        config_path,
                    )
                    return ttl_days, dc.freshness_threshold
    except Exception:
        pass
    ttl_days = DOMAIN_DEFAULT_TTL_DAYS.get(domain, DEFAULT_TTL_DAYS)
    logger.debug(
        "resolve_domain_freshness(%r): ttl_days=%d freshness_threshold=%s from defaults",
        domain,
        ttl_days,
        DEFAULT_FRESHNESS_THRESHOLD,
    )
    return ttl_days, DEFAULT_FRESHNESS_THRESHOLD


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def validate_config(config: Config) -> list[str]:
    """Validate *config* and return a list of error messages.

    Returns an empty list when the configuration is valid.
    """
    errors: list[str] = []

    if not config.project.name:
        errors.append("project.name is required")

    if not config.llm.provider:
        errors.append("llm.provider is required")
    if not config.llm.model:
        errors.append("llm.model is required")

    # --- Validate quality_gates (both global and per-domain) ---
    all_gate_confs: list[tuple[str, str, QualityGateConfig]] = [
        ("global", gn, gc) for gn, gc in config.quality_gates.items()
    ]
    for domain in config.domains:
        for gn, gc in domain.quality_gates.items():
            all_gate_confs.append((f"domain '{domain.name}'", gn, gc))

    for scope, gate_name, gc in all_gate_confs:
        if gc.category == "hard" and gc.action not in HARD_GATE_ACTIONS:
            errors.append(
                f"quality_gates.{gate_name} ({scope}): hard gate action must be "
                f"'block' or 'retry', got '{gc.action}'"
            )
        elif gc.category == "soft" and gc.action not in SOFT_GATE_ACTIONS:
            errors.append(
                f"quality_gates.{gate_name} ({scope}): soft gate action must be "
                f"'retry', 'flag', 'skip', or 'archive', got '{gc.action}'"
            )

        # Issue #1017: ``retries`` only means something on the gates that run a
        # retry chain (see ``_RETRY_CAPABLE_GATES``).  Accept either config key
        # form — short (``G5``) or canonical long (``G5-TranslationAccuracy``) —
        # and normalise to the short name for the comparison.
        short_gate = str(gate_name).split("-", 1)[0]
        if gc.retries > 0 and short_gate not in _RETRY_CAPABLE_GATES:
            logger.warning(
                "quality_gates.%s (%s): retries=%d is configured but %s has no "
                "retry chain — the setting will not take effect (retries are "
                "only honoured for %s)",
                gate_name,
                scope,
                gc.retries,
                short_gate,
                ", ".join(sorted(_RETRY_CAPABLE_GATES)),
            )

    active_domains = [d for d in config.domains if d.active]
    if not active_domains:
        errors.append("at least one domain must be active")

    for domain in active_domains:
        if not domain.name:
            errors.append("active domain missing name")
        if not domain.sources:
            errors.append(
                f"active domain '{domain.name or '(unnamed)'}' must have at least one source"
            )
        if domain.search_mode not in ("keyword", "hybrid"):
            errors.append(
                f"domain '{domain.name}'.search_mode must be 'keyword' or 'hybrid', "
                f"got '{domain.search_mode}'"
            )

    return errors


# Issue #170: the default quality-gate template (with LLM retries on the
# hard/judgment gates) must apply when a project config declares no
# quality_gates at all — otherwise G3 falls back to lexical scoring and
# systematically rejects multilingual/weak-keyword-hit content.  Mirrors the
# quality_gates block create_default_config writes for `init`.
def _default_quality_gates_template() -> dict[str, dict[str, Any]]:
    g2_window_days = int(load_rule("AI-H3-1")["params"]["window_days"])
    return {
        # Issue #583 / #565: G0 is deterministic — one attempt, no retry.
        "G0": {"category": "hard", "retries": 0, "action": "block"},
        "G1": {"category": "soft", "action": "flag"},
        "G1-TosCompliance": {"category": "soft", "action": "flag"},
        "G2": {"category": "soft", "action": "flag", "window_days": g2_window_days},
        "G3": {"category": "soft", "retries": 2, "action": "archive", "threshold": 30},
        # Issue #1018: retry escalation follows the deployment's own
        # ``llm.fallback`` chain (resolved at check time), never a vendor list
        # baked into this template.
        "G4": {
            "category": "hard",
            "retries": 3,
            "action": "block",
        },
        "G5": {"category": "soft", "action": "flag"},
        "G7": {"category": "soft", "action": "flag"},
    }


_DEFAULT_QUALITY_GATES: Final[dict[str, dict[str, Any]]] = _default_quality_gates_template()


def default_quality_gates() -> dict[str, QualityGateConfig]:
    """Return the default quality gates parsed into QualityGateConfig objects.

    Keys are the canonical long form the pipeline looks up (G3-RelevanceScoring
    etc., via :data:`_GATE_CONFIG_KEY_MAP`).  Used as the fallback when a
    project config declares no ``quality_gates`` (issue #170), so G3 (and the
    hard gates) keep LLM retries instead of silently degrading to lexical
    scoring.
    """
    gates: dict[str, QualityGateConfig] = {}
    for gate_name, gc_raw in _default_quality_gates_template().items():
        gc = gc_raw or {}
        long_name = _GATE_CONFIG_KEY_MAP.get(gate_name, gate_name)
        gates[long_name] = QualityGateConfig(
            name=long_name,
            category=str(gc.get("category", "soft")),
            retries=int(gc.get("retries", 0)),
            retry_models=list(gc.get("retry_models", [])),
            action=str(gc.get("action", "flag")),
            threshold=gc.get("threshold", None),
            window_days=int(gc.get("window_days", 0)),
            enabled=_as_bool(gc.get("enabled", True)),
        )
    return gates


def create_default_config(domain: str) -> dict[str, Any]:
    """Generate a minimal default configuration for *domain*.

    The returned dict is suitable for writing to ``.autoinfo/config.yaml``.
    Includes default quality gates (G0-G5) and delivery gates (D1-D3).
    """
    return {
        "project": {
            "name": f"autoinfo-{domain}",
            "created_at": "",
        },
        "llm": {
            "provider": DEFAULT_PROVIDER,
            "model": _DEFAULT_MODEL,
            "api_key": "${AUTOINFO_LLM_API_KEY}",
        },
        "domains": [
            {
                "name": domain,
                "active": True,
                "sources": [],
                "topics": [],
            }
        ],
        "quality_gates": _default_quality_gates_template(),
        "delivery_gates": {
            "D1": {"enabled": True, "action_on_failure": "block"},
            "D2": {"enabled": True, "action_on_failure": "fallback"},
            "D3": {"enabled": True, "action_on_failure": "flag"},
        },
        "cost_alerts": {
            "budget_thresholds": [50.0, 75.0, 90.0, 100.0],
            "auto_remediation_enabled": False,
            "alert_webhook": "",
        },
    }


# ---------------------------------------------------------------------------
# Configuration write-back
# ---------------------------------------------------------------------------


def config_to_dict(config: Config) -> dict[str, Any]:
    """Serialize a ``Config`` dataclass tree to a plain nested dict.

    The returned dict is suitable for writing back to a YAML file via
    ``yaml.dump``.  Domain ``search_mode`` and ``extract_fields`` are
    omitted when they carry default / empty values so that the YAML
    stays clean.
    """
    raw: dict[str, Any] = {
        "project": {
            "name": config.project.name,
            "created_at": config.project.created_at,
        },
        "llm": {
            "provider": config.llm.provider,
            "model": config.llm.model,
            "api_key": config.llm.api_key,
            "base_url": config.llm.base_url,
            "json_mode": config.llm.json_mode,
            "reasoning_model": config.llm.reasoning_model,
            "timeout": config.llm.timeout,
            "fallback": [
                {
                    "provider": f.provider,
                    "model": f.model,
                    "base_url": f.base_url,
                    "api_key": f.api_key,
                    "json_mode": f.json_mode,
                    "reasoning_model": f.reasoning_model,
                    "timeout": f.timeout,
                }
                for f in config.llm.fallback
            ],
        },
        "domains": [],
    }
    if config.llm.judgment_model:
        raw["llm"]["judgment_model"] = config.llm.judgment_model
    if config.llm.engine and config.llm.engine != "agent":
        raw["llm"]["engine"] = config.llm.engine
    # Only include project_name when non-empty (backward compat)
    if config.project.project_name:
        raw["project"]["project_name"] = config.project.project_name
    # Only include max_tokens when set (None keeps the 2000 default)
    if config.llm.max_tokens is not None:
        raw["llm"]["max_tokens"] = config.llm.max_tokens
    # Serialize llm.tasks
    if config.llm.tasks:
        raw["llm"]["tasks"] = {}
        for task_name, tc in config.llm.tasks.items():
            raw["llm"]["tasks"][task_name] = {
                k: v
                for k, v in {
                    "model": tc.model,
                    "provider": tc.provider,
                    "max_tokens": tc.max_tokens,
                }.items()
                if v
            }

    # Serialize v1.2 config sections
    raw["cefr"] = {
        "enabled": config.cefr.enabled,
        "languages": config.cefr.languages,
        "model": config.cefr.model,
    }
    raw["email"] = {
        "smtp_host": config.email.smtp_host,
        "smtp_port": config.email.smtp_port,
        "smtp_user": config.email.smtp_user,
        "smtp_pass": config.email.smtp_pass,
        "from_addr": config.email.from_addr,
        "to_addrs": config.email.to_addrs,
        "enabled": config.email.enabled,
    }
    raw["rest_api"] = {
        "enabled": config.rest_api.enabled,
        "port": config.rest_api.port,
        "host": config.rest_api.host,
        "cors_origins": list(config.rest_api.cors_origins),
    }
    raw["free_tier"] = {
        "max_domains": config.free_tier.max_domains,
        "max_products": config.free_tier.max_products,
        "frequency": config.free_tier.frequency,
        "allow_custom": config.free_tier.allow_custom,
    }
    raw["vector_search"] = {
        "enabled": config.vector_search.enabled,
        "model": config.vector_search.model,
        "hybrid_weight_fts5": config.vector_search.hybrid_weight_fts5,
        "hybrid_weight_vector": config.vector_search.hybrid_weight_vector,
    }
    raw["cron"] = {
        "auto_install": config.cron.auto_install,
        "install_path": config.cron.install_path,
    }
    raw["multi_user"] = {
        "enabled": config.multi_user.enabled,
        "default_user_id": config.multi_user.default_user_id,
    }
    raw["output"] = {
        "pdf_timeout": config.output.pdf_timeout,
        "source_tier_badge": config.output.source_tier_badge,
        "ref_limit": config.output.ref_limit,
    }
    # Issue #203: canonical RMB→USD rate — always serialized so a configured
    # rate round-trips (change once, used by every product synthesis).
    raw["currency"] = {
        "rmb_usd_rate": config.currency.rmb_usd_rate,
    }

    # --- Serialize cost_rates ---
    if config.cost_rates.llm or config.cost_rates.api_calls or config.cost_rates.storage:
        cost_rates_dict: dict[str, Any] = {}
        if config.cost_rates.llm:
            cost_rates_dict["llm"] = {
                model: {
                    "input_per_1k": rate.input_per_1k,
                    "output_per_1k": rate.output_per_1k,
                }
                for model, rate in config.cost_rates.llm.items()
            }
        if config.cost_rates.api_calls:
            cost_rates_dict["api_calls"] = {
                source: {"per_call": rate.per_call}
                for source, rate in config.cost_rates.api_calls.items()
            }
        cost_rates_dict["storage"] = {
            "per_item": config.cost_rates.storage.per_item,
            "per_mb": config.cost_rates.storage.per_mb,
        }
        raw["cost_rates"] = cost_rates_dict

    # --- Serialize cost_alerts ---
    ca = config.cost_alerts
    raw["cost_alerts"] = {
        "budget_thresholds": ca.budget_thresholds,
        "auto_remediation_enabled": ca.auto_remediation_enabled,
        "alert_webhook": ca.alert_webhook,
    }

    # --- Serialize v1.5 quality_gates & delivery_gates ---
    if config.quality_gates:
        raw["quality_gates"] = {}
        for gate_name, gc in config.quality_gates.items():
            entry: dict[str, Any] = {
                "category": gc.category,
                "retries": gc.retries,
                "action": gc.action,
            }
            if gc.retry_models:
                entry["retry_models"] = gc.retry_models
            if gc.threshold is not None:
                entry["threshold"] = gc.threshold
            if gc.window_days:
                entry["window_days"] = gc.window_days
            if not gc.enabled:
                entry["enabled"] = gc.enabled
            raw["quality_gates"][gate_name] = entry
    if config.delivery_gates:
        raw["delivery_gates"] = {}
        for dg_name, dc in config.delivery_gates.items():
            raw["delivery_gates"][dg_name] = {
                "enabled": dc.enabled,
                "action_on_failure": dc.action_on_failure,
            }

    for domain in config.domains:
        domain_dict: dict[str, Any] = {
            "name": domain.name,
            "active": domain.active,
            "sources": [
                {
                    "name": s.name,
                    "type": s.type,
                    "url": s.url,
                    "quality_tier": s.quality_tier,
                    "tos_classification": s.tos_classification,
                    **({"fetch_depth": s.fetch_depth} if s.fetch_depth != "abstract" else {}),
                    **({"requires_key": s.requires_key} if s.requires_key else {}),
                    # 声明「需平台应用审核」的源必须落盘 —— 否则 import/save 一转手
                    # 就丢，采集处的强制点看不到它（原缺陷：这个声明曾整体不存在）。
                    **(
                        {"requires_app_review": s.requires_app_review}
                        if s.requires_app_review
                        else {}
                    ),
                    # 显式确认也要落盘，否则用户没法按源打开闸门。
                    **({"app_review_ack": s.app_review_ack} if s.app_review_ack else {}),
                    # 显式停用必须落盘（goal doc 2026-11-06 #2）——否则
                    # import/save 一转手源就静默复活。默认启用不写（跟随
                    # requires_key 等「只落非默认值」的既有风格）。
                    **({"enabled": s.enabled} if not s.enabled else {}),
                    **s.settings,
                }
                for s in domain.sources
            ],
            "topics": [
                {
                    "name": t.name,
                    "keywords": t.keywords,
                    **({"group": t.group} if t.group else {}),
                    **(
                        {"relevance_threshold": t.relevance_threshold}
                        if t.relevance_threshold != 30
                        else {}
                    ),
                }
                for t in domain.topics
            ],
        }
        if domain.extract_fields:
            # Round-trip the declared shape: fields with rich specs are written
            # back as ``{name, ...spec}``; plain-string fields stay strings, so a
            # legacy config is byte-stable across load → save (#979).
            domain_dict["extract_fields"] = [
                {
                    "name": name,
                    # Specs never carry ``name`` on the load path; strip it here
                    # too so a programmatic caller cannot hijack the field name.
                    **{
                        k: v
                        for k, v in domain.extract_field_specs[name].items()
                        if k != "name"
                    },
                }
                if name in domain.extract_field_specs
                else name
                for name in domain.extract_fields
            ]
        if domain.search_mode != "keyword":
            domain_dict["search_mode"] = domain.search_mode
        if not domain.auto_keyword_discovery:
            domain_dict["auto_keyword_discovery"] = False
        if domain.max_auto_keywords != 100:
            domain_dict["max_auto_keywords"] = domain.max_auto_keywords
        if domain.auto_keyword_min_length != 2:
            domain_dict["auto_keyword_min_length"] = domain.auto_keyword_min_length
        if domain.default_language:
            domain_dict["default_language"] = domain.default_language
        if domain.exclude_keywords:
            domain_dict["exclude_keywords"] = domain.exclude_keywords
        if domain.webhook_urls:
            domain_dict["webhook_urls"] = domain.webhook_urls
        if domain.quality_gates:
            domain_qg_dict: dict[str, Any] = {}
            for gate_name, gc in domain.quality_gates.items():
                domain_qg_entry: dict[str, Any] = {
                    "category": gc.category,
                    "retries": gc.retries,
                    "action": gc.action,
                }
                if gc.retry_models:
                    domain_qg_entry["retry_models"] = gc.retry_models
                if gc.threshold is not None:
                    domain_qg_entry["threshold"] = gc.threshold
                if gc.window_days:
                    domain_qg_entry["window_days"] = gc.window_days
                if not gc.enabled:
                    domain_qg_entry["enabled"] = gc.enabled
                domain_qg_dict[gate_name] = domain_qg_entry
            domain_dict["quality_gates"] = domain_qg_dict
        if domain.delivery_gates:
            domain_dg_dict: dict[str, Any] = {}
            for dg_name, dc in domain.delivery_gates.items():
                domain_dg_dict[dg_name] = {
                    "enabled": dc.enabled,
                    "action_on_failure": dc.action_on_failure,
                }
            domain_dict["delivery_gates"] = domain_dg_dict
        raw["domains"].append(domain_dict)
    return raw


def save_config(config: Config, path: Path | str) -> None:
    """Write *config* to a YAML file at *path*.

    The parent directory is created if it does not exist.

    Issue #1069: writing a ``Config`` that carries no domains over a file that
    has them cut a 21-domain deployment down to an ``llm:`` stub, so
    ``autoinfo status`` failed with "No active domains configured". This
    function now refuses that write and leaves the file untouched; a caller
    that really wants to clear the domains must pass a config whose ``domains``
    is empty to a path that does not exist yet, or edit the file itself.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = config_to_dict(config)

    if not raw.get("domains") and path.is_file():
        try:
            with open(path, "r", encoding="utf-8") as fh:
                existing = yaml.safe_load(fh) or {}
        except (OSError, yaml.YAMLError):
            existing = {}
        if isinstance(existing, dict) and existing.get("domains"):
            raise ValueError(
                f"refusing to save {path}: the config on disk has "
                f"{len(existing['domains'])} domain(s) and the config being "
                "saved has none, so this write would delete them"
            )
    with open(path, "w", encoding="utf-8") as fh:
        yaml.dump(raw, fh, default_flow_style=False, sort_keys=False, allow_unicode=True)


# ---------------------------------------------------------------------------
# Effective LLM config resolution
# ---------------------------------------------------------------------------


def resolve_judgment_model(llm: LLMConfig, task_name: str = "") -> str:
    """Resolve the model a judgment task (G4/G5/llm_judge) must call.

    Issue #195: the judgment model is config-first, never a code constant.

    Priority:
    1. ``llm.judgment_model`` — the deployment override (the shipped default
       lives in ``default_config.yaml``, editable per deployment).
    2. ``llm.model`` (provider-qualified via :meth:`LLMConfig.resolve_model`)
       — the deployment's own working model.
    3. :class:`JudgmentModelNotConfiguredError` — raised when NEITHER is set, so
       an unconfigured deployment fails loudly at the judgment attempt
       instead of silently calling a guessed model (the #127 ghost-model
       failure mode).

    Returns the RAW model string (matching the historical contract of
    :func:`_resolve_task_llm_config`, which stores the model field verbatim
    and lets ``call_with_fallback``/``resolve_model`` qualify it at the
    boundary).  A bare ``judgment_model`` value is therefore preserved
    unqualified here, exactly as before.
    """
    if llm.judgment_model:
        return llm.judgment_model
    if llm.model:
        return llm.resolve_model()
    raise JudgmentModelNotConfiguredError(
        f"Judgment gate {task_name!r} needs an LLM model: set "
        "llm.judgment_model (or llm.model with a provider) in "
        ".autoinfo/config.yaml, or export AUTOINFO_LLM_API_KEY and run "
        "'autoinfo init' to generate a config."
    )


def resolve_model_or_empty(llm: LLMConfig) -> str:
    """Soft variant of :func:`resolve_llm_model` — return "" when unconfigured.

    For NON-judgment call sites where LLM-unavailable is a first-class soft
    fallback (e.g. G3 relevance's lexical scoring), not an error.  Returns
    the fully-qualified configured model, ``llm.judgment_model`` when set,
    or ``""`` when nothing is configured (never a hardcoded vendor default).
    """
    if llm.judgment_model:
        return llm.judgment_model
    return llm.resolve_model()


def resolve_llm_model(llm: LLMConfig) -> str:
    """Return the fully-qualified configured model, or raise if unset.

    The strict sibling of :meth:`LLMConfig.resolve_model` (which returns
    ``""`` when unset for backward compat).  Issue #195: call sites that
    previously fell back to a hardcoded ``deepseek/deepseek-chat`` /
    ``openrouter/deepseek/deepseek-chat`` default must route through this
    helper so an unconfigured deployment raises instead of silently calling
    an unsupported model.  ``llm.judgment_model`` is honored when set
    (judgment call sites prefer it).
    """
    if llm.judgment_model:
        return llm.judgment_model
    model = llm.resolve_model()
    if not model:
        raise JudgmentModelNotConfiguredError(
            "No LLM model configured: set llm.model (and provider) in "
            ".autoinfo/config.yaml, or export AUTOINFO_LLM_API_KEY and run "
            "'autoinfo init' to generate a config."
        )
    return model


def _resolve_task_llm_config(config: Config, task_name: str = "") -> LLMConfig:
    """Resolve effective :class:`LLMConfig` for *task_name* from an in-memory config.

    Priority (highest to lowest):
    1. Task-specific overrides from ``llm.tasks[task_name]``
    2. Base ``llm`` configuration

    Judgment task names (see :data:`JUDGMENT_TASKS`) are exempt from task
    overrides: their model ALWAYS resolves to the effective judgment model —
    ``llm.judgment_model`` when set, else ``llm.model`` (the deployment's
    own working model), else :class:`JudgmentModelNotConfiguredError` is raised
    (issue #195).  A drifted ``llm.tasks`` entry can never change what model
    judges content, and an unconfigured deployment never silently guesses.

    Returns a new ``LLMConfig`` with task-level fields merged on top of
    the base config.  Falls back to the base ``LLMConfig`` when
    *task_name* is empty or unknown.
    """
    base = config.llm
    if task_name in JUDGMENT_TASKS:
        # Judgment model (issue #195): deployment override
        # (``llm.judgment_model``) wins; else the deployment's own
        # ``llm.model`` (provider-qualified via resolve_model); else a loud
        # JudgmentModelNotConfiguredError — NEVER a code-constant guess (the #127
        # ghost-model failure mode).  ``llm.tasks[<task>].model`` is never
        # consulted (judgment calls must NOT move with per-task config).
        judgment_model = resolve_judgment_model(base, task_name)
        return LLMConfig(
            provider=base.provider,
            model=judgment_model,
            api_key=base.api_key,
            base_url=base.base_url,
            json_mode=base.json_mode,
            reasoning_model=base.reasoning_model,
            timeout=base.timeout,
            max_tokens=base.max_tokens,
            fallback=base.fallback,
            tasks=base.tasks,
            engine=base.engine,
        )
    if not task_name or task_name not in base.tasks:
        return base

    task_cfg = base.tasks[task_name]
    return LLMConfig(
        provider=task_cfg.provider if task_cfg.provider else base.provider,
        model=task_cfg.model if task_cfg.model else base.model,
        api_key=base.api_key,
        base_url=base.base_url,
        json_mode=base.json_mode,
        reasoning_model=base.reasoning_model,
        timeout=base.timeout,
        max_tokens=task_cfg.max_tokens or base.max_tokens,
        fallback=base.fallback,
        tasks=base.tasks,
        engine=base.engine,
    )


def get_effective_llm_config(task: str | None = None) -> dict[str, Any]:
    """Resolve the effective LLM configuration for a given *task*.

    When *task* is provided and matches a key in ``llm.tasks``, task-level
    fields (model, provider, max_tokens) override the base LLM config.
    Falls back to the base config otherwise.

    Parameters
    ----------
    task:
        Optional task name (e.g. ``"extraction"``, ``"summarization"``).

    Returns
    -------
    dict
        Keys: ``task``, ``provider``, ``model``, ``max_tokens``,
        ``api_key_configured``, ``fallback_chain``.

    Raises
    ------
    RuntimeError
        When no config file is found.
    """
    config_path = get_config_path()
    if config_path is None:
        raise RuntimeError("No configuration file found. Run 'autoinfo init' first.")

    config = load_config(config_path)
    base = config.llm

    if task and task in base.tasks:
        tc = base.tasks[task]
        provider = tc.provider if tc.provider else base.provider
        model = tc.model if tc.model else base.model
        max_tokens = tc.max_tokens
    else:
        provider = base.provider
        model = base.model
        max_tokens = 0

    fallback_chain = [{"provider": fb.provider, "model": fb.model} for fb in base.fallback]

    return {
        "task": task or "default",
        "provider": provider,
        "model": model,
        "max_tokens": max_tokens,
        "api_key_configured": str(bool(base.api_key or os.environ.get("AUTOINFO_LLM_API_KEY"))),
        "fallback_chain": fallback_chain,
    }


def expand_env_reference(value: str) -> str:
    """Expand a ``${ENV_VAR}`` reference from the environment.

    A literal value is returned unchanged.  An unset reference resolves to
    the empty string (matching the historical ``os.environ.get(name, "")``
    call sites — same rule as the primary key, #119/#166).
    """
    if value.startswith("${") and value.endswith("}"):
        return os.environ.get(value[2:-1], "")
    return value


def resolve_primary_api_key(api_key: str, config: Config) -> str:
    """Resolve the effective primary LLM API key (single source of truth).

    Precedence: explicit *api_key* argument → ``config.llm.api_key`` → a
    ``${ENV}`` wrapper expanded from the environment → the
    ``AUTOINFO_LLM_API_KEY`` environment variable when still empty.

    Shared with :func:`call_with_fallback` (llm.py) and
    :func:`llm_fallback_health` so the call path and the doctor report
    cannot drift.
    """
    resolved = api_key or config.llm.api_key or ""
    if resolved.startswith("${") and resolved.endswith("}"):
        # #792: same visibility rule as the fallback entries — an unset
        # variable must be loud, not a silent empty key.  Variable NAME only.
        resolved = expand_env_reference(resolved)
        if not resolved:
            logger.warning(
                "LLM primary api_key reference ${%s} resolved to empty — "
                "variable not set; the primary entry cannot authenticate "
                "(#792)",
                (api_key or config.llm.api_key)[2:-1],
            )
    else:
        resolved = expand_env_reference(resolved)
    if not resolved:
        resolved = os.environ.get("AUTOINFO_LLM_API_KEY", "")
    return resolved


def is_same_gateway(primary_base_url: str, fallback_base_url: str) -> bool:
    """Return True only when both endpoints are non-empty and equal.

    Whitespace and a single trailing ``/`` are ignored on both sides.  A
    fallback with no ``base_url`` resolves to its provider's default
    endpoint, which is never the primary's explicit endpoint — so it does
    not match.
    """
    primary = (primary_base_url or "").strip().rstrip("/")
    fallback = (fallback_base_url or "").strip().rstrip("/")
    return bool(primary) and bool(fallback) and primary == fallback


def resolve_fallback_api_key(
    *,
    fallback_api_key: str,
    fallback_base_url: str,
    primary_api_key: str,
    primary_base_url: str,
) -> tuple[str, str]:
    """Resolve a fallback entry's effective API key and machine-readable status.

    An explicit entry key (literal or ``${ENV}`` reference) is honored
    as-is and is NEVER overridden.  An empty entry key inherits
    *primary_api_key* **only** when the entry targets the same gateway as
    the primary — otherwise one vendor's key would be transmitted to a
    different vendor's gateway (director decision: same-gateway only).

    Returned status is one of: ``"explicit"``, ``"explicit_env"``,
    ``"explicit_env_unset"`` (an ``${ENV}`` reference whose variable is not
    set — the entry cannot authenticate; #792), ``"inherited_same_gateway"``,
    ``"no_primary_key"`` (same gateway but no primary key configured),
    ``"cross_endpoint_no_key"``.
    """
    if fallback_api_key.startswith("${") and fallback_api_key.endswith("}"):
        resolved = expand_env_reference(fallback_api_key)
        if not resolved:
            # #792: an unset variable used to degrade silently to an empty
            # key — the request went out anyway and the gateway answered
            # "api key not found", indistinguishable from a dead credential.
            # Say so, loudly, with the variable NAME only (never a value).
            logger.warning(
                "LLM fallback api_key reference ${%s} resolved to empty — "
                "variable not set; this fallback entry cannot authenticate "
                "(#792)",
                fallback_api_key[2:-1],
            )
            return "", "explicit_env_unset"
        return resolved, "explicit_env"
    if fallback_api_key:
        return fallback_api_key, "explicit"
    if is_same_gateway(primary_base_url, fallback_base_url):
        if primary_api_key:
            return primary_api_key, "inherited_same_gateway"
        return "", "no_primary_key"
    return "", "cross_endpoint_no_key"


def llm_fallback_health(config: Config) -> dict[str, Any]:
    """Derive the LLM fallback-chain health state from *config*.

    Returns
    -------
    dict
        Keys: ``configured`` (bool — a non-empty ``llm.fallback`` list),
        ``count`` (int), ``entries`` (list of per-fallback-entry dicts with
        ``model``/``provider``/``inherits_provider``/``inherits_key``/
        ``key_status``/``double_prefix``), and ``primary`` (dict with
        ``model``/``provider``/``reasoning_model``/``json_mode``).

        ``double_prefix`` is True when the entry's configured ``model``
        already starts with the provider prefix that ``call_with_fallback``
        will prepend (``<provider>/...``).  With an inherited provider that is
        the primary provider.  Such an entry is requested as e.g.
        ``openai/openai/openai/...`` — a configuration-level failure that
        this report must surface, not silently repair (issue #605).

        ``inherits_provider`` is True when the entry's ``provider`` is empty
        (``call_with_fallback`` resolves it to the primary provider);
        ``inherits_key`` is True **only** when the entry's ``api_key`` is
        empty AND the entry targets the same ``base_url`` as the primary —
        the same-gateway rule enforced by ``call_with_fallback``.  A
        cross-endpoint fallback never receives the primary key (one vendor's
        key must not reach another vendor's gateway), so it reports
        ``inherits_key`` False.  An explicit ``${ENV}`` reference on the
        entry is NOT inheritance.  ``key_status`` carries the
        machine-readable outcome: ``explicit`` / ``explicit_env`` /
        ``explicit_env_unset`` (#792) / ``inherited_same_gateway`` /
        ``no_primary_key`` / ``cross_endpoint_no_key``.

        ``verdict`` grades the chain from the entries' ``key_status``:
        ``green`` (every entry can obtain a non-empty key), ``amber`` (at
        least one entry cannot) and ``red`` (NO entry can).  "Usable" means
        the entry will actually authenticate, not merely that an ``api_key``
        line is present (#792).  A chain that is not configured is ``green``
        — there is nothing to grade.
    """
    llm = config.llm
    primary = {
        "model": llm.model,
        "provider": llm.provider,
        "reasoning_model": llm.reasoning_model,
        "json_mode": llm.json_mode,
    }
    primary_key = resolve_primary_api_key("", config)
    primary_base_url = llm.base_url or ""
    primary_provider = llm.provider or DEFAULT_PROVIDER
    entries = []
    for fb in llm.fallback:
        _, key_status = resolve_fallback_api_key(
            fallback_api_key=fb.api_key or "",
            fallback_base_url=fb.base_url or "",
            primary_api_key=primary_key,
            primary_base_url=primary_base_url,
        )
        # The provider call_with_fallback will prepend: the entry's own when
        # set, otherwise the inherited primary provider.  A model that already
        # carries that prefix produces a doubled id at request time (#605).
        effective_provider = fb.provider or primary_provider
        entries.append(
            {
                "model": fb.model,
                "provider": fb.provider,
                "inherits_provider": not bool(fb.provider),
                "inherits_key": key_status == "inherited_same_gateway",
                "key_status": key_status,
                "double_prefix": bool(fb.model and fb.model.startswith(f"{effective_provider}/")),
            }
        )
    usable_statuses = {"explicit", "explicit_env", "inherited_same_gateway"}
    verdict = "green"
    if entries:
        statuses = [str(e["key_status"]) for e in entries]
        if all(s not in usable_statuses for s in statuses):
            verdict = "red"
        elif any(s not in usable_statuses for s in statuses):
            verdict = "amber"
    return {
        "configured": bool(llm.fallback),
        "count": len(llm.fallback),
        "entries": entries,
        "primary": primary,
        "verdict": verdict,
    }


_PROBE_MESSAGES: list[dict[str, str]] = [{"role": "user", "content": "ping"}]
_PROBE_MAX_TOKENS = 8
_PROBE_ERROR_MAX_CHARS = 200


def _redact_secret(text: str, secret: str) -> str:
    """Remove *secret* from *text* so a probe error can never leak a key."""
    if secret and secret in text:
        return text.replace(secret, "***")
    return text


def _humanize_probe_error(exc: Exception) -> str:
    """Turn a probe failure into one readable sentence (issue #968).

    The raw exception text is kept as ``detail:`` context, but a network /
    auth class failure leads with a plain-language cause instead of dumping
    ``str(exc)`` at the operator.
    """
    text = str(exc) or exc.__class__.__name__
    lowered = text.lower()
    name = exc.__class__.__name__
    if "timed out" in lowered or "timeout" in lowered or "timeout" in name.lower():
        return (
            "request timed out — the endpoint did not respond within the "
            f"probe budget. detail: {name}: {text}"
        )
    for code, cause in (
        ("401",
         "authentication failed (HTTP 401) — the API key is missing, "
         "invalid, or was rejected"),
        ("403",
         "access denied (HTTP 403) — the key is valid but lacks permission "
         "for this model/endpoint"),
        ("404",
         "model or endpoint not found (HTTP 404) — check llm.model "
         "(incl. provider prefix) and llm.base_url"),
        ("429",
         "rate limited (HTTP 429) — the endpoint rejected the probe for "
         "quota reasons"),
    ):
        if code in text:
            return f"{cause}. detail: {name}: {text}"
    if any(
        token in lowered
        for token in (
            "connection refused",
            "connection reset",
            "connection error",
            "name or service not known",
            "failed to resolve",
            "network",
        )
    ):
        return (
            "network error — could not reach the endpoint "
            "(check llm.base_url and the machine's network). "
            f"detail: {name}: {text}"
        )
    return f"{name}: {text}"


def _probe_completion(
    *,
    model: str,
    provider: str,
    api_key: str,
    base_url: str,
    timeout: float,
    reasoning_model: bool,
    config: Config | None = None,
    fb: LLMConfig | None = None,
) -> Any:
    """Send exactly one real request through the SHARED LLM path (#605).

    Routes through :func:`autoinfo.llm.call_with_fallback` instead of calling
    litellm directly: the repo enforces a single completion call site
    (``tests/llm/test_shared_rate_limit.py``) so every request passes through
    the shared per-provider semaphore.  Probing therefore exercises the same
    code path — including provider-prefix resolution — as production traffic.
    """
    import dataclasses

    from autoinfo.llm import call_with_fallback

    if config is None:
        raise RuntimeError("probe requires a config to resolve the provider chain")

    entry_llm = dataclasses.replace(
        config.llm,
        provider=provider,
        # 传**已限定**的 id（provider/fb.model）：resolve_model 见到 "/" 会原样返回，
        # 与生产链一致；传裸 fb.model 会让 litellm 把厂商路径误当 provider。
        model=model,
        api_key=api_key,
        base_url=base_url or config.llm.base_url,
        reasoning_model=reasoning_model,
        fallback=[],
    )
    probe_config = dataclasses.replace(config, llm=entry_llm)
    return call_with_fallback(
        _PROBE_MESSAGES,
        config=probe_config,
        max_tokens=_PROBE_MAX_TOKENS,
        temperature=0.0,
        timeout=timeout,
    )


def probe_fallbacks(config: Config, timeout: float = 20) -> list[dict[str, Any]]:
    """Probe every configured fallback entry with one real LLM request.

    ``llm_fallback_health`` only reads configuration, so a chain that is
    configured correctly but unreachable still looks healthy (#605).  This
    function answers the other question: does the entry actually work?

    Each entry is requested once with a tiny prompt (``max_tokens=8``).  Every
    failure is captured per entry — never raised — so one broken fallback
    cannot hide the results of the others.  Error text is truncated and the
    entry's API key is redacted; keys are never returned or logged.

    Returns
    -------
    list[dict]
        One dict per entry, in configuration order, with ``index``,
        ``model`` (the effective provider-qualified id), ``ok`` (bool),
        ``status`` (``"ok"`` / ``"error"``), ``error`` (str or None) and
        ``latency_ms``.
    """
    llm = config.llm
    primary_provider = llm.provider or DEFAULT_PROVIDER
    primary_key = resolve_primary_api_key("", config)
    primary_base_url = llm.base_url or ""

    results: list[dict[str, Any]] = []
    for index, fb in enumerate(llm.fallback):
        provider = fb.provider or primary_provider
        model = f"{provider}/{fb.model or llm.model or _DEFAULT_MODEL}"
        base_url = fb.base_url or ""
        api_key, key_status = resolve_fallback_api_key(
            fallback_api_key=fb.api_key or "",
            fallback_base_url=base_url,
            primary_api_key=primary_key,
            primary_base_url=primary_base_url,
        )
        result: dict[str, Any] = {
            "index": index,
            "model": model,
            "ok": False,
            "status": "error",
            "error": None,
            "latency_ms": 0.0,
        }

        if not api_key:
            # A request without a key would silently borrow a process-level
            # env key or fail with a misleading auth error; report the real
            # configuration problem instead.
            result["error"] = (
                "no usable API key for this fallback "
                f"({key_status}); set an explicit api_key or ${{ENV}} reference"
            )
            results.append(result)
            continue

        started = time.monotonic()
        try:
            _probe_completion(
                model=model,
                provider=provider,
                api_key=api_key,
                base_url=base_url,
                timeout=timeout,
                reasoning_model=fb.reasoning_model,
                config=config,
                fb=fb,
            )
        except Exception as exc:
            message = _redact_secret(_humanize_probe_error(exc), api_key)
            result["error"] = message[:_PROBE_ERROR_MAX_CHARS]
        else:
            result["ok"] = True
            result["status"] = "ok"
        result["latency_ms"] = round((time.monotonic() - started) * 1000, 1)
        results.append(result)

    return results


def probe_primary_llm(config: Config, timeout: float = 20) -> dict[str, Any]:
    """Probe the **primary** LLM entry with one real minimal request (#968).

    ``--probe-llm`` used to walk only the fallback chain, so with an empty
    fallback list nothing was probed at all and the doctor exited 0 while
    the primary could not even authenticate.  This probes the primary
    configuration (``llm.provider`` / ``model`` / ``api_key`` /
    ``base_url``) through the same shared completion path as
    :func:`probe_fallbacks`.

    Returns
    -------
    dict
        ``{target: "primary", model, ok, status, error, latency_ms}``.
        Never raises; a missing key is reported as a probe failure with a
        readable error, never as a leaked value.
    """
    llm = config.llm
    provider = llm.provider or DEFAULT_PROVIDER
    model = f"{provider}/{llm.model or _DEFAULT_MODEL}"
    api_key = resolve_primary_api_key("", config)

    result: dict[str, Any] = {
        "target": "primary",
        "model": model,
        "ok": False,
        "status": "error",
        "error": None,
        "latency_ms": 0.0,
    }
    if not api_key:
        result["error"] = (
            "no usable API key for the primary entry; set AUTOINFO_LLM_API_KEY "
            "or llm.api_key (configure_llm() stores an ${ENV} reference)"
        )
        return result

    started = time.monotonic()
    try:
        _probe_completion(
            model=model,
            provider=provider,
            api_key=api_key,
            base_url=llm.base_url or "",
            timeout=timeout,
            reasoning_model=llm.reasoning_model,
            config=config,
        )
    except Exception as exc:
        message = _redact_secret(_humanize_probe_error(exc), api_key)
        result["error"] = message[:_PROBE_ERROR_MAX_CHARS]
    else:
        result["ok"] = True
        result["status"] = "ok"
    result["latency_ms"] = round((time.monotonic() - started) * 1000, 1)
    return result


def ensure_config_exists() -> None:
    """Exit with an error message when no configuration file is found."""
    if get_config_path() is None:
        print("Run 'autoinfo init' first", file=sys.stderr)
        sys.exit(1)
