"""Workflow-level MCP surface (B3 #1182).

The flat catalog stays intact (151 tools; ``_TOOL_DISPATCH`` and
``_full_tool_list()`` are unchanged).  This module describes the default
*advertised* surface instead: six business workflow entries plus two meta
tools, with every catalog tool still reachable through ``workflow_call`` or
through the per-category ``action`` parameter.

``AUTOINFO_MCP_SURFACE=full`` (aliases ``legacy`` / ``flat``) restores the
flat catalog for troubleshooting and old clients; the default is
``workflow``.  Read-only server mode keeps its 4-tool whitelist regardless
of surface mode.
"""

from __future__ import annotations

import os
from typing import Any

from mcp.types import Tool

SURFACE_ENV = "AUTOINFO_MCP_SURFACE"

# Exact membership of the 151 catalog tools, grouped into the six workflow
# categories.  Order is meaningful: it is the order advertised in each
# workflow's ``action`` enum and in ``workflow_discover``.  The union must
# equal the keys of ``server._TOOL_DISPATCH`` (tests enforce this).
CATEGORIES: dict[str, tuple[str, ...]] = {
    "status": (
        "health_check",
        "get_tool_count",
        "diagnose_system",
        "get_metrics",
        "get_prometheus_metrics",
        "clean_cache",
        "get_channel_health",
    ),
    "collect": (
        "list_domains",
        "list_available_platforms",
        "get_domain_schema",
        "get_domain_config",
        "add_domain",
        "activate_domain",
        "deactivate_domain",
        "remove_domain",
        "add_source",
        "add_sources",
        "remove_source",
        "disable_source",
        "enable_source",
        "test_source",
        "list_sources",
        "add_topic",
        "remove_topic",
        "list_topics",
        "list_keywords",
        "topic_group_add",
        "topic_group_remove",
        "approve_keyword",
        "reject_keyword",
        "suggest_keywords",
        "collect_sources",
        "get_collection_progress",
        "get_collection_status",
        "process_collection",
        "get_processing_progress",
        "get_source_health",
        "get_feeds",
        "list_active_collections",
        "list_available_models",
        "get_effective_llm_config",
    ),
    "knowledge": (
        "get_kb_entry",
        "search_knowledge_base",
        "query_knowledge_graph",
        "knowledge_graph_export",
        "flag_for_knowledge_base",
        "get_summary",
        "list_summaries",
        "link_items",
        "get_item_relations",
        "get_entry_history",
        "restore_entry_version",
        "compare_versions",
        "get_collection_stats",
        "get_collection_diff",
        "get_domain_decay",
        "create_kb_draft",
        "reject_kb_draft",
        "list_kb_tier",
        "promote_kb_draft",
        "demote_kb_wiki",
        "force_promote",
        "promote_pending",
        "reindex_kb",
        "create_kb_entry",
        "export_kb",
        "import_kb",
        "extract_fields",
        "get_extraction",
        "query_collected",
        "rate_item",
        "query_audit_log",
        "soft_delete_entry",
        "mark_stale",
        "restore_entry",
        "export_user_data",
        "delete_user_data",
        "trace_item",
        "merge_items",
        "find_similar_items",
        "calculate_freshness_score",
        "classify_cefr",
        "cefr_batch",
        "simplify_content",
        "recommend_content",
    ),
    "output": (
        "list_output_templates",
        "generate_digest",
        "generate_report",
        "generate_cross_domain_report",
        "generate_tutorial",
        "generate_presentation",
        "localize_content",
        "send_email_digest",
        "email_config",
    ),
    "deliver": (
        "list_schedules",
        "add_schedule",
        "remove_schedule",
        "run_schedules",
        "get_schedule_status",
        "add_delivery_schedule",
        "list_delivery_schedules",
        "remove_delivery_schedule",
        "set_domain_webhooks",
        "get_domain_webhooks",
        "send_to_enduser",
        "get_alert_rules",
        "add_alert_rule",
        "remove_alert_rule",
        "set_agent_callback",
        "list_agent_callbacks",
        "remove_agent_callback",
        "query_delivery_log",
        "list_active_deliveries",
        "get_delivery_log",
        "get_enduser_history",
        "get_enduser_products",
    ),
    "admin": (
        "get_config",
        "get_gate_config",
        "set_gate_config",
        "get_product",
        "list_products",
        "list_projects",
        "get_project_assets",
        "archive_project",
        "init_project",
        "configure_llm",
        "test_llm_connection",
        "batch_run",
        "get_budget_thresholds",
        "set_budget_thresholds",
        "cost_dashboard",
        "cost_allocation",
        "activate_trial",
        "check_trial_expiry",
        "update_preferences",
        "get_preferences",
        "enduser_create",
        "enduser_get",
        "enduser_update",
        "enduser_delete",
        "enduser_list",
        "create_checkout_session",
        "get_subscription_status",
        "get_billing_summary",
        "get_enduser_usage",
        "get_enduser_invoice",
        "list_validation_scenarios",
        "run_validation_scenario",
        "get_coverage_report",
        "run_all_validation_scenarios",
        "get_run_decisions",
    ),
}

