"""BYOM process wiring: engine=agent pending (exit 4) then answers (exit 0) (#1310)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from autoinfo.cli.process import app as process_app
from autoinfo.kb import KBStore
from autoinfo.models import Item, KBEntry
from autoinfo.quality import QualityResult

runner = CliRunner()


@pytest.fixture
def item() -> Item:
    return Item(
        id="byom-1",
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url="https://example.com/byom-1",
        title="BYOM answer-source item",
        content="Body text long enough for the minimum KB content length.",
        domain="medical-research",
        collected_at="2026-12-31T00:00:00Z",
    )


def _all_pass_gates() -> dict[str, QualityResult]:
    return {
        "G1-SourceAuthority": QualityResult(
            gate_name="G1-SourceAuthority",
            passed=True,
            score=1.0,
            details={"quality_tier": 1, "source_name": "pubmed"},
        ),
        "G2-Dedup": QualityResult(
            gate_name="G2-Dedup",
            passed=True,
            score=1.0,
            details={"is_duplicate": False, "matched_by": None},
        ),
        "G3-RelevanceScoring": QualityResult(
            gate_name="G3-RelevanceScoring",
            passed=True,
            score=80.0,
            details={"hidden": False},
        ),
    }


def _mock_store() -> MagicMock:
    store = MagicMock(spec=KBStore)
    store.store_entry.return_value = KBEntry(
        entry_id="byom-1",
        title="BYOM answer-source item",
        domain="medical-research",
    )
    store.list_entries.return_value = []
    store.count_entries.return_value = 1
    return store


def _invoke(
    item: Item,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    plan: Path,
    answers: Path,
    store: MagicMock,
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
    monkeypatch.delenv("AUTOINFO_LLM_ENGINE", raising=False)
    monkeypatch.delenv("AUTOINFO_BYOM_PLAN", raising=False)
    monkeypatch.delenv("AUTOINFO_BYOM_ANSWERS", raising=False)
    with (
        patch("autoinfo.process.load_cached_items", return_value=[item]),
        patch("autoinfo.process._read_progress", return_value={"last_processed_index": 0, "total_items": 1}),
        patch("autoinfo.process._read_processed_ids", return_value=set()),
        patch("autoinfo.process._mark_processed"),
        patch("autoinfo.process._write_progress"),
        patch("autoinfo.process.run_quality_gates", return_value=_all_pass_gates()),
        patch("autoinfo.process.KBStore", return_value=store),
        patch("autoinfo.process.get_config_path", return_value=None),
    ):
        return runner.invoke(
            process_app,
            [
                "--domain",
                "medical-research",
                "--engine",
                "agent",
                "--plan",
                str(plan),
                "--answers",
                str(answers),
            ],
        )


def test_agent_engine_pending_then_completes(
    item: Item,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plan = tmp_path / "byom" / "plan.jsonl"
    answers = tmp_path / "byom" / "answers.jsonl"
    store = _mock_store()

    missing = _invoke(item, tmp_path, monkeypatch, plan, answers, store)
    assert missing.exit_code == 4, missing.output
    assert "pending=1" in missing.output
    rows = [json.loads(line) for line in plan.read_text(encoding="utf-8").splitlines() if line]
    assert len(rows) == 1
    assert rows[0]["req_id"] and rows[0]["messages"] and rows[0]["stage"]
    assert store.store_entry.call_count == 0

    answer_text = json.dumps(
        {
            "tl_dr": "BYOM answer summary.",
            "key_points": ["BYOM answer point."],
            "entities": [{"name": "BYOM", "type": "concept"}],
            "relevance_score": 90,
        }
    )
    answers.parent.mkdir(parents=True, exist_ok=True)
    answers.write_text(
        json.dumps({"req_id": rows[0]["req_id"], "text": answer_text}) + "\n",
        encoding="utf-8",
    )

    done = _invoke(item, tmp_path, monkeypatch, plan, answers, store)
    assert done.exit_code == 0, done.output
    assert store.store_entry.call_count == 1
    prov = json.loads((tmp_path / "byom" / "prov.json").read_text(encoding="utf-8"))
    assert prov["engine"] == "agent"
    assert prov["answers_sha256"]
    assert prov["at"]
