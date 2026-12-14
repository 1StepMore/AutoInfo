"""Regression tests for #1089: reported tool counts must match discovery.

``list_tools()`` hides the three director-only tools from a default agent,
but ``get_tool_count()`` and ``health_check()`` used to report the full
registered surface.  A default caller now sees 148 of 151; a director sees
all 151.
"""

from __future__ import annotations

import pytest

from autoinfo.mcp import server as mcp_server
from autoinfo.mcp.server import _handle_get_tool_count, _handle_health_check

TOTAL_TOOLS = 151
DIRECTOR_ONLY_TOOLS = 3


@pytest.fixture(autouse=True)
def _non_readonly(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep discovery gating limited to the director check."""
    monkeypatch.setattr(mcp_server, "_READONLY_MODE", False)


@pytest.fixture
def default_actor(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("AUTOINFO_ACTOR", raising=False)
    monkeypatch.delenv("AUTOINFO_DIRECTOR_ACTORS", raising=False)


@pytest.fixture
def director_actor(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOINFO_ACTOR", "director")
    monkeypatch.delenv("AUTOINFO_DIRECTOR_ACTORS", raising=False)


@pytest.mark.asyncio
async def test_default_actor_visible_count_matches_list_tools(
    default_actor: None,
) -> None:
    tools = await mcp_server.list_tools()
    counts = _handle_get_tool_count()
    assert counts["tools_count"] == len(tools)
    assert counts["tools_total"] == TOTAL_TOOLS
    assert counts["tools_hidden"] == DIRECTOR_ONLY_TOOLS
    assert counts["tools_count"] + counts["tools_hidden"] == counts["tools_total"]


@pytest.mark.asyncio
async def test_director_actor_sees_every_tool(director_actor: None) -> None:
    tools = await mcp_server.list_tools()
    counts = _handle_get_tool_count()
    assert counts["tools_count"] == len(tools) == counts["tools_total"] == TOTAL_TOOLS
    assert counts["tools_hidden"] == 0


@pytest.mark.parametrize("actor", [None, "director"])
def test_health_check_matches_get_tool_count(
    monkeypatch: pytest.MonkeyPatch, actor: str | None
) -> None:
    if actor is None:
        monkeypatch.delenv("AUTOINFO_ACTOR", raising=False)
    else:
        monkeypatch.setenv("AUTOINFO_ACTOR", actor)
    monkeypatch.delenv("AUTOINFO_DIRECTOR_ACTORS", raising=False)

    health = _handle_health_check()
    counts = _handle_get_tool_count()
    assert health["data"]["tools_count"] == counts["tools_count"]
