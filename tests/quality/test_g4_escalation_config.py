"""G4 retry escalation comes from deployment config, not vendor constants (#1018)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from autoinfo import quality
from autoinfo.config import (
    _DEFAULT_QUALITY_GATES,
    Config,
    LLMConfig,
    QualityGateConfig,
)
from autoinfo.models import ExtractionResult, Item
from autoinfo.quality import G4FactualConsistency


def _fake_config(fallback: list[LLMConfig]) -> Config:
    return Config(
        llm=LLMConfig(
            provider="openai",
            model="primary-model",
            fallback=fallback,
        )
    )


def _install_config(monkeypatch: pytest.MonkeyPatch, config: Config) -> None:
    monkeypatch.setattr("autoinfo.config.get_config_path", lambda: Path("config.yaml"))
    monkeypatch.setattr("autoinfo.config.load_config", lambda _path: config)


def _make_item(item_id: str = "g4-escalation") -> Item:
    return Item(
        id=item_id,
        source_name="pubmed",
        source_type="api",
        source_platform="pubmed",
        source_url=f"https://example.com/{item_id}",
        title="An IVF study",
        content="IVF outcomes improved with time-lapse imaging.",
        content_type="text",
        collected_at="2026-07-15T10:00:00Z",
        language="en",
        domain="medical-research",
        quality_tier=1,
    )


def test_default_g4_config_has_no_retry_models() -> None:
    assert "retry_models" not in _DEFAULT_QUALITY_GATES["G4"]
    assert _DEFAULT_QUALITY_GATES["G4"]["retries"] == 3


def test_resolve_escalation_models_reads_llm_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install_config(
        monkeypatch,
        _fake_config(
            [
                LLMConfig(provider="openai", model="fallback-a"),
                LLMConfig(model="vendor/fallback-b"),
                # Duplicate and the excluded primary must not escalate.
                LLMConfig(provider="openai", model="fallback-a"),
                LLMConfig(provider="openai", model="primary-model"),
            ]
        ),
    )

    assert quality._resolve_escalation_models(exclude="openai/primary-model") == [
        "openai/fallback-a",
        "vendor/fallback-b",
    ]


def test_resolve_escalation_models_inherits_primary_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Empty-provider fallbacks normalize like call_with_fallback (#1018).

    ``resolve_model()`` would default those entries to ``openrouter/``, which
    would send the retry to the wrong provider; the primary provider must be
    inherited instead, and entries equal to the excluded primary dropped.
    """
    _install_config(
        monkeypatch,
        _fake_config(
            [
                LLMConfig(model="fallback-b"),
                LLMConfig(model="primary-model"),
            ]
        ),
    )

    models = quality._resolve_escalation_models(exclude="openai/primary-model")

    assert models == ["openai/fallback-b"]
    assert "openrouter/fallback-b" not in models


def test_resolve_escalation_models_empty_when_unconfigured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install_config(monkeypatch, _fake_config([]))

    assert quality._resolve_escalation_models() == []


def test_g4_check_escalates_through_deployment_fallback(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """An empty gate_config.retry_models escalates via llm.fallback (#1018)."""
    _install_config(
        monkeypatch,
        _fake_config(
            [
                LLMConfig(provider="openai", model="fallback-a"),
                LLMConfig(model="vendor/fallback-b"),
            ]
        ),
    )
    item = _make_item()
    extraction = ExtractionResult(item_id=item.id, tl_dr="IVF outcomes improved.")
    gate_config = QualityGateConfig(name="G4", category="hard", retries=3, action="block")

    def _contradiction(*args: object, **kwargs: object) -> MagicMock:
        response = MagicMock()
        response.choices = [MagicMock()]
        response.choices[0].message.content = json.dumps(
            {"contradiction": True, "explanation": "contradicts the source"}
        )
        return response

    with patch("autoinfo.quality.call_with_fallback", side_effect=_contradiction) as mock_cwf:
        g4 = G4FactualConsistency(model="openai/primary-model", collections_path=tmp_path)
        g4.check(item, extraction, gate_config=gate_config)

    called_models: list[Any] = [call.kwargs["model"] for call in mock_cwf.call_args_list]
    assert called_models == [
        "openai/primary-model",
        "openai/fallback-a",
        "vendor/fallback-b",
        "vendor/fallback-b",
    ]
