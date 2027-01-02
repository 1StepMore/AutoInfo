"""Content + factual review gates under BYOM engine=agent (#1338)."""

from __future__ import annotations

from typing import Any

import pytest

from autoinfo.llm import LLM_ENGINE_ENV, AgentAnswerPending
from autoinfo.output.factual_review import apply_factual_review
from autoinfo.output.review_pass import review_and_repair

_ENTRIES: list[dict[str, Any]] = [
    {
        "title": "Sample entry",
        "summary": "Resumo substantivo da entrada para o teste.",
    }
]


def test_agent_engine_without_key_runs_content_review(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(LLM_ENGINE_ENV, "agent")
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    calls: list[dict[str, Any]] = []

    def _stub_call(*args: Any, **kwargs: Any) -> str:
        calls.append(kwargs)
        raise AgentAnswerPending("req-1", "content_review")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", _stub_call)

    with pytest.raises(AgentAnswerPending):
        review_and_repair("Resumo com TODO.", product_type="DIGEST", language="pt")

    assert len(calls) == 1
    assert calls[0]["task"] == "content_review"


def test_agent_engine_without_key_runs_factual_review(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(LLM_ENGINE_ENV, "agent")
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    calls: list[dict[str, Any]] = []

    def _stub_call(*args: Any, **kwargs: Any) -> str:
        calls.append(kwargs)
        raise AgentAnswerPending("req-2", "factual_review")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", _stub_call)

    with pytest.raises(AgentAnswerPending):
        apply_factual_review(
            "Resumo substantivo sobre a entrada.",
            _ENTRIES,
            product_type="DIGEST",
            language="pt",
        )

    assert len(calls) == 1
    assert calls[0]["task"] == "factual_review"


def test_llm_engine_without_key_skips_content_review(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(LLM_ENGINE_ENV, "llm")
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    def _stub_call(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("review call must not run without a key")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", _stub_call)
    text = "Resumo com TODO."
    assert review_and_repair(text, product_type="DIGEST", language="pt") == (text, [])


def test_llm_engine_without_key_skips_factual_review(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(LLM_ENGINE_ENV, "llm")
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    def _stub_call(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("factual review call must not run without a key")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", _stub_call)
    text = "Resumo substantivo sobre a entrada."
    assert apply_factual_review(
        text, _ENTRIES, product_type="DIGEST", language="pt"
    ) == (text, [])
