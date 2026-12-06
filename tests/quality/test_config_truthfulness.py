"""Quality-gate configuration must describe real behaviour (AutoInfo#1017).

Two config promises were decorative:

1. ``action: skip`` was accepted (and echoed in ``details["action"]``) but the
   process pipeline only read ``flagged``/``archived``, so a skipped item was
   still stored.  The pipeline now honours ``skip`` before KB storage.
2. ``_DEFAULT_QUALITY_GATES["G5"]`` declared ``retries: 2`` although only G0,
   G3 and G4 have a retry chain (``retry_with_escalation`` call sites).  The
   phantom retries are gone and the validator warns when any other gate
   declares ``retries > 0``.

All LLM calls are mocked — no real API calls are made.
"""

from __future__ import annotations

import logging
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from autoinfo.config import (
    _DEFAULT_QUALITY_GATES,
    Config,
    DomainConfig,
    LLMConfig,
    ProjectConfig,
    QualityGateConfig,
    SourceConfig,
    validate_config,
)
from autoinfo.kb import KBStore
from autoinfo.llm import LLMExtractor
from autoinfo.models import ExtractionResult, Item, KBEntry
from autoinfo.process import ProcessResult, run_processing

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class _RecordingExecutor(ThreadPoolExecutor):
    """Real thread pool that keeps each submitted future for inspection.

    A skipped item is deliberately excluded from ``ProcessResult.per_item_logs``
    (``stats["logged"] = False``, same contract as G0/G4/G7 blocks), so the
    test reads the worker's returned ``item_log`` straight from the future.
    """

    instances: list[_RecordingExecutor] = []

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.futures: list[Future[Any]] = []
        _RecordingExecutor.instances.append(self)

    def submit(self, fn: Any, *args: Any, **kwargs: Any) -> Future[Any]:
        future = super().submit(fn, *args, **kwargs)
        self.futures.append(future)
        return future


