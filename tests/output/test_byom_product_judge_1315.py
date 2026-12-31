"""Product judge under BYOM engine=agent (#1315)."""

from __future__ import annotations

from typing import Any

import pytest

from autoinfo.llm import LLM_ENGINE_ENV, AgentAnswerPending
from autoinfo.output.gates import _run_product_judge


def test_agent_engine_without_key_raises_pending(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(LLM_ENGINE_ENV, "agent")
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    calls: list[dict[str, Any]] = []

    def _stub_call(*args: Any, **kwargs: Any) -> str:
        calls.append(kwargs)
        raise AgentAnswerPending("req-1", "product_judge")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", _stub_call)

    with pytest.raises(AgentAnswerPending):
        _run_product_judge("body", "markdown", "PROCESSED")

    assert len(calls) == 1
    assert calls[0]["task"] == "product_judge"


def test_llm_engine_without_key_fails_open(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(LLM_ENGINE_ENV, raising=False)
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    def _stub_call(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("judge call must not run without a key")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", _stub_call)

    assert _run_product_judge("body", "markdown", "PROCESSED") == (True, "")
