"""D3 single-source checks for the AI-H3-1 decision rule registry."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from autoinfo import decision_rules
from autoinfo.decision_rules import DecisionRuleError, clear_cache, load_rule
from autoinfo.models import Item, KBEntry


def _write_registry(directory: Path, *, threshold: float, window_days: int = 30) -> Path:
    payload: dict[str, dict[str, Any]] = {
        "AI-H3-1": {
            "class": "H3",
            "version": 1,
            "clause": "test override",
            "params": {
                "fuzzy_title_threshold": threshold,
                "window_days": window_days,
            },
        }
    }
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "decision_rules.yaml"
    path.write_text(yaml.safe_dump(payload, allow_unicode=True), encoding="utf-8")
    return directory


def _fuzzy_check(title: str, existing_title: str) -> bool:
    from autoinfo.dedup import DedupChecker

    item = Item(
        id="candidate",
        source_name="test",
        source_type="api",
        source_url="",
        title=title,
        content="",
        collected_at="2026-12-20T00:00:00+00:00",
        domain="test",
    )
    entry = KBEntry(
        entry_id="existing",
        title=existing_title,
        domain="test",
        tier="01-Raw",
        source_url="",
        collected_at="2026-12-19T00:00:00+00:00",
    )
    checker = DedupChecker(knowledge_dir=".")
    verdict = checker.check(item, [entry])
    return bool(verdict.get("is_duplicate"))


def test_registry_defaults_match_expected_values() -> None:
    clear_cache()
    rule = load_rule("AI-H3-1")
    assert rule["class"] == "H3"
    assert rule["params"]["fuzzy_title_threshold"] == 0.85
    assert rule["params"]["window_days"] == 30


def test_missing_rule_or_params_fails_fast(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOINFO_DECISION_RULES_DIR", str(tmp_path))
    (tmp_path / "decision_rules.yaml").write_text("OTHER:\n  params: {}\n", encoding="utf-8")
    clear_cache()
    with pytest.raises(DecisionRuleError):
        load_rule("AI-H3-1")
    (tmp_path / "decision_rules.yaml").write_text(
        "AI-H3-1:\n  params:\n    fuzzy_title_threshold: 0.85\n", encoding="utf-8"
    )
    clear_cache()
    with pytest.raises(DecisionRuleError):
        load_rule("AI-H3-1")


def test_behavior_follows_registry_without_code_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    try:
        clear_cache()
        monkeypatch.delenv("AUTOINFO_DECISION_RULES_DIR", raising=False)
        existing = "OpenAI releases GPT-5.2 model update today"
        candidate = "OpenAI releases GPT-6 model update"
        assert _fuzzy_check(candidate, existing) is True

        threshold = 0.999
        _write_registry(tmp_path / "strict", threshold=threshold)
        monkeypatch.setenv("AUTOINFO_DECISION_RULES_DIR", str(tmp_path / "strict"))
        clear_cache()
        assert load_rule("AI-H3-1")["params"]["fuzzy_title_threshold"] == threshold
        assert _fuzzy_check(candidate, existing) is False

        _write_registry(tmp_path / "loose", threshold=0.5)
        monkeypatch.setenv("AUTOINFO_DECISION_RULES_DIR", str(tmp_path / "loose"))
        clear_cache()
        assert load_rule("AI-H3-1")["params"]["fuzzy_title_threshold"] == 0.5
        assert _fuzzy_check(candidate, existing) is True
    finally:
        monkeypatch.undo()
        clear_cache()


def test_no_hardcoded_threshold_literal_in_dedup_and_quality() -> None:
    root = Path(decision_rules.__file__).resolve().parent
    for name in ("dedup.py", "quality.py"):
        lines = (root / name).read_text(encoding="utf-8").splitlines()
        offenders = [
            line
            for line in lines
            if "0.85" in line and not line.lstrip().startswith("#")
        ]
        assert not offenders, f"{name} still contains 0.85 literal: {offenders}"