CATEGORY_DESCRIPTIONS: dict[str, str] = {
    "status": "Health, diagnostics, tool counts and runtime metrics.",
    "collect": "Domains, sources, topics, keywords, collection and processing.",
    "knowledge": "Knowledge-base search, read/write, promotion, lifecycle and Q&A.",
    "output": "Digests, reports, tutorials, presentations, localization and email.",
    "deliver": "Schedules, delivery channels, webhooks, alerts, callbacks and end-user logs.",
    "admin": "Configuration, LLM setup, billing, portal admin, runtime and validation.",
}

WORKFLOW_TO_CATEGORY: dict[str, str] = {
    "workflow_status": "status",
    "workflow_collect": "collect",
    "workflow_knowledge": "knowledge",
    "workflow_output": "output",
    "workflow_deliver": "deliver",
    "workflow_admin": "admin",
}

META_TOOLS: tuple[str, ...] = ("workflow_discover", "workflow_call")

WORKFLOW_TOOL_NAMES: tuple[str, ...] = (
    "workflow_status",
    "workflow_collect",
    "workflow_knowledge",
    "workflow_output",
    "workflow_deliver",
    "workflow_admin",
    "workflow_discover",
    "workflow_call",
)

DIRECTOR_ONLY_TOOL_NAMES: frozenset[str] = frozenset(
    {
        "demote_kb_wiki",
        "force_promote",
        "remove_domain",
    }
)

_DISCOVER_ACTIONS: tuple[str, ...] = ("categories", "tools", "schema", "search")


class WorkflowArgumentError(ValueError):
    """Invalid arguments passed to a workflow entry tool."""


def surface_mode() -> str:
    """Return the active MCP surface mode (``workflow`` by default).

    Read from the environment on every call, never cached: tests and
    clients switch modes within one process via ``AUTOINFO_MCP_SURFACE``.
    """
    value = os.environ.get(SURFACE_ENV, "")
    if value in ("full", "legacy", "flat"):
        return "full"
    return "workflow"


def _allowed_actions(category: str, include_director_only: bool) -> tuple[str, ...]:
    """Return the action names advertised for *category*.

    Director-only tools are hidden from the default surface; a director
    still reaches them through ``workflow_call`` (dispatch keeps its gate).
    """
    names = CATEGORIES[category]
    if include_director_only:
        return names
    return tuple(name for name in names if name not in DIRECTOR_ONLY_TOOL_NAMES)


def _action_schema(allowed: tuple[str, ...]) -> dict[str, Any]:
    """Input schema shared by the six business workflow tools."""
    return {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": list(allowed),
                "description": "Catalog tool name to run within this workflow category.",
            },
            "params": {
                "type": "object",
                "description": (
                    "Arguments object for the selected catalog tool "
                    "(same keys the flat tool accepts)."
                ),
                "additionalProperties": True,
            },
        },
        "required": ["action"],
    }