def _item(item_id: str, quality_tier: int = 1) -> Item:
    return Item(
        id=item_id,
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url=f"https://example.com/{item_id}",
        title="IVF treatment outcomes",
        content="This is the content about IVF treatment outcomes.",
        content_type="text",
        collected_at="2026-07-15T10:00:00Z",
        language="en",
        domain="medical-research",
        topic_tags=["IVF"],
        quality_tier=quality_tier,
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


def _mock_store(entry: KBEntry | None = None) -> MagicMock:
    store = MagicMock(spec=KBStore)
    store.store_entry.return_value = entry or KBEntry(
        entry_id="skip-e1", title="t", domain="medical-research"
    )
    store.list_entries.return_value = []
    store.store_entities.return_value = {"entities_indexed": 1, "relations_discovered": 0}
    store.count_entries.return_value = 0
    return store


def _run_with_patches(items: list[Item], store: MagicMock, config: Config) -> ProcessResult:
    """Run ``run_processing`` with the standard mock seam for KB + LLM."""
    patches = [
        patch("autoinfo.process.load_cached_items", return_value=items),
        patch("autoinfo.process.get_config_path", return_value=Path("/nonexistent/config.yaml")),
        patch("autoinfo.process.load_config", return_value=config),
        patch("autoinfo.process.KBStore", return_value=store),
        patch(
            "autoinfo.process.ThreadPoolExecutor",
            _RecordingExecutor,
        ),
        patch.object(
            LLMExtractor,
            "extract",
            side_effect=lambda item, schema=None: _extraction(item),  # noqa: ARG005
        ),
    ]
    with ExitStack() as stack:
        for p in patches:
            stack.enter_context(p)
        return run_processing("medical-research")


def _valid_config(gates: dict[str, QualityGateConfig]) -> Config:
    return Config(
        project=ProjectConfig(name="Config truthfulness"),
        llm=LLMConfig(provider="openai", model="gpt-4o-mini", api_key="key"),
        domains=[
            DomainConfig(
                name="d1",
                active=True,
                sources=[SourceConfig(name="s", type="api", url="https://example.com")],
            )
        ],
        quality_gates=gates,
    )


# ---------------------------------------------------------------------------
# (A) action="skip" actually skips storage
# ---------------------------------------------------------------------------


class TestSkipActionSkipsStorage:
    def test_g1_skip_does_not_store_item(
        self, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        """A tier-3 source under ``G1 action: skip`` is not written to the KB."""
        monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
        _RecordingExecutor.instances.clear()
        item = _item("skip-a1", quality_tier=3)
        store = _mock_store()
        config = Config(
            quality_gates={
                "G1-SourceAuthority": QualityGateConfig(
                    name="G1-SourceAuthority",
                    category="soft",
                    action="skip",
                )
            }
        )

        with caplog.at_level(logging.INFO, logger="autoinfo.process"):
            result = _run_with_patches([item], store, config)

        assert store.store_entry.call_count == 0
        assert result.kb_entries_created == 0
        # Skipped items are diagnostics-only, like the G0/G4/G7 block paths.
        assert result.per_item_logs == []

        item_log, stats = _RecordingExecutor.instances[0].futures[0].result()
        assert item_log["status"] == "gate_skipped"
        assert item_log["skip_gate"] == "G1-SourceAuthority"
        assert stats["logged"] is False
        assert "G1-SourceAuthority" in caplog.text
        assert "skip-a1" in caplog.text

    def test_skip_on_a_passing_gate_still_stores(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Passing results echo the configured action — they must not skip.

        G2 annotates a *unique* item with its configured action, so a
        ``skip`` duplicate policy has to keep storing non-duplicates.
        """
        monkeypatch.setenv("AUTOINFO_PROCESS_WORKERS", "1")
        item = _item("skip-a2", quality_tier=1)
        store = _mock_store()
        config = Config(
            quality_gates={
                "G2-Dedup": QualityGateConfig(
                    name="G2-Dedup",
                    category="soft",
                    action="skip",
                    window_days=30,
                )
            }
        )

        result = _run_with_patches([item], store, config)

        assert store.store_entry.call_count == 1
        assert result.kb_entries_created == 1
        assert result.per_item_logs[0]["status"] == "ok"


# ---------------------------------------------------------------------------
# (B) retries config must not lie
# ---------------------------------------------------------------------------


def test_default_g5_has_no_retries() -> None:
    """G5 has no retry chain, so the default config must not claim one."""
    assert "retries" not in _DEFAULT_QUALITY_GATES["G5"]
    assert _DEFAULT_QUALITY_GATES["G5"]["category"] == "soft"
    assert _DEFAULT_QUALITY_GATES["G5"]["action"] == "flag"


@pytest.mark.parametrize("gate_key", ["G5", "G5-TranslationAccuracy"])
def test_retries_warning_for_gate_without_retry_chain(
    gate_key: str, caplog: pytest.LogCaptureFixture
) -> None:
    """``retries > 0`` on G5 warns (both short and canonical long keys)."""
    config = _valid_config(
        {
            gate_key: QualityGateConfig(
                name=gate_key,
                category="soft",
                retries=2,
                action="flag",
            )
        }
    )

    with caplog.at_level(logging.WARNING, logger="autoinfo.config"):
        errors = validate_config(config)

    assert errors == []
    assert any(
        "no retry chain" in record.message and "G5" in record.message for record in caplog.records
    ), caplog.text


@pytest.mark.parametrize("gate_key", ["G0", "G3", "G4", "G4-SummaryFactual"])
def test_no_warning_for_gates_with_retry_chain(
    gate_key: str, caplog: pytest.LogCaptureFixture
) -> None:
    """Gates that do retry must not produce the warning (no false positive)."""
    config = _valid_config(
        {
            gate_key: QualityGateConfig(
                name=gate_key,
                category="hard" if gate_key.startswith("G0") else "soft",
                retries=2,
                action="block" if gate_key.startswith("G0") else "archive",
            )
        }
    )

    with caplog.at_level(logging.WARNING, logger="autoinfo.config"):
        errors = validate_config(config)

    assert errors == []
    assert "no retry chain" not in caplog.text
