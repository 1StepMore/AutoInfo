"""BYOM CLI extras (#1310): unknown engine rejected, env restore, json pending output."""

from __future__ import annotations

import os
from typing import Any
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from autoinfo.cli import _output
from autoinfo.cli import app as main_app
from autoinfo.cli.process import EXIT_PENDING, _byom_env
from autoinfo.cli.process import app as process_app
from autoinfo.llm import BYOM_ANSWERS_ENV, BYOM_PLAN_ENV, LLM_ENGINE_ENV
from autoinfo.process import ProcessResult

runner = CliRunner()


@pytest.fixture(autouse=True)
def _hermetic(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    yield
    _output.set_global_json(False)


def _pending_result(**overrides: Any) -> ProcessResult:
    defaults: dict[str, Any] = {
        "domain": "medical-research",
        "total_items": 1,
        "processed_count": 0,
        "remaining_count": 1,
        "is_complete": False,
        "pending": 1,
    }
    defaults.update(overrides)
    return ProcessResult(**defaults)


def test_byom_env_rejects_unknown_engine() -> None:
    with pytest.raises(ValueError, match="Unknown --engine"):
        with _byom_env("bogus", None, None):
            pass


def test_byom_env_sets_and_restores_previous(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(LLM_ENGINE_ENV, "llm")
    monkeypatch.setenv(BYOM_PLAN_ENV, "old-plan")
    monkeypatch.delenv(BYOM_ANSWERS_ENV, raising=False)

    with _byom_env("agent", "new-plan", "new-answers"):
        assert os.environ[LLM_ENGINE_ENV] == "agent"
        assert os.environ[BYOM_PLAN_ENV] == "new-plan"
        assert os.environ[BYOM_ANSWERS_ENV] == "new-answers"

    assert os.environ[LLM_ENGINE_ENV] == "llm"
    assert os.environ[BYOM_PLAN_ENV] == "old-plan"
    assert BYOM_ANSWERS_ENV not in os.environ


def test_byom_env_keeps_env_paths_when_engine_agent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(LLM_ENGINE_ENV, raising=False)
    monkeypatch.setenv(BYOM_PLAN_ENV, "env-plan")
    monkeypatch.setenv(BYOM_ANSWERS_ENV, "env-answers")

    with _byom_env("agent", None, None):
        assert os.environ[BYOM_PLAN_ENV] == "env-plan"
        assert os.environ[BYOM_ANSWERS_ENV] == "env-answers"

    assert os.environ[BYOM_PLAN_ENV] == "env-plan"
    assert os.environ[BYOM_ANSWERS_ENV] == "env-answers"


def test_byom_env_cli_option_wins_over_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(LLM_ENGINE_ENV, raising=False)
    monkeypatch.setenv(BYOM_PLAN_ENV, "env-plan")
    monkeypatch.setenv(BYOM_ANSWERS_ENV, "env-answers")

    with _byom_env("agent", "cli-plan", "cli-answers"):
        assert os.environ[BYOM_PLAN_ENV] == "cli-plan"
        assert os.environ[BYOM_ANSWERS_ENV] == "cli-answers"


def test_byom_env_falls_back_to_default_paths_when_engine_agent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(LLM_ENGINE_ENV, raising=False)
    monkeypatch.delenv(BYOM_PLAN_ENV, raising=False)
    monkeypatch.delenv(BYOM_ANSWERS_ENV, raising=False)

    with _byom_env("agent", None, None):
        assert os.environ[BYOM_PLAN_ENV].endswith("plan.jsonl")
        assert os.environ[BYOM_ANSWERS_ENV].endswith("answers.jsonl")


def test_pending_with_json_output_echoes_pending_line() -> None:
    with patch(
        "autoinfo.cli.process.run_processing", return_value=_pending_result()
    ):
        result = runner.invoke(process_app, ["--domain", "medical-research", "--json"])

    assert result.exit_code == EXIT_PENDING, result.output
    assert "pending=1" in result.output


def test_pending_with_global_json_exits_4() -> None:
    with patch(
        "autoinfo.cli.process.run_processing", return_value=_pending_result()
    ):
        result = runner.invoke(
            main_app, ["--json", "process", "--domain", "medical-research"]
        )

    assert result.exit_code == EXIT_PENDING, result.output