def _workflow_description(category: str, allowed: tuple[str, ...]) -> str:
    """Description for one business workflow tool."""
    return (
        f"Workflow entry for the `{category}` category. `action` is one of the catalog "
        "tool names listed here; pass that tool's arguments in `params`. "
        f"Allowed actions: {', '.join(allowed)}. "
        "Full per-action schemas are available via "
        'workflow_discover(action="schema", params={"tool": ...}).'
    )


def _discover_tool() -> Tool:
    """The metadata tool: categories / tools / schema / search."""
    return Tool(
        name="workflow_discover",
        description=(
            "Workflow metadata entry (pure: no LLM, no disk). `action` selects what to "
            "return: 'categories' lists the six categories with their action names; "
            "'tools' lists one category's tools (params.category); 'schema' returns a "
            "catalog tool's original inputSchema (params.tool); 'search' finds tools by "
            "case-insensitive substring over name and description (params.query)."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": list(_DISCOVER_ACTIONS),
                    "description": "Discovery action to run.",
                },
                "params": {
                    "type": "object",
                    "description": (
                        "Action arguments: category for 'tools', tool for 'schema', "
                        "query for 'search'."
                    ),
                },
            },
            "required": ["action"],
        },
    )


def _call_tool() -> Tool:
    """The escape hatch: any catalog tool by name plus its arguments."""
    return Tool(
        name="workflow_call",
        description=(
            "Escape hatch: call any of the 151 catalog tools directly by name with its "
            "arguments object. Workflow tools cannot be nested. The same permission, "
            "readonly and director-only gates apply as for a flat call."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "tool": {
                    "type": "string",
                    "description": (
                        "Catalog tool name to call (one of the 151 registered tools)."
                    ),
                },
                "arguments": {
                    "type": "object",
                    "description": (
                        "Arguments object for the selected catalog tool "
                        "(same keys the flat tool accepts)."
                    ),
                    "additionalProperties": True,
                },
            },
            "required": ["tool"],
        },
    )


def build_workflow_tools(
    catalog_tools: list[Tool],
    include_director_only: bool = False,
) -> list[Tool]:
    """Build the 8 workflow-level tools advertised by the default surface.

    ``catalog_tools`` is the flat catalog (``_full_tool_list()``); it is used
    to keep advertised actions in sync with tools that actually exist.
    Director-only actions are omitted unless *include_director_only*.
    """
    catalog_names = {tool.name for tool in catalog_tools}
    by_name: dict[str, Tool] = {
        "workflow_discover": _discover_tool(),
        "workflow_call": _call_tool(),
    }
    for workflow_name in WORKFLOW_TOOL_NAMES:
        category = WORKFLOW_TO_CATEGORY.get(workflow_name)
        if category is None:
            continue
        allowed = tuple(
            name
            for name in _allowed_actions(category, include_director_only)
            if name in catalog_names
        )
        by_name[workflow_name] = Tool(
            name=workflow_name,
            description=_workflow_description(category, allowed),
            inputSchema=_action_schema(allowed),
        )
    return [by_name[name] for name in WORKFLOW_TOOL_NAMES]


def resolve_workflow_call(
    name: str,
    arguments: dict[str, Any],
    *,
    include_director_only: bool = False,
) -> tuple[str, dict[str, Any]] | None:
    """Resolve a workflow entry call to ``(catalog tool name, arguments)``.

    Returns ``None`` when *name* is not a workflow tool.  ``workflow_discover``
    resolves to the sentinel ``("__workflow_discover__", args)`` because it is
    answered purely from metadata, not dispatched to a catalog handler.
    Raises :class:`WorkflowArgumentError` for malformed arguments.
    """
    if name not in WORKFLOW_TOOL_NAMES:
        return None
    args = dict(arguments or {})

    if name == "workflow_call":
        tool = args.get("tool")
        if not isinstance(tool, str) or not tool.strip():
            raise WorkflowArgumentError("workflow_call requires a non-empty `tool` string")
        tool = tool.strip()
        if tool in WORKFLOW_TOOL_NAMES or tool in META_TOOLS:
            raise WorkflowArgumentError(
                f"Cannot nest workflow tools: '{tool}' is a workflow entry, "
                "not a catalog tool"
            )
        call_args = args.get("arguments", {})
        if call_args is None:
            call_args = {}
        if not isinstance(call_args, dict):
            raise WorkflowArgumentError("workflow_call `arguments` must be an object")
        return tool, call_args

    if name == "workflow_discover":
        return "__workflow_discover__", args

    category = WORKFLOW_TO_CATEGORY[name]
    action = args.get("action")
    if not isinstance(action, str) or not action:
        raise WorkflowArgumentError(f"{name} requires an `action` string")
    allowed = _allowed_actions(category, include_director_only)
    if action not in allowed:
        raise WorkflowArgumentError(
            f"Invalid action '{action}' for {name}. Valid actions: {', '.join(allowed)}"
        )
    params = args.get("params", {})
    if params is None:
        params = {}
    if not isinstance(params, dict):
        raise WorkflowArgumentError(f"{name} `params` must be an object")
    return action, params


