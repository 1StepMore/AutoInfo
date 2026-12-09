"""#1047: a run with no usable LLM credential stops before touching any item.

The pre-flight is a presence check that reuses the call path's own resolution
(``resolve_primary_api_key`` / ``llm_fallback_health``).  These tests pin the
two things that matter to an agent: nothing is attempted, and the CLI says
``blocked:no-llm-key`` with a non-zero exit code.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from autoinfo.cli.process import app as process_app
from autoinfo.models import Item
from autoinfo.process import ProcessResult, run_processing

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


def _run(item: Item, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, credential: bool):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
    for var in ("AUTOINFO_LLM_API_KEY", "OPENAI_API_KEY", "DEEPSEEK_API_KEY"):
        monkeypatch.delenv(var, raising=False)

    store = MagicMock()
    extractor = MagicMock()

    with (
        patch("autoinfo.process.load_cached_items", return_value=[item]),
        patch("autoinfo.process._read_progress", return_value={"last_processed_index": 0, "total_items": 1}),
        patch("autoinfo.process._read_processed_ids", return_value=set()),
        patch("autoinfo.process._mark_processed"),
        patch("autoinfo.process._write_progress"),
        patch("autoinfo.process.KBStore", return_value=store),
        patch("autoinfo.process.LLMExtractor", return_value=extractor),
        patch("autoinfo.process.get_config_path", return_value=tmp_path / "autoinfo.yaml"),
        patch("autoinfo.process.load_config", return_value=MagicMock()),
        patch("autoinfo.process._has_usable_llm_credential", return_value=credential),
        patch("autoinfo.process._blocked_no_llm_key_message", return_value="blocked:no-llm-key: test"),
    ):
        result = run_processing("medical-research", preflight_credentials=True)
    return result, store, extractor


def test_no_credential_blocks_before_first_item(
    one_item: Item, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result, store, extractor = _run(one_item, tmp_path, monkeypatch, credential=False)

    assert result.credential_blocked is True
    assert "blocked:no-llm-key" in result.blocked_reason
    assert result.processed_count == 0
    assert result.remaining_count == 1
    assert result.kb_entries_created == 0

    # Nothing was attempted: no LLM call, no storage.
    extractor.extract.assert_not_called()
    store.store_entry.assert_not_called()


def test_credential_present_keeps_the_normal_path(
    one_item: Item, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result, _, extractor = _run(one_item, tmp_path, monkeypatch, credential=True)

    assert result.credential_blocked is False
    assert extractor.extract.called


def test_cli_exits_one_and_names_the_block() -> None:
    blocked = ProcessResult(
        domain="medical-research",
        total_items=68,
        processed_count=0,
        remaining_count=68,
        is_complete=False,
        credential_blocked=True,
        blocked_reason="blocked:no-llm-key: no usable LLM credential resolved",
    )
    with patch("autoinfo.cli.process.run_processing", return_value=blocked):
        res = runner.invoke(process_app, ["--domain", "medical-research"])

    assert res.exit_code == 1, res.output
    assert "blocked:no-llm-key" in res.output
    assert "0 KB entries created" in res.output
