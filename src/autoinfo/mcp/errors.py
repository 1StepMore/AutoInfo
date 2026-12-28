"""Standardised error types and helpers for MCP tool responses.

Provides ``ErrorCode`` enum for consistent error classification,
``ErrorResponse`` TypedDict for type-safe error dicts, and helper
functions to build error responses in the shape expected by agents.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, TypedDict


class ErrorCode(str, Enum):
    """Error codes for MCP tool responses.

    Each member maps to a string value used as the ``error_code`` field
    in error dicts.  Unknown/unexpected exceptions map to ``INTERNAL_ERROR``.

    **Casing convention (T-S-05):** every *value* is **CamelCase**
    (``PascalCase``) — the enum *member* name stays SCREAMING_SNAKE as the
    Python identifier.  No SCREAMING_SNAKE values remain; a guard test in
    ``tests/mcp/test_errors.py`` enforces this.

    **Retired codes (T-S-05):** four values that were never emitted have
    been removed rather than left as dead enum members:

    - ``AuthRequired`` / ``SessionExpired`` — no auth/session primitives
      exist (multi-tenancy auth is spec-only, gated on the SSE-transport
      milestone).  Re-add them together with the implementation.
    - ``RateLimited`` — no rate-limit code path emits it on the MCP
      surface; the shared LLM limiter surfaces 429s as ordinary
      ``INTERNAL_ERROR``/retry-backoff internally.  ``RATE_LIMITED`` can be
      re-introduced with retry/backoff guidance when a surface emits it.
    - ``NoCachedItems`` — never an error: ``process_collection`` returns
      ``{success: true, data: {status: "noop"}}`` when there is nothing
      cached.

    ``PROCESSING_FAILED`` is retained and emitted by
    ``_handle_process_collection`` on a processing-run failure.
    """

    NOT_FOUND = "NotFound"
    DOMAIN_NOT_FOUND = "DomainNotFound"
    VALIDATION_ERROR = "ValidationError"
    INVALID_SOURCE_ID = "InvalidSourceId"
    SOURCE_NOT_FOUND = "SourceNotFound"
    TIMEOUT = "Timeout"
    TOPIC_NOT_FOUND = "TopicNotFound"
    KEYWORD_NOT_FOUND = "KeywordNotFound"
    EMAIL_NOT_ENABLED = "EmailNotEnabled"
    EMAIL_SEND_FAILED = "EmailSendFailed"
    INVALID_CRON_EXPRESSION = "InvalidCronExpression"
    SCHEDULE_ALREADY_EXISTS = "ScheduleAlreadyExists"
    SCHEDULE_NOT_FOUND = "ScheduleNotFound"
    NOT_PUBLISHED = "NotPublished"
    COLLECTION_FAILED = "CollectionFailed"
    PROCESSING_FAILED = "ProcessingFailed"
    INVALID_SECTION = "InvalidSection"
    UNKNOWN_TOOL = "UnknownTool"
    CONFIRMATION_REQUIRED = "ConfirmationRequired"
    INTERNAL_ERROR = "InternalError"
    LLM_NOT_CONFIGURED = "LLMNotConfigured"
    EMPTY_RESULT = "EmptyResult"
    CONFIG_NOT_FOUND = "ConfigNotFound"
    DIRECTOR_ONLY = "DirectorOnly"
    READ_ONLY_SERVER = "ReadOnlyServer"
    FREE_TIER_LIMIT = "FreeTierLimit"
    GATE_NOT_FOUND = "GateNotFound"
    INVALID_ARGUMENTS = "InvalidArguments"
    ALERT_RULE_NOT_FOUND = "AlertRuleNotFound"


FIX_HINTS: dict[str, str] = {
    ErrorCode.NOT_FOUND.value: (
        "Check the identifier or path and retry with an existing resource."
    ),
    ErrorCode.DOMAIN_NOT_FOUND.value: (
        "Call list_domains to see configured domains, then retry with a valid name."
    ),
    ErrorCode.VALIDATION_ERROR.value: (
        "Fix the invalid input fields or arguments reported in the message, then retry."
    ),
    ErrorCode.INVALID_SOURCE_ID.value: (
        "Call list_domains/get_domain_config to get a valid source id, then retry."
    ),
    ErrorCode.SOURCE_NOT_FOUND.value: (
        "Call get_domain_config to list available sources, then retry with an existing source."
    ),
    ErrorCode.TIMEOUT.value: (
        "The operation timed out; check network/endpoint availability and retry."
    ),
    ErrorCode.TOPIC_NOT_FOUND.value: (
        "Call get_domain_config to list configured topics, then retry with an existing topic."
    ),
    ErrorCode.KEYWORD_NOT_FOUND.value: (
        "List the configured keywords for the topic and retry with an existing keyword."
    ),
    ErrorCode.EMAIL_NOT_ENABLED.value: (
        "Enable email in .autoinfo/config.yaml (and set SMTP settings), then retry."
    ),
    ErrorCode.EMAIL_SEND_FAILED.value: (
        "Check SMTP host/port/credentials and network connectivity, then retry the send."
    ),
    ErrorCode.INVALID_CRON_EXPRESSION.value: (
        "Provide a valid 5-field cron expression (e.g. '0 9 * * *'), then retry."
    ),
    ErrorCode.SCHEDULE_ALREADY_EXISTS.value: (
        "List existing schedules and update or remove the duplicate instead of re-creating it."
    ),
    ErrorCode.SCHEDULE_NOT_FOUND.value: (
        "List existing schedules to get a valid schedule id, then retry."
    ),
    ErrorCode.NOT_PUBLISHED.value: (
        "Publish the item or output first, then retry the operation."
    ),
    ErrorCode.COLLECTION_FAILED.value: (
        "Inspect the per-source failure details, check source reachability, then retry collect."
    ),
    ErrorCode.PROCESSING_FAILED.value: (
        "Inspect the processing error details, fix the cause (LLM config/input), then retry."
    ),
    ErrorCode.INVALID_SECTION.value: (
        "Use a valid KB section name (e.g. 01-Raw, 02-Draft, 03-Wiki), then retry."
    ),
    ErrorCode.UNKNOWN_TOOL.value: (
        "Call tools/list to discover valid tool names, then retry with a supported tool."
    ),
    ErrorCode.CONFIRMATION_REQUIRED.value: (
        "Reinvoke the tool with the explicit confirmation parameter set to true."
    ),
    ErrorCode.INTERNAL_ERROR.value: (
        "Retry once; if it persists, inspect server logs and report the failure with the message."
    ),
    ErrorCode.LLM_NOT_CONFIGURED.value: (
        "Set the AUTOINFO_LLM_API_KEY environment variable or llm.api_key in "
        ".autoinfo/config.yaml (via configure_llm), then retry."
    ),
    ErrorCode.EMPTY_RESULT.value: (
        "Broaden the query or add sources/topics, then retry."
    ),
    ErrorCode.CONFIG_NOT_FOUND.value: (
        "Initialize the project/config (init_project or set AUTOINFO_CONFIG_DIR), then retry."
    ),
    ErrorCode.DIRECTOR_ONLY.value: (
        "This operation requires the human director; ask the director to perform it."
    ),
    ErrorCode.READ_ONLY_SERVER.value: (
        "This server runs read-only; use a read-only tool or restart in write mode."
    ),
    ErrorCode.FREE_TIER_LIMIT.value: (
        "Wait for the quota window to reset or upgrade/config a different LLM provider, then retry."
    ),
    ErrorCode.GATE_NOT_FOUND.value: (
        "List available quality gates to get a valid gate id, then retry."
    ),
    ErrorCode.INVALID_ARGUMENTS.value: (
        "Check the tool schema via tools/list and correct the arguments, then retry."
    ),
    ErrorCode.ALERT_RULE_NOT_FOUND.value: (
        "List configured alert rules to get a valid rule id, then retry."
    ),
}

RETRYABLE: dict[str, bool] = {
    ErrorCode.NOT_FOUND.value: False,
    ErrorCode.DOMAIN_NOT_FOUND.value: False,
    ErrorCode.VALIDATION_ERROR.value: False,
    ErrorCode.INVALID_SOURCE_ID.value: False,
    ErrorCode.SOURCE_NOT_FOUND.value: False,
    ErrorCode.TIMEOUT.value: True,
    ErrorCode.TOPIC_NOT_FOUND.value: False,
    ErrorCode.KEYWORD_NOT_FOUND.value: False,
    ErrorCode.EMAIL_NOT_ENABLED.value: False,
    ErrorCode.EMAIL_SEND_FAILED.value: True,
    ErrorCode.INVALID_CRON_EXPRESSION.value: False,
    ErrorCode.SCHEDULE_ALREADY_EXISTS.value: False,
    ErrorCode.SCHEDULE_NOT_FOUND.value: False,
    ErrorCode.NOT_PUBLISHED.value: False,
    ErrorCode.COLLECTION_FAILED.value: True,
    ErrorCode.PROCESSING_FAILED.value: True,
    ErrorCode.INVALID_SECTION.value: False,
    ErrorCode.UNKNOWN_TOOL.value: False,
    ErrorCode.CONFIRMATION_REQUIRED.value: False,
    ErrorCode.INTERNAL_ERROR.value: True,
    ErrorCode.LLM_NOT_CONFIGURED.value: False,
    ErrorCode.EMPTY_RESULT.value: False,
    ErrorCode.CONFIG_NOT_FOUND.value: False,
    ErrorCode.DIRECTOR_ONLY.value: False,
    ErrorCode.READ_ONLY_SERVER.value: False,
    ErrorCode.FREE_TIER_LIMIT.value: True,
    ErrorCode.GATE_NOT_FOUND.value: False,
    ErrorCode.INVALID_ARGUMENTS.value: False,
    ErrorCode.ALERT_RULE_NOT_FOUND.value: False,
}

DEFAULT_FIX_HINT = "Inspect the error message, correct the cause, then retry the operation."
DEFAULT_RETRYABLE = True


class ErrorDetail(TypedDict):
    """Shape of the ``error`` field inside the canonical error envelope."""

    code: str
    message: str
    actionable: bool
    fix_hint: str
    retryable: bool


class ErrorResponse(TypedDict):
    """Canonical error envelope shape ``{success: False, error: {code, message, actionable}}``.

    Returned by :func:`error_response`.  The legacy flat shape
    (``error_code`` / ``message`` / ``actionable``) from :func:`error_dict`
    is deprecated.
    """

    success: bool
    error: ErrorDetail


def error_dict(
    error_code: ErrorCode,
    message: str = "",
    actionable: bool = True,
) -> dict[str, Any]:
    """Build a standardised error dict.

    .. deprecated::
        **Deprecated** — use :func:`error_response` for new code.
        This function returns only the flat fields (``error_code`` /
        ``message`` / ``actionable``) *without* the ``success/error``
        envelope.  Kept for backward compatibility; new callers MUST
        use :func:`error_response`.

        .. warning::
            ``DeprecationWarning`` — This function will be removed in
            a future release.

    Returns a dict with ``error_code`` (the enum *value* string),
    ``message``, and ``actionable`` — the same shape used throughout
    the MCP server.
    """
    return {
        "error_code": error_code.value,
        "message": message,
        "actionable": actionable,
    }


def success_response(
    data: dict[str, Any] | list[Any] | str,
) -> dict[str, Any]:
    """Return a success envelope ``{success: True, data: ...}``.

    This is the standard success response for all non-health MCP tools.
    Pairs with :func:`error_response` which returns the error counterpart
    ``{success: False, error: {code, message, actionable}}``.
    """
    return {"success": True, "data": data}


def error_response(
    code: str | ErrorCode,
    message: str = "",
    actionable: bool = True,
    *,
    fix_hint: str | None = None,
    retryable: bool | None = None,
) -> dict[str, Any]:
    """Return an error envelope with §1.6 contract fields.

    Shape: ``{success: False, error: {code, message, actionable, fix_hint,
    retryable}}``.

    Parameters
    ----------
    code:
        Error code string or ``ErrorCode`` enum member.
    message:
        Human-readable description of the error.
    actionable:
        Whether the agent can retry the operation.
    fix_hint:
        Optional actionable suggestion.  When ``None`` it is looked up from
        :data:`FIX_HINTS`; unknown codes fall back to
        :data:`DEFAULT_FIX_HINT`.  The field is always a non-empty string.
    retryable:
        Whether repeating the same call may succeed without changing the
        request arguments (transient/fixable-by-waiting or external state
        failures are ``True``; deterministic client-input/state errors are
        ``False``).  When ``None`` it is looked up from :data:`RETRYABLE`;
        unknown codes default to ``True`` (:data:`DEFAULT_RETRYABLE`) because
        the cause is unknown and a single retry is safe.
    """
    code_str = code.value if isinstance(code, ErrorCode) else code
    resolved_hint = fix_hint
    if not resolved_hint:
        resolved_hint = FIX_HINTS.get(code_str) or DEFAULT_FIX_HINT
    resolved_retryable = (
        retryable if retryable is not None else RETRYABLE.get(code_str, DEFAULT_RETRYABLE)
    )
    return {
        "success": False,
        "error": {
            "code": code_str,
            "message": message,
            "actionable": actionable,
            "fix_hint": resolved_hint,
            "retryable": resolved_retryable,
        },
    }
