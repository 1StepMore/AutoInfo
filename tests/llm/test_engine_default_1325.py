"""Issue #1325: engine=agent is the default; litellm is an optional extra."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from autoinfo.config import Config, LLMConfig
from autoinfo.llm import (
    LLM_EXTRA_MISSING_MESSAGE,
    MissingLLMExtraError,
    call_with_fallback,
    litellm_available,
    resolve_llm_engine,
)
from autoinfo.process import credential_preflight_block

runner = CliRunner()


@pytest.fixture(autouse=True)
def _clear_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("AUTOINFO_LLM_ENGINE", raising=False)
    monkeypatch.delenv("AUTOINFO_BYOM_PLAN", raising=False)
    monkeypatch.delenv("AUTOINFO_BYOM_ANSWERS", raising=False)


def _llm_config() -> Config:
    return Config(llm=LLMConfig(engine="llm"))


def test_default_engine_is_agent() -> None:
    assert resolve_llm_engine(None, None) == "agent"
    assert resolve_llm_engine(Config(), None) == "agent"


def test_config_override_selects_llm() -> None:
    assert resolve_llm_engine(_llm_config(), None) == "llm"


def test_env_override_selects_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOINFO_LLM_ENGINE", "llm")
    assert resolve_llm_engine(Config(), None) == "llm"


def test_explicit_arg_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOINFO_LLM_ENGINE", "agent")
    assert resolve_llm_engine(_llm_config(), "llm") == "llm"
    monkeypatch.setenv("AUTOINFO_LLM_ENGINE", "llm")
    assert resolve_llm_engine(Config(), "agent") == "agent"


def test_missing_litellm_raises_friendly_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("AUTOINFO_FAKE_LLM", raising=False)
    monkeypatch.setitem(sys.modules, "litellm", None)

    assert litellm_available() is False
    with pytest.raises(MissingLLMExtraError) as excinfo:
        call_with_fallback(
            messages=[{"role": "user", "content": "hi"}],
            config=_llm_config(),
            engine="llm",
        )
    assert LLM_EXTRA_MISSING_MESSAGE in str(excinfo.value)
    assert "pip install autoinfo[llm]" in str(excinfo.value)


def test_preflight_reports_missing_extra_for_llm_engine(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "litellm", None)
    cfg_path = tmp_path / "config.yaml"
    with (
        patch("autoinfo.process.get_config_path", return_value=cfg_path),
        patch("autoinfo.process.load_config", return_value=_llm_config()),
        patch("autoinfo.process.load_cached_items", return_value=[MagicMock()]),
    ):
        result = credential_preflight_block("medical-research")

    assert result is not None
    assert result.credential_blocked is True
    assert result.blocked_reason == LLM_EXTRA_MISSING_MESSAGE


def test_process_help_shows_agent_default() -> None:
    from autoinfo.cli.process import app as process_app

    result = runner.invoke(process_app, ["--help"])
    assert result.exit_code == 0, result.output
    assert "'agent' (default" in result.output
    assert "'llm' (default" not in result.output


def test_doctor_reports_agent_engine_without_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from autoinfo import doctor as doctor_module
    from autoinfo.cli.doctor import _print_human

    cfg_path = tmp_path / "config.yaml"
    cfg_path.write_text("# synthetic config\n", encoding="utf-8")
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with (
        patch.object(doctor_module, "get_config_path", return_value=cfg_path),
        patch.object(doctor_module, "load_config", return_value=Config()),
        patch.object(doctor_module, "validate_config", return_value=[]),
    ):
        result = doctor_module.run_doctor(probe_llm=False, probe_sources=False)

    assert result["llm"]["engine"] == "agent"
    assert result["llm"]["status"] == "ok"
    _print_human(result)