def discover(
    arguments: dict[str, Any],
    catalog_tools: list[Tool],
    *,
    include_director_only: bool = False,
) -> dict[str, Any]:
    """Answer a ``workflow_discover`` call from metadata only.

    Pure by design: no LLM call, no disk write.  Raises
    :class:`WorkflowArgumentError` for an unknown action or bad arguments.
    """
    action = arguments.get("action")
    params = arguments.get("params") or {}
    if not isinstance(params, dict):
        raise WorkflowArgumentError("workflow_discover `params` must be an object")

    if action == "categories":
        return {
            "surface": surface_mode(),
            "catalog_tools": len(catalog_tools),
            "categories": [
                {
                    "name": category,
                    "description": CATEGORY_DESCRIPTIONS[category],
                    "tool_count": len(CATEGORIES[category]),
                    "actions": list(
                        _allowed_actions(category, include_director_only)
                    ),
                }
                for category in CATEGORIES
            ],
        }

    if action == "tools":
        category = params.get("category")
        if category not in CATEGORIES:
            raise WorkflowArgumentError(
                f"Unknown category '{category}'. Valid categories: "
                f"{', '.join(CATEGORIES)}"
            )
        tools_by_name = {tool.name: tool for tool in catalog_tools}
        entries = []
        for tool_name in _allowed_actions(str(category), include_director_only):
            tool = tools_by_name.get(tool_name)
            if tool is None:
                continue
            entries.append(
                {
                    "name": tool.name,
                    "description": (tool.description or "")[:100],
                }
            )
        return {"category": category, "tools": entries}

    if action == "schema":
        schema_tool = params.get("tool")
        if not isinstance(schema_tool, str) or not schema_tool:
            raise WorkflowArgumentError(
                "workflow_discover(action='schema') requires params.tool"
            )
        if not include_director_only and schema_tool in DIRECTOR_ONLY_TOOL_NAMES:
            raise WorkflowArgumentError(
                f"Tool '{schema_tool}' is director-only and not available on this surface"
            )
        match = next((tool for tool in catalog_tools if tool.name == schema_tool), None)
        if match is None:
            raise WorkflowArgumentError(f"Unknown tool: {schema_tool}")
        return {
            "tool": match.name,
            "description": match.description,
            "inputSchema": match.inputSchema,
        }

    if action == "search":
        query = params.get("query")
        if not isinstance(query, str) or not query.strip():
            raise WorkflowArgumentError(
                "workflow_discover(action='search') requires a non-empty params.query"
            )
        needle = query.lower()
        matches = []
        for tool in catalog_tools:
            if not include_director_only and tool.name in DIRECTOR_ONLY_TOOL_NAMES:
                continue
            haystack = f"{tool.name} {tool.description or ''}".lower()
            if needle in haystack:
                matches.append(tool.name)
        return {"query": query, "tools": matches[:20]}

    raise WorkflowArgumentError(
        f"Unknown workflow_discover action '{action}'. "
        f"Valid actions: {', '.join(_DISCOVER_ACTIONS)}"
    )
