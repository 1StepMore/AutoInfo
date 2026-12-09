"""#1047: a CLI run with no usable LLM credential stops before touching any item.

The pre-flight is a presence check that reuses the call path's own resolution
(``resolve_primary_api_key`` / ``llm_fallback_health``) and lives in
``credential_preflight_block`` — the **CLI** consults it before entering
``run_processing``, so the pipeline keeps its exact signature for callers that
inject their own LLM path (tests, MCP wrappers).

These tests pin the three things that matter to an agent: the helper decides,
the CLI reports ``blocked:no-llm-key`` with exit code 1, and nothing is
attempted when the run is blocked.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from autoinfo.cli.process import app as process_app
from autoinfo.models import Item
from autoinfo.process import ProcessResult, credential_preflight_block

runner = CliRunner()


@pytest.fixture
def one_item() -> Item:
    return Item(
        id="no-key-1",
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url="https://example.com/no-key-1",
        title="Item that must never be processed without a key",
        content="Body text long enough for the minimum KB content length.",
        domain="medical-research",
        collected_at="2026-07-20T00:00:00Z",
    )


def _blocked(reason: str = "blocked:no-llm-key: test") -> ProcessResult:
    return ProcessResult(
        domain="medical-research",
        total_items=1,
        processed_count=0,
        remaining_count=1,
        is_complete=False,
        duration_s=0.0,
        credential_blocked=True,
        blocked_reason=reason,
    )


def test_no_credential_blocks_before_any_item(
    one_item: Item, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with (
        patch("autoinfo.process.get_config_path", return_value=tmp_path / "autoinfo.yaml"),
        patch("autoinfo.process.load_config", return_value=MagicMock()),
        patch("autoinfo.process._has_usable_llm_credential", return_value=False),
        patch("autoinfo.process.load_cached_items", return_value=[one_item]),
        patch("autoinfo.process._blocked_no_llm_key_message", return_value="blocked:no-llm-key: test"),
    ):
        result = credential_preflight_block("medical-research")

    assert result is not None
    assert result.credential_blocked is True
    assert "blocked:no-llm-key" in result.blocked_reason
    assert result.processed_count == 0
    assert result.remaining_count == 1
    assert result.total_items == 1


def test_usable_credential_proceeds(monkeypatch: pytest.MonkeyPatch) -> None:
    with (
        patch("autoinfo.process.get_config_path", return_value=Path("/tmp/autoinfo.yaml")),
        patch("autoinfo.process.load_config", return_value=MagicMock()),
        patch("autoinfo.process._has_usable_llm_credential", return_value=True),
    ):
        assert credential_preflight_block("medical-research") is None


def test_no_config_file_proceeds(monkeypatch: pytest.MonkeyPatch) -> None:
    """No config to check ⇒ the helper must not invent a blocker."""
    with patch("autoinfo.process.get_config_path", return_value=None):
        assert credential_preflight_block("medical-research") is None


def test_cli_exits_one_and_names_the_block() -> None:
    with (
        patch(
            "autoinfo.cli.process.credential_preflight_block",
            return_value=_blocked("blocked:no-llm-key: no usable LLM credential resolved"),
        ),
        patch("autoinfo.cli.process.run_processing") as run_mock,
    ):
        res = runner.invoke(process_app, ["--domain", "medical-research"])

    assert res.exit_code == 1, res.output
    assert "blocked:no-llm-key" in res.output
    assert "0 KB entries created" in res.output
    # Nothing was attempted.
    run_mock.assert_not_called()


def test_cli_runs_the_pipeline_when_a_credential_exists() -> None:
    """The pre-flight must not become a new gate for a working setup."""
    ok = ProcessResult(
        domain="medical-research",
        total_items=1,
        processed_count=1,
        remaining_count=0,
        is_complete=True,
    )
    with (
        patch("autoinfo.cli.process.credential_preflight_block", return_value=None),
        patch("autoinfo.cli.process.run_processing", return_value=ok) as run_mock,
    ):
        res = runner.invoke(process_app, ["--domain", "medical-research"])

    assert run_mock.called
    assert res.exit_code == 0, res.output
