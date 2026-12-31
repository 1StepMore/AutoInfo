"""BYOM output wiring: engine=agent pending (exit 4) then answers + prov (#1312)."""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from autoinfo.cli import app
from autoinfo.cli.process import EXIT_PENDING

runner = CliRunner()


def _entry() -> dict[str, Any]:
    return {
        "entry_id": "byom-out-1",
        "title": "BYOM output product",
        "language": "en",
        "domain": "medical-research",
        "tier": "01-Raw",
        "source_url": "https://example.com/byom-out-1",
        "source_type": "api",
        "source_platform": "pubmed",
        "collected_at": (date.today() - timedelta(days=1)).isoformat(),
        "summary": (
            "Long enough summary text for the BYOM output product to render "
            "as a substantive entry."
        ),
        "tags": '["BYOM", "output"]',
        "quality_tier": 1,
        "relevance_score": 92.0,
        "dedup_status": "unique",
        "file_path": "",
    }


@pytest.fixture(autouse=True)
def _hermetic(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("AUTOINFO_CONTENT_GATE", "0")
    monkeypatch.delenv("AUTOINFO_LLM_ENGINE", raising=False)
    monkeypatch.delenv("AUTOINFO_BYOM_PLAN", raising=False)
    monkeypatch.delenv("AUTOINFO_BYOM_ANSWERS", raising=False)
    monkeypatch.delenv("AUTOINFO_BYOM_AGENT", raising=False)


def _invoke(plan: Path, answers: Path) -> Any:
    store = MagicMock()
    store.list_entries.return_value = [_entry()]
    with (
        patch("autoinfo.output.KBStore", return_value=store),
        patch("autoinfo.output.get_config_path", return_value=None),
    ):
        return runner.invoke(
            app,
            [
                "output",
                "digest",
                "--domain",
                "medical-research",
                "--period",
                "monthly",
                "--include-stale",
                "--persist",
                "--engine",
                "agent",
                "--plan",
                str(plan),
                "--answers",
                str(answers),
            ],
        )


def test_output_digest_agent_pending_then_completes(tmp_path: Path) -> None:
    plan = tmp_path / "byom" / "plan.jsonl"
    answers = tmp_path / "byom" / "answers.jsonl"

    missing = _invoke(plan, answers)
    assert missing.exit_code == EXIT_PENDING, missing.output
    assert "pending=1" in missing.output
    rows = [json.loads(line) for line in plan.read_text(encoding="utf-8").splitlines() if line]
    assert len(rows) >= 1
    assert rows[0]["req_id"] and rows[0]["messages"]
    assert not (tmp_path / "outputs" / "medical-research").exists()
    assert not (tmp_path / "byom" / "prov.json").exists()

    answer_text = json.dumps(
        {
            "executive_summary": "BYOM answer summary for the digest.",
            "key_findings": ["BYOM answer finding."],
            "recommendations": ["BYOM answer recommendation."],
        }
    )
    answers.parent.mkdir(parents=True, exist_ok=True)
    with answers.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps({"req_id": row["req_id"], "text": answer_text}) + "\n")

    done = _invoke(plan, answers)
    assert done.exit_code == 0, done.output
    product_dir = tmp_path / "outputs" / "medical-research"
    artifacts = list(product_dir.glob("digest-markdown-*.md"))
    assert artifacts, done.output
    prov = json.loads((product_dir / "prov.json").read_text(encoding="utf-8"))
    assert prov["engine"] == "agent"
    assert prov["answers_sha256"]
    assert prov["at"]


def test_output_digest_help_lists_byom_options() -> None:
    result = runner.invoke(app, ["output", "digest", "--help"])
    assert result.exit_code == 0, result.output
    assert "--engine" in result.output
    assert "--plan" in result.output
    assert "--answers" in result.output


def test_quality_gates_tag_plan_stage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from autoinfo.config import QualityGateConfig
    from autoinfo.llm import AgentAnswerPending
    from autoinfo.models import ExtractionResult, Item
    from autoinfo.quality import (
        G3RelevanceScoring,
        G4FactualConsistency,
        G5TranslationAccuracy,
    )

    plan = tmp_path / "plan.jsonl"
    monkeypatch.setenv("AUTOINFO_LLM_ENGINE", "agent")
    monkeypatch.setenv("AUTOINFO_BYOM_PLAN", str(plan))
    monkeypatch.setenv("AUTOINFO_BYOM_ANSWERS", str(tmp_path / "answers.jsonl"))

    item = Item(
        id="gate-stage-1",
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url="https://example.com/gate-stage-1",
        title="Gate stage tagging",
        content="Body text long enough for gate prompts.",
        domain="medical-research",
        collected_at="2026-12-31T00:00:00Z",
    )
    extraction = ExtractionResult(
        item_id=item.id,
        tl_dr="Summary text.",
        custom_fields={"translation": "Translated text."},
    )

    with pytest.raises(AgentAnswerPending):
        G3RelevanceScoring(model="test/model").check(
            item, ["gate"], 30, QualityGateConfig(name="g3", retries=1)
        )
    with pytest.raises(AgentAnswerPending):
        G4FactualConsistency(model="test/model").check(item, extraction)
    with pytest.raises(AgentAnswerPending):
        G5TranslationAccuracy(model="test/model").check(item, extraction)

    stages = [
        json.loads(line)["stage"]
        for line in plan.read_text(encoding="utf-8").splitlines()
        if line
    ]
    assert stages == ["g3", "g4", "g5"]
