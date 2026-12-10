"""#1053: process counts tell the truth about placeholders and degradation.

``kb_entries_created`` keeps its original meaning: every entry written to the
KB, including empty-summary placeholders (they are still stored and still
marked processed — Owner decision 2026-12-09).  The derived
``usable_entries`` property (``kb_entries_created - placeholders``) is what
reports content with a real summary.

G3 falling back to lexical scoring is a degradation, not a failure: it gets
its own ``degraded`` counter and must never appear in ``errors``.
"""

from __future__ import annotations

import json
from contextlib import ExitStack
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from autoinfo.cli.process import app as process_app
from autoinfo.config import Config, LLMConfig
from autoinfo.kb import KBStore
from autoinfo.models import ExtractionResult, Item, KBEntry
from autoinfo.process import ProcessResult, run_processing
from autoinfo.quality import QualityResult


def _item(item_id: str) -> Item:
    return Item(
        id=item_id,
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url=f"https://example.com/{item_id}",
        title=f"Item {item_id}",
        content="Body text long enough for the minimum KB content length.",
        domain="medical-research",
        collected_at="2026-07-20T00:00:00Z",
    )


def _usable(item: Item) -> ExtractionResult:
    return ExtractionResult(
        item_id=item.id,
        title=item.title,
        tl_dr="A real summary.",
        key_points=["A point"],
        entities=[{"name": "IVF", "type": "procedure"}],
        relevance_score=80.0,
    )


def _empty(item: Item) -> ExtractionResult:
    """Same shape ``LLMExtractor.extract`` returns after a swallowed failure."""
    return ExtractionResult(item_id=item.id, title=item.title)


def _run(
    items: list[Item],
    extractions: dict[str, ExtractionResult],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    usable_ids: set[str] | None = None,
    config: Config | None = None,
    extra_patches: tuple[Any, ...] = (),
    **proc_kwargs: Any,
) -> ProcessResult:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
    usable = usable_ids or set()
    store = MagicMock(spec=KBStore)
    store.store_entry.return_value = KBEntry(
        entry_id="stored-entry",
        title="stored",
        domain="medical-research",
    )
    store.list_entries.return_value = []
    store.count_entries.return_value = len(items)

    def _gates(item: Item, *args: Any, **kwargs: Any) -> dict[str, QualityResult]:
        """All deterministic gates pass; G3 fails for non-usable items."""
        g3_passed = item.id in usable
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
                passed=g3_passed,
                score=80.0 if g3_passed else 0.0,
                details={"hidden": False},
            ),
        }

    fake_extractor = MagicMock()
    fake_extractor.extract.side_effect = lambda item, schema=None: extractions[item.id]

    with ExitStack() as stack:
        stack.enter_context(patch("autoinfo.process.load_cached_items", return_value=items))
        stack.enter_context(
            patch(
                "autoinfo.process._read_progress",
                return_value={"last_processed_index": 0, "total_items": len(items)},
            )
        )
        stack.enter_context(patch("autoinfo.process._read_processed_ids", return_value=set()))
        stack.enter_context(patch("autoinfo.process._mark_processed"))
        stack.enter_context(patch("autoinfo.process._write_progress"))
        stack.enter_context(patch("autoinfo.process.run_quality_gates", side_effect=_gates))
        stack.enter_context(patch("autoinfo.process.KBStore", return_value=store))
        stack.enter_context(patch("autoinfo.process.LLMExtractor", return_value=fake_extractor))
        if config is not None:
            stack.enter_context(
                patch("autoinfo.process.get_config_path", return_value=tmp_path / "config.yaml")
            )
            stack.enter_context(patch("autoinfo.process.load_config", return_value=config))
        for extra in extra_patches:
            stack.enter_context(extra)
        return run_processing("medical-research", **proc_kwargs)


def test_all_placeholders_count_as_created_but_not_usable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    items = [_item(f"p{i}") for i in range(3)]
    result = _run(
        items,
        {item.id: _empty(item) for item in items},
        tmp_path,
        monkeypatch,
    )

    # Placeholders are stored, so they count as created (original meaning)…
    assert result.kb_entries_created == 3
    assert result.placeholders == 3
    # …but none of them is usable content.
    assert result.usable_entries == 0
    assert result.extraction_failed == 3
    # An empty extraction is never a gate pass, even when G3 scores it 0 and
    # the threshold lets it through.
    assert result.passed_gates == 0
    # Invariant for this failure shape: every processed item is either a
    # passed item or an error (degradation is not an error).
    assert result.processed_count == result.passed_gates + len(result.errors)


