"""Regression tests for #1179 (root cause of #1179 / #1179's empty shell).

An empty digest candidate set used to render a title/footer-only template
shell (~128 B for premium-briefing) that counted as a successful product,
persisted to disk, and reported ``llm_generated=True`` provenance.  The fix:

- ``generate_digest`` returns an explicit no-data product carrying
  ``This edition has no curated items yet`` and records the
  ``digest_no_entries`` KB fallback (provenance no longer claims the LLM);
- ``is_no_data_product`` recognises the digest marker;
- ``_maybe_persist_output`` and the MCP ``generate_digest`` handler report
  ``status="noop"`` without writing anything.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from autoinfo.mcp import context as mcp_context
from autoinfo.mcp.server import _handle_generate_digest
from autoinfo.output import (
    PRODUCT_TEMPLATES,
    generate_digest,
    is_no_data_product,
    llm_provenance,
)

_EMPTY_DOMAIN = "no-such-domain-xyz-1179"
_MARKER = "This edition has no curated items yet"


class _EmptyKBStore:
    """Minimal KBStore stub: no entries, no drafts (hermetic)."""

    def list_entries(self, **kwargs: Any) -> list[dict[str, Any]]:
        return []

    def list_kb_tier(self, **kwargs: Any) -> list[dict[str, Any]]:
        return []


@pytest.fixture
def empty_kb(monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolate generate_digest from the real KB and project config."""
    monkeypatch.setattr("autoinfo.output.KBStore", lambda: _EmptyKBStore())
    monkeypatch.setattr("autoinfo.output.get_config_path", lambda: None)


def _premium_template() -> Any:
    return next(
        row["template"] for row in PRODUCT_TEMPLATES if row["name"] == "premium-briefing"
    )


class TestGenerateDigestEmptySet:
    def test_premium_briefing_empty_domain_is_no_data(self, empty_kb: None) -> None:
        """#1179: the 128 B premium-briefing shell is replaced by no-data."""
        out = generate_digest(
            domain=_EMPTY_DOMAIN,
            period="weekly",
            format="markdown",
            product_template=_premium_template(),
        )
        text = str(out)

        assert _MARKER in text
        assert is_no_data_product(out, "markdown") is True
        # Not the old template shell: no body sections, no footer-only product.
        assert "## Executive Summary" not in text
        assert "*Premium Briefing \u00b7" not in text
        # A short, explicit message rather than a hollow template render.
        assert len(text) < 400

        provenance = llm_provenance()
        assert provenance["llm_generated"] is False
        assert "digest_no_entries" in provenance["kb_fallback_reasons"]

    def test_plain_digest_empty_domain_is_no_data(self, empty_kb: None) -> None:
        out = generate_digest(domain=_EMPTY_DOMAIN, period="weekly", format="markdown")

        assert _MARKER in str(out)
        assert is_no_data_product(out, "markdown") is True
        assert llm_provenance()["llm_generated"] is False

    def test_json_empty_domain_is_no_data(self, empty_kb: None) -> None:
        out = generate_digest(domain=_EMPTY_DOMAIN, period="weekly", format="json")
        parsed = json.loads(str(out))

        assert parsed["entries"] == []
        assert parsed["status"] == "noop"
        assert is_no_data_product(out, "json") is True


class TestPersistGuard:
    def test_maybe_persist_output_skips_no_data(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(mcp_context, "OUTPUTS_DIR", tmp_path / "outputs")
        content = f"# Weekly Digest \u2014 X\n\n{_MARKER}. Check back after the next collection run."

        result = mcp_context._maybe_persist_output(
            {"format": "markdown", "content": content},
            True,
            _EMPTY_DOMAIN,
            "digest",
            "markdown",
            content,
        )

        data = result["data"]
        assert result["success"] is True
        assert "persisted_path" not in data
        assert data.get("status") == "noop"
        assert data.get("persisted") is False
        assert data.get("message")
        assert not (tmp_path / "outputs").exists()

    def test_handle_generate_digest_empty_domain_persist_is_noop(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """MCP handler: a no-data digest never persists, even with persist=True."""
        monkeypatch.setattr(mcp_context, "OUTPUTS_DIR", tmp_path / "outputs")
        no_data = (
            f"# Weekly Digest \u2014 X\n\n{_MARKER}. Check back after the next collection run."
        )
        store = MagicMock()
        store.list_entries.return_value = [{"entry_id": "e1", "title": "Entry"}]

        with (
            patch("autoinfo.kb.KBStore", return_value=store),
            patch("autoinfo.output.generate_digest", return_value=no_data),
        ):
            result = _handle_generate_digest(
                domain=_EMPTY_DOMAIN,
                period="weekly",
                format="markdown",
                persist=True,
            )

        data = result["data"]
        assert result["success"] is True
        assert data.get("status") == "noop"
        assert "persisted_path" not in data
        assert not (tmp_path / "outputs").exists()
