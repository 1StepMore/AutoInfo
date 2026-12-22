"""Default workflow MCP surface (B3 #1182).

The flat catalog (151 tools, ``_TOOL_DISPATCH``) is unchanged; the default
``list_tools()`` advertises 8 workflow entries instead.  These tests run with
``AUTOINFO_MCP_SURFACE=workflow`` via the conftest autouse fixture (marker
``mcp_workflow_surface``); the legacy flat-catalog regressions keep ``full``.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from mcp.types import TextContent

from autoinfo.mcp import server as mcp_server
from autoinfo.mcp.errors import ErrorCode
from autoinfo.mcp.surface import (
    CATEGORIES,
    DIRECTOR_ONLY_TOOL_NAMES,
    WORKFLOW_TO_CATEGORY,
    WORKFLOW_TOOL_NAMES,
)

pytestmark = pytest.mark.mcp_workflow_surface


@pytest.fixture(autouse=True)
def _default_identity(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Run as a default agent in non-readonly mode; restore readonly after."""
    monkeypatch.delenv("AUTOINFO_ACTOR", raising=False)
    monkeypatch.delenv("AUTOINFO_DIRECTOR_ACTORS", raising=False)
    mcp_server.set_readonly_mode(False)
    yield
    mcp_server.set_readonly_mode(False)


def _envelope(result: tuple[list[TextContent], dict[str, Any]]) -> dict[str, Any]:
    """Parse the canonical envelope out of a dispatch result."""
    return json.loads(result[0][0].text)


