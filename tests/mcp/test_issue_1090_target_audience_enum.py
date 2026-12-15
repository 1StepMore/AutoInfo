"""Regression test for issue #1090: ``generate_report.target_audience`` must
declare its finite value set as a JSON-schema ``enum``.

The valid vocabulary lives in ``autoinfo.output.audience``; the MCP schema had
only a free-form description, so callers could not discover the accepted values
before hitting ``ValueError`` from ``_normalize_report_audience``.
"""

from __future__ import annotations

from typing import Any

from autoinfo.mcp.tools.output import build_tools
from autoinfo.output.audience import _VALID_REPORT_AUDIENCES, _normalize_report_audience


def _target_audience_property() -> dict[str, Any]:
    tool = next(t for t in build_tools() if t.name == "generate_report")
    properties: dict[str, Any] = tool.inputSchema["properties"]
    return properties["target_audience"]


def test_declares_enum_matching_valid_audiences() -> None:
    prop = _target_audience_property()
    assert "enum" in prop, "generate_report.target_audience must declare an enum"
    assert set(prop["enum"]) == set(_VALID_REPORT_AUDIENCES)


def test_every_enum_value_is_accepted_by_normalizer() -> None:
    for value in _target_audience_property()["enum"]:
        assert _normalize_report_audience(value) == value


def test_empty_string_still_resolves_to_general() -> None:
    assert _normalize_report_audience("") == "general"


def test_default_stays_empty_string() -> None:
    # Pinned: the enum narrows discovery, but "" remains the default and is
    # still equivalent to "general" (do not change this to "general").
    assert _target_audience_property()["default"] == ""
