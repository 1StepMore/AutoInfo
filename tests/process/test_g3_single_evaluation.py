"""Regression tests for issue #1019 — G3 is evaluated exactly once per item.

In concurrent mode the post-extraction G3 owns the gate; the serial
``run_quality_gates`` call must skip it (``skip_gates``) instead of computing a
throwaway lexical score, popping it, and then paying the LLM cost again.  In
serial mode G3 runs once via ``run_quality_gates``.

All LLM-backed gates are mocked — no real API calls are made.
"""

from __future__ import annotations

import tempfile
from contextlib import ExitStack
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from autoinfo.config import Config
from autoinfo.kb import KBStore
from autoinfo.llm import LLMExtractor
from autoinfo.models import ExtractionResult, Item, KBEntry
from autoinfo.process import run_processing
from autoinfo.quality import G3RelevanceScoring, QualityResult, run_quality_gates

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _item(item_id: str = "g3-item") -> Item:
    return Item(
        id=item_id,
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url=f"https://example.com/{item_id}",
        title="First test article about IVF",
        content="This is the content about IVF treatment outcomes.",
        content_type="text",
        collected_at="2026-07-15T10:00:00Z",
        language="en",
        domain="medical-research",
        topic_tags=["IVF"],
        quality_tier=1,
        raw_data={},
    )


def _extraction(item: Item) -> ExtractionResult:
    return ExtractionResult(
        item_id=item.id,
        title=item.title,
        # Non-empty tl_dr is required for the concurrent G4/G3 phase.
        tl_dr="A summary.",
        key_points=["A key point"],
        entities=[{"name": "IVF", "type": "procedure"}],
        relevance_score=80.0,
    )


def _entry() -> KBEntry:
    return KBEntry(entry_id="g3-entry", title="t", domain="medical-research")


def _mock_store(entry: KBEntry) -> MagicMock:
    store = MagicMock(spec=KBStore)
    store.store_entry.return_value = entry
    store.list_entries.return_value = []
    store.store_entities.return_value = {"entities_indexed": 1, "relations_discovered": 0}
    store.count_entries.return_value = 5
    return store


def _g3_pass() -> QualityResult:
    return QualityResult(gate_name="G3-RelevanceScoring", passed=True, score=80.0, details={})


def _g4_pass() -> QualityResult:
    return QualityResult(gate_name="G4-SummaryFactual", passed=True, details={})


def _counting_g3_check(calls: list[dict[str, Any]]) -> Any:
    """Replace ``G3RelevanceScoring.check`` with a counting stub."""

    def _check(
        self: G3RelevanceScoring,
        ctx: Any = None,
        *args: Any,
        **kwargs: Any,
    ) -> QualityResult:
        calls.append({"self": self, "ctx": ctx, "args": args, "kwargs": kwargs})
        return _g3_pass()

    return _check


def _run_with_patches(
    monkeypatch: pytest.MonkeyPatch,
    item: Item,
    store: MagicMock,
    *extra_patches: Any,
    **proc_kwargs: Any,
) -> Any:
    """Run ``run_processing`` with the standard KB/LLM mock seam."""
    with ExitStack() as stack:
        cfg_root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        cfg_dir = cfg_root / ".autoinfo"
        cfg_dir.mkdir(parents=True)
        cfg_path = cfg_dir / "config.yaml"
        cfg_path.write_text(
            "project:\n  name: G3 Single Evaluation Test\n"
            "llm:\n  provider: openrouter\n  model: deepseek/deepseek-chat\n",
            encoding="utf-8",
        )
        patches = [
            patch("autoinfo.process.load_cached_items", return_value=[item]),
            patch(
                "autoinfo.process.get_config_path",
                return_value=Path("/nonexistent/config.yaml"),
            ),
            patch("autoinfo.process.load_config", return_value=Config()),
            patch("autoinfo.process.KBStore", return_value=store),
            patch.object(
                LLMExtractor,
                "extract",
                side_effect=lambda it, schema=None: _extraction(it),  # noqa: ARG005
            ),
            patch("autoinfo.config.get_config_path", return_value=cfg_path),
            *extra_patches,
        ]
        for p in patches:
            stack.enter_context(p)
        return run_processing("medical-research", **proc_kwargs)


# ---------------------------------------------------------------------------
# Direct orchestrator behaviour
# ---------------------------------------------------------------------------


class TestSkipGates:
    def test_skip_gates_omits_gate_and_result(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """``skip_gates`` neither runs nor reports the skipped gate."""
        calls: list[dict[str, Any]] = []
        monkeypatch.setattr(G3RelevanceScoring, "check", _counting_g3_check(calls))

        results = run_quality_gates(
            _item(),
            context={"topic_keywords": ["IVF"], "threshold": 30},
            skip_gates={"G3-RelevanceScoring"},
        )

        assert "G3-RelevanceScoring" not in results
        assert calls == []
        # The remaining deterministic gates still ran.
        assert "G0-SchemaIntegrity" in results


# ---------------------------------------------------------------------------
# One G3 evaluation per item
# ---------------------------------------------------------------------------


class TestG3SingleEvaluation:
    def test_concurrent_mode_calls_g3_once(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Concurrent G3 (check_factual + tl_dr) evaluates the item once."""
        calls: list[dict[str, Any]] = []
        monkeypatch.setattr(G3RelevanceScoring, "check", _counting_g3_check(calls))

        mock_g4 = MagicMock()
        mock_g4.return_value.check.return_value = _g4_pass()

        item = _item("g3-concurrent")
        store = _mock_store(_entry())
        monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")

        result = _run_with_patches(
            monkeypatch,
            item,
            store,
            patch("autoinfo.process.G4FactualConsistency", mock_g4),
            check_factual=True,
        )

        assert result.kb_entries_created == 1
        assert len(calls) == 1, (
            f"G3RelevanceScoring.check called {len(calls)}× in concurrent mode "
            "(expected exactly 1)"
        )

    def test_serial_mode_calls_g3_once(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Serial G3 (no concurrent switches) evaluates the item once."""
        calls: list[dict[str, Any]] = []
        monkeypatch.setattr(G3RelevanceScoring, "check", _counting_g3_check(calls))

        item = _item("g3-serial")
        store = _mock_store(_entry())
        monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")

        result = _run_with_patches(monkeypatch, item, store)

        assert result.kb_entries_created == 1
        assert len(calls) == 1, (
            f"G3RelevanceScoring.check called {len(calls)}× in serial mode "
            "(expected exactly 1)"
        )
