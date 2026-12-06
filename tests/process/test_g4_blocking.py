"""Regression tests for issue #1027 — G4 must fail closed.

G4 (``G4FactualConsistency``) is a HARD gate and the KB write is irreversible.
Historically two paths let a non-pass verdict through to storage:

1. the single-call (``retries=0``) contradiction path returned
   ``passed=False`` without ``details["action"] == "block"``, and
   ``process._process_item`` only blocked on that field; and
2. a well-formed JSON body with no ``contradiction`` key defaulted to
   ``False`` → the gate returned ``passed=True``.

Now: only an explicit "no contradiction" verdict may be stored.  A
contradiction, a missing verdict field, and an exception all block storage
(``judged=False`` for the latter two keeps the #195 NOT_JUDGED semantics).
The retry path is unchanged: when retries are configured and a later attempt
returns an explicit "no contradiction", the item is stored normally.

All LLM calls are mocked — no real API calls are made.
"""

from __future__ import annotations

import tempfile
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

import autoinfo.process as process_module
from autoinfo.config import Config, QualityGateConfig
from autoinfo.kb import KBStore
from autoinfo.llm import LLMExtractor
from autoinfo.models import ExtractionResult, Item, KBEntry
from autoinfo.process import ProcessResult, run_processing
from autoinfo.quality import G4FactualConsistency, QualityResult

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _item(item_id: str = "g4-failopen") -> Item:
    return Item(
        id=item_id,
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url=f"https://example.com/{item_id}",
        title="An IVF study with a summary",
        content="IVF success rates improve with time-lapse imaging in this trial.",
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
        tl_dr="A summary.",
        key_points=["A key point"],
        entities=[{"name": "IVF", "type": "procedure"}],
        relevance_score=80.0,
    )


def _quality_all_pass() -> dict[str, QualityResult]:
    return {
        "G0-SchemaIntegrity": QualityResult(
            gate_name="G0-SchemaIntegrity", passed=True, details={}
        ),
        "G1-SourceAuthority": QualityResult(
            gate_name="G1-SourceAuthority", passed=True, details={}
        ),
        "G1-TosCompliance": QualityResult(gate_name="G1-TosCompliance", passed=True, details={}),
        "G2-Dedup": QualityResult(
            gate_name="G2-Dedup", passed=True, details={"is_duplicate": False}
        ),
        "G3-RelevanceScoring": QualityResult(
            gate_name="G3-RelevanceScoring", passed=True, score=80.0, details={}
        ),
    }


def _mock_store() -> MagicMock:
    store = MagicMock(spec=KBStore)
    store.store_entry.return_value = KBEntry(
        entry_id="g4-failopen-entry",
        title="t",
        domain="medical-research",
    )
    store.list_entries.return_value = []
    store.store_entities.return_value = {"entities_indexed": 1, "relations_discovered": 0}
    store.count_entries.return_value = 5
    return store


def _g4_config(retries: int) -> Config:
    return Config(
        quality_gates={
            "G4-SummaryFactual": QualityGateConfig(
                name="G4-SummaryFactual", category="hard", retries=retries
            )
        }
    )


def _llm_response(payload: dict[str, Any]) -> SimpleNamespace:
    import json

    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))]
    )


def _run(
    item: Item,
    store: MagicMock,
    config: Config,
    *extra_patches: Any,
) -> ProcessResult:
    """Run ``run_processing`` with the standard KB/LLM/config mock seam."""
    with ExitStack() as stack:
        cfg_root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        cfg_dir = cfg_root / ".autoinfo"
        cfg_dir.mkdir(parents=True)
        cfg_path = cfg_dir / "config.yaml"
        cfg_path.write_text(
            "project:\n  name: G4 Fail-Closed Test\n"
            "llm:\n  provider: openrouter\n  model: deepseek/deepseek-chat\n",
            encoding="utf-8",
        )
        patches = [
            patch("autoinfo.process.load_cached_items", return_value=[item]),
            patch(
                "autoinfo.process.get_config_path",
                return_value=Path("/nonexistent/config.yaml"),
            ),
            patch("autoinfo.process.load_config", return_value=config),
            patch("autoinfo.process.run_quality_gates", return_value=_quality_all_pass()),
            patch("autoinfo.process.KBStore", return_value=store),
            patch.object(
                LLMExtractor,
                "extract",
                side_effect=lambda it, schema=None: _extraction(it),  # noqa: ARG005
            ),
            # Judgment-gate model resolution (issue #195) reads this seam.
            patch("autoinfo.config.get_config_path", return_value=cfg_path),
            *extra_patches,
        ]
        for p in patches:
            stack.enter_context(p)
        return run_processing("medical-research", check_factual=True)


