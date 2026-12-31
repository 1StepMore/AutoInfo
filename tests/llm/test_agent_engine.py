"""BYOM engine=agent answer source at the single LLM choke point (#1310)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from autoinfo.config import Config, LLMConfig
from autoinfo.llm import (
    AgentAnswerPending,
    LLMExtractor,
    agent_req_id,
    call_with_fallback,
    resolve_llm_engine,
)


def _agent_config() -> Config:
    return Config(llm=LLMConfig(provider="stub-provider", model="stub-model", engine="agent"))


def test_engine_defaults_to_agent_and_config_parses_llm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("AUTOINFO_LLM_ENGINE", raising=False)
    assert resolve_llm_engine(Config()) == "agent"
    assert resolve_llm_engine(_agent_config()) == "agent"
    assert resolve_llm_engine(Config(llm=LLMConfig(engine="llm"))) == "llm"


def test_req_id_is_stable_and_ignores_model() -> None:
    messages = [{"role": "user", "content": "hello"}]
    first = agent_req_id(messages, max_tokens=100, temperature=0.1, json_mode=True)
    second = agent_req_id(list(messages), max_tokens=100, temperature=0.1, json_mode=True)
    other_params = agent_req_id(messages, max_tokens=200, temperature=0.1, json_mode=True)
    assert first == second
    assert first != other_params


def test_miss_appends_plan_and_raises_pending(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AUTOINFO_LLM_ENGINE", raising=False)
    plan = tmp_path / "plan.jsonl"
    answers = tmp_path / "answers.jsonl"
    monkeypatch.setenv("AUTOINFO_BYOM_PLAN", str(plan))
    monkeypatch.setenv("AUTOINFO_BYOM_ANSWERS", str(answers))

    with patch.object(
        LLMExtractor,
        "_get_litellm",
        side_effect=AssertionError("network must not be touched in engine=agent"),
    ):
        with pytest.raises(AgentAnswerPending) as excinfo:
            call_with_fallback(
                messages=[{"role": "user", "content": "hi"}],
                max_tokens=128,
                temperature=0.1,
                json_mode=True,
                task="extraction",
                config=_agent_config(),
            )
        # second identical miss must not duplicate the plan row
        with pytest.raises(AgentAnswerPending):
            call_with_fallback(
                messages=[{"role": "user", "content": "hi"}],
                max_tokens=128,
                temperature=0.1,
                json_mode=True,
                task="extraction",
                config=_agent_config(),
            )

    rows = [json.loads(line) for line in plan.read_text(encoding="utf-8").splitlines() if line]
    assert len(rows) == 1
    row = rows[0]
    assert row["req_id"] == excinfo.value.req_id
    assert row["stage"] == "extraction"
    assert row["messages"] == [{"role": "user", "content": "hi"}]
    assert row["params"] == {"max_tokens": 128, "temperature": 0.1, "json_mode": True}


def test_hit_returns_equivalent_response(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AUTOINFO_LLM_ENGINE", raising=False)
    plan = tmp_path / "plan.jsonl"
    answers = tmp_path / "answers.jsonl"
    monkeypatch.setenv("AUTOINFO_BYOM_PLAN", str(plan))
    monkeypatch.setenv("AUTOINFO_BYOM_ANSWERS", str(answers))

    messages = [{"role": "user", "content": "hi"}]
    req_id = agent_req_id(messages, max_tokens=128, temperature=0.1, json_mode=False)
    answers.write_text(
        json.dumps({"req_id": req_id, "text": '{"ok": true}'}) + "\n",
        encoding="utf-8",
    )

    mock_lm = MagicMock()
    mock_lm.completion.side_effect = AssertionError("network must not be touched")
    with patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm):
        response = call_with_fallback(
            messages=messages,
            max_tokens=128,
            temperature=0.1,
            json_mode=False,
            config=_agent_config(),
        )

    assert response.choices[0].message.content == '{"ok": true}'
    assert response.choices[0].finish_reason == "stop"
    assert response.usage.total_tokens == 0
    assert not plan.exists()


def test_explicit_llm_engine_still_uses_litellm(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AUTOINFO_LLM_ENGINE", raising=False)
    monkeypatch.setenv("AUTOINFO_BYOM_PLAN", str(tmp_path / "plan.jsonl"))
    mock_lm = MagicMock()
    mock_lm.completion.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="live"))]
    )
    config = Config(
        llm=LLMConfig(
            provider="stub-provider",
            model="stub-model",
            base_url="https://stub.invalid",
            api_key="stub-key",
            engine="llm",
        )
    )
    with patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm):
        response = call_with_fallback(
            messages=[{"role": "user", "content": "hi"}],
            config=config,
        )

    assert mock_lm.completion.call_count == 1
    assert response.choices[0].message.content == "live"