async def _call(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Dispatch one tool call and return its parsed envelope."""
    return _envelope(await mcp_server.call_tool(name, arguments))


# ---------------------------------------------------------------------------
# 1. Default surface
# ---------------------------------------------------------------------------


async def test_default_surface_lists_eight_workflow_tools() -> None:
    tools = await mcp_server.list_tools()
    assert tuple(tool.name for tool in tools) == WORKFLOW_TOOL_NAMES
    assert len(tools) == 8


# ---------------------------------------------------------------------------
# 2. Category partition
# ---------------------------------------------------------------------------


def test_categories_partition_the_catalog() -> None:
    assert len(CATEGORIES) == 6
    flat = [name for names in CATEGORIES.values() for name in names]
    assert len(flat) == 151
    assert len(set(flat)) == len(flat), "a catalog tool appears in two categories"
    assert set(flat) == set(mcp_server._TOOL_DISPATCH)
    assert set(flat) == {tool.name for tool in mcp_server._full_tool_list()}


# ---------------------------------------------------------------------------
# 3. Action enums
# ---------------------------------------------------------------------------


async def test_action_enums_match_categories_without_director_tools() -> None:
    tools = {tool.name: tool for tool in await mcp_server.list_tools()}
    for workflow_name, category in WORKFLOW_TO_CATEGORY.items():
        enum = tools[workflow_name].inputSchema["properties"]["action"]["enum"]
        expected = [
            name for name in CATEGORIES[category] if name not in DIRECTOR_ONLY_TOOL_NAMES
        ]
        assert enum == expected, workflow_name


# ---------------------------------------------------------------------------
# 4. workflow_call dispatch
# ---------------------------------------------------------------------------


async def test_workflow_call_dispatches_health_check() -> None:
    envelope = await _call("workflow_call", {"tool": "health_check", "arguments": {}})
    assert envelope["success"] is True
    assert envelope["data"]["status"] == "ok"


async def test_workflow_call_unknown_tool_returns_unknown_tool_error() -> None:
    envelope = await _call("workflow_call", {"tool": "definitely_not_a_tool"})
    assert envelope["success"] is False
    assert envelope["error"]["code"] == ErrorCode.UNKNOWN_TOOL.value


# ---------------------------------------------------------------------------
# 5. Director gate is preserved through workflow_call
# ---------------------------------------------------------------------------


async def test_workflow_call_director_only_tool_refused_for_agent() -> None:
    envelope = await _call(
        "workflow_call",
        {
            "tool": "remove_domain",
            "arguments": {"name": "x", "confirm": True, "actor": "agent"},
        },
    )
    assert envelope["success"] is False
    assert envelope["error"]["code"] == ErrorCode.DIRECTOR_ONLY.value


async def test_workflow_call_director_actor_reaches_dispatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOINFO_ACTOR", "director")
    envelope = await _call(
        "workflow_call",
        {
            "tool": "remove_domain",
            "arguments": {"name": "x", "confirm": True, "actor": "director"},
        },
    )
    assert envelope.get("error", {}).get("code") != ErrorCode.DIRECTOR_ONLY.value


# ---------------------------------------------------------------------------
# 6. Workflow action == direct flat call
# ---------------------------------------------------------------------------


async def test_workflow_action_matches_direct_call() -> None:
    direct = _envelope(await mcp_server.call_tool("list_available_platforms", {}))
    via_workflow = await _call(
        "workflow_collect",
        {"action": "list_available_platforms", "params": {}},
    )
    assert via_workflow["success"] is True
    assert via_workflow["data"] == direct["data"]


# ---------------------------------------------------------------------------
# 7. AUTOINFO_MCP_SURFACE=full restores the flat catalog
# ---------------------------------------------------------------------------


async def test_full_surface_restores_flat_catalog(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AUTOINFO_MCP_SURFACE", "full")
    monkeypatch.setenv("AUTOINFO_ACTOR", "director")
    assert len(await mcp_server.list_tools()) == 151

    monkeypatch.delenv("AUTOINFO_ACTOR", raising=False)
    monkeypatch.delenv("AUTOINFO_DIRECTOR_ACTORS", raising=False)
    assert len(await mcp_server.list_tools()) == 148


# ---------------------------------------------------------------------------
# 8. Counts in workflow mode
# ---------------------------------------------------------------------------


async def test_tool_count_in_workflow_mode() -> None:
    tools = await mcp_server.list_tools()
    counts = mcp_server._handle_get_tool_count()
    assert counts["tools_count"] == len(tools) == 8
    assert counts["tools_total"] == 151
    assert counts["tools_hidden"] == 143
    assert counts["tools_count"] + counts["tools_hidden"] == counts["tools_total"]
    assert counts["surface"] == "workflow"
    assert counts["categories"] == 6

    health = mcp_server._handle_health_check()
    assert health["data"]["tools_count"] == counts["tools_count"]


# ---------------------------------------------------------------------------
# 9. Readonly mode keeps its 4-tool whitelist
# ---------------------------------------------------------------------------


async def test_readonly_mode_still_lists_only_the_whitelist() -> None:
    mcp_server.set_readonly_mode(True)
    try:
        tools = await mcp_server.list_tools()
    finally:
        mcp_server.set_readonly_mode(False)
    assert len(tools) == 4
    assert {tool.name for tool in tools} == set(mcp_server._READONLY_TOOLS)


# ---------------------------------------------------------------------------
# 10. workflow_discover
# ---------------------------------------------------------------------------


async def test_workflow_discover_categories(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOINFO_ACTOR", "director")
    envelope = await _call("workflow_discover", {"action": "categories"})
    assert envelope["success"] is True
    data = envelope["data"]
    assert data["surface"] == "workflow"
    assert data["catalog_tools"] == 151
    assert len(data["categories"]) == 6
    assert sum(category["tool_count"] for category in data["categories"]) == 151


async def test_workflow_discover_schema_matches_catalog() -> None:
    catalog = {tool.name: tool for tool in mcp_server._full_tool_list()}
    envelope = await _call(
        "workflow_discover",
        {"action": "schema", "params": {"tool": "health_check"}},
    )
    assert envelope["success"] is True
    assert envelope["data"]["tool"] == "health_check"
    assert envelope["data"]["inputSchema"] == catalog["health_check"].inputSchema


async def test_workflow_discover_unknown_action_returns_validation_error() -> None:
    envelope = await _call("workflow_discover", {"action": "nope"})
    assert envelope["success"] is False
    assert envelope["error"]["code"] == ErrorCode.VALIDATION_ERROR.value


# ---------------------------------------------------------------------------
# 11. Nesting workflow tools is rejected
# ---------------------------------------------------------------------------


async def test_workflow_call_rejects_nesting() -> None:
    envelope = await _call(
        "workflow_call",
        {"tool": "workflow_status", "arguments": {}},
    )
    assert envelope["success"] is False
    assert envelope["error"]["code"] == ErrorCode.VALIDATION_ERROR.value