def _assert_not_stored(store: MagicMock, store_entry: MagicMock) -> None:
    store_entry.assert_not_called()
    store.store_entry.assert_not_called()


# ---------------------------------------------------------------------------
# (1) Single-call contradiction (retries=0): no action field, still blocks
# ---------------------------------------------------------------------------


def test_single_call_contradiction_blocks_storage(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
    item = _item("g4-single-contradiction")
    store = _mock_store()

    with patch("autoinfo.process._store_entry_with_retry") as store_entry:
        result = _run(
            item,
            store,
            _g4_config(retries=0),
            patch(
                "autoinfo.quality.call_with_fallback",
                return_value=_llm_response(
                    {"contradiction": True, "explanation": "Summary flips the finding."}
                ),
            ),
        )

    _assert_not_stored(store, store_entry)
    assert result.kb_entries_created == 0
    assert result.per_item_logs == []
    assert result.errors == []


# ---------------------------------------------------------------------------
# (2) Missing contradiction field: not judged, still blocks
# ---------------------------------------------------------------------------


def test_missing_contradiction_field_is_not_judged_and_blocks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
    item = _item("g4-missing-field")
    store = _mock_store()

    captured: dict[str, QualityResult] = {}
    real_check = G4FactualConsistency.check

    def spy(self: G4FactualConsistency, ctx: Any = None, *args: Any, **kwargs: Any) -> Any:
        outcome = real_check(self, ctx, *args, **kwargs)
        captured["result"] = outcome
        return outcome

    monkeypatch.setattr(G4FactualConsistency, "check", spy)

    with patch("autoinfo.process._store_entry_with_retry") as store_entry:
        result = _run(
            item,
            store,
            _g4_config(retries=0),
            patch(
                "autoinfo.quality.call_with_fallback",
                return_value=_llm_response({"explanation": "No verdict field here."}),
            ),
        )

    g4 = captured["result"]
    assert g4.passed is False
    assert g4.judged is False
    assert g4.details["contradiction"] is None
    assert g4.details["action"] == "block"

    _assert_not_stored(store, store_entry)
    assert result.kb_entries_created == 0
    assert result.per_item_logs == []


# ---------------------------------------------------------------------------
# (3) check() raises: passed=False, not judged, still blocks
# ---------------------------------------------------------------------------


def test_g4_check_exception_is_not_judged_and_blocks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
    item = _item("g4-check-raises")
    store = _mock_store()

    created: list[QualityResult] = []
    real_quality_result = process_module.QualityResult

    def record_quality_result(*args: Any, **kwargs: Any) -> QualityResult:
        outcome = real_quality_result(*args, **kwargs)
        created.append(outcome)
        return outcome

    def raising_check(*args: Any, **kwargs: Any) -> Any:  # noqa: ARG001
        raise RuntimeError("G4 crashed before judging")

    monkeypatch.setattr(process_module, "QualityResult", record_quality_result)
    monkeypatch.setattr(G4FactualConsistency, "check", raising_check)

    with patch("autoinfo.process._store_entry_with_retry") as store_entry:
        result = _run(item, store, _g4_config(retries=0))

    fallbacks = [r for r in created if r.gate_name == "G4-SummaryFactual"]
    assert fallbacks, "G4 exception fallback result was never constructed"
    assert fallbacks[0].passed is False
    assert fallbacks[0].judged is False

    _assert_not_stored(store, store_entry)
    assert result.kb_entries_created == 0
    assert result.per_item_logs == []


# ---------------------------------------------------------------------------
# (4) Retry path unchanged: a later explicit "no contradiction" still stores
# ---------------------------------------------------------------------------


def test_retry_path_eventual_pass_is_stored(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
    item = _item("g4-retry-pass")
    store = _mock_store()

    responses = [
        _llm_response({"contradiction": True, "explanation": "First pass flags it."}),
        _llm_response({"contradiction": False, "explanation": "Re-evaluation: matches."}),
    ]

    result = _run(
        item,
        store,
        _g4_config(retries=2),
        patch("autoinfo.quality.call_with_fallback", side_effect=responses),
    )

    # Stored through the normal path, and the gate recorded the retry.
    assert result.kb_entries_created == 1
    assert result.per_item_logs[0]["status"] == "ok"
    g4 = store.store_entry.call_args.args[2]["G4-SummaryFactual"]
    assert g4.passed is True
    assert g4.details.get("contradiction") is False
    assert g4.details.get("retry_count") == 1