def test_partial_placeholders_split_the_counts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    usable = _item("ok-1")
    broken = [_item("bad-1"), _item("bad-2")]
    items = [usable, *broken]
    result = _run(
        items,
        {usable.id: _usable(usable), **{item.id: _empty(item) for item in broken}},
        tmp_path,
        monkeypatch,
        usable_ids={usable.id},
    )

    assert result.kb_entries_created == 3
    assert result.placeholders == 2
    assert result.usable_entries == 1
    assert result.passed_gates == 1
    assert result.processed_count == result.passed_gates + len(result.errors)


def test_gate_pass_without_usable_extraction_is_not_a_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Gates all pass, extraction is empty: the item is a placeholder, not a pass."""
    item = _item("gates-pass-empty")
    result = _run(
        [item],
        {item.id: _empty(item)},
        tmp_path,
        monkeypatch,
        usable_ids={item.id},  # G3 passes on the empty summary
    )

    assert result.passed_gates == 0
    assert result.placeholders == 1
    assert result.usable_entries == 0
    assert result.processed_count == result.passed_gates + len(result.errors)


def test_all_usable_keeps_todays_counts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    items = [_item(f"ok-{i}") for i in range(3)]
    result = _run(
        items,
        {item.id: _usable(item) for item in items},
        tmp_path,
        monkeypatch,
        usable_ids={item.id for item in items},
    )

    assert result.kb_entries_created == 3
    assert result.placeholders == 0
    assert result.usable_entries == result.kb_entries_created
    assert result.degraded == 0
    assert result.errors == []
    assert result.passed_gates == 3
    assert result.processed_count == result.passed_gates + len(result.errors)


class _DegradingG3:
    """G3 double: raises with a model, succeeds with the lexical fallback."""

    def __init__(self, model: str | None = "", timeout: float | None = None) -> None:
        self.model = model

    def check(self, item: Any, keywords: Any, threshold: int, config: Any) -> QualityResult:
        if self.model:
            raise RuntimeError("G3 LLM exploded")
        return QualityResult(
            gate_name="G3-RelevanceScoring",
            passed=True,
            score=50.0,
            details={"scoring_method": "lexical"},
        )


def test_g3_fallback_counts_as_degraded_not_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = _item("deg-1")
    config = Config(llm=LLMConfig(provider="openrouter", model="deepseek/deepseek-chat"))
    g5_pass = QualityResult(
        gate_name="G5-TranslationAccuracy", passed=True, details={"faithful": True}
    )
    result = _run(
        [item],
        {item.id: _usable(item)},
        tmp_path,
        monkeypatch,
        usable_ids={item.id},
        config=config,
        extra_patches=(
            patch("autoinfo.process.G3RelevanceScoring", _DegradingG3),
            patch("autoinfo.process.check_translation_accuracy", return_value=g5_pass),
        ),
        check_translation=True,
    )

    assert result.degraded == 1
    assert result.errors == []
    assert result.passed_gates == 1
    assert result.per_item_logs[0]["g3_degraded"] is True


def test_cli_json_envelope_has_placeholders_and_degraded() -> None:
    result = ProcessResult(
        domain="medical-research",
        total_items=3,
        processed_count=3,
        kb_entries_created=3,
        placeholders=3,
        degraded=1,
        extraction_failed=3,
        errors=[
            {"item_id": "p0", "error": "empty", "error_type": "ExtractionFailed"},
            {"item_id": "p1", "error": "empty", "error_type": "ExtractionFailed"},
            {"item_id": "p2", "error": "empty", "error_type": "ExtractionFailed"},
        ],
    )
    with patch("autoinfo.cli.process.run_processing", return_value=result):
        res = CliRunner().invoke(process_app, ["--domain", "medical-research", "--json"])

    assert res.exit_code == 2, res.output
    payload = json.loads(res.stdout)
    assert payload["placeholders"] == 3
    assert payload["degraded"] == 1
    # Existing keys keep their names and meanings; usable_entries is new.
    assert payload["kb_entries_created"] == 3
    assert payload["usable_entries"] == 0
    assert payload["extraction_failed"] == 3


def test_human_summary_uses_neutral_wording() -> None:
    result = ProcessResult(
        domain="medical-research",
        total_items=3,
        processed_count=3,
        kb_entries_created=3,
        placeholders=3,
        extraction_failed=3,
        errors=[{"item_id": f"p{i}", "error": "empty"} for i in range(3)],
        duration_s=1.2,
    )
    with (
        patch("autoinfo.cli.process.credential_preflight_block", return_value=None),
        patch("autoinfo.cli.process.run_processing", return_value=result),
    ):
        res = CliRunner().invoke(process_app, ["--domain", "medical-research"])

    assert res.exit_code == 2, res.output
    assert "0 usable KB entries + 3 placeholder(s)" in res.output
    assert "3 item(s) have no usable summary" in res.output
    assert "once the cause is fixed" in res.output
    assert "after fixing credentials" not in res.output
