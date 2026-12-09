"""#1051 — missing-required-argument leaves exit with rc=2 (usage error).

Bare invocation of these leaves used to exit rc=1, inconsistent with the 68
typer-native missing-argument leaves (rc=2). Owner approved full alignment to
rc=2 (issue #1051, plan A). Environment-type failures (no config, no TTY) are
NOT covered here and must stay rc=1 — see ``test_environment_errors_stay_rc1``.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from autoinfo.cli import app as main_app


@pytest.fixture()
def runner() -> CliRunner:
    return CliRunner()


MISSING_ARG_CASES: list[list[str]] = [
    ["collect"],
    ["billing", "create-free"],
    ["output", "report"],
    ["output", "sitemap"],
    ["cefr", "batch"],
    ["agent-callback", "add"],
    ["agent-callback", "remove"],
]


@pytest.mark.parametrize("argv", MISSING_ARG_CASES, ids=lambda argv: " ".join(argv))
def test_missing_required_argument_exits_2(runner: CliRunner, argv: list[str]) -> None:
    """Each leaf that owns a required option exits rc=2 when it is absent."""
    result = runner.invoke(main_app, argv)

    assert result.exit_code == 2, result.output


def test_environment_errors_stay_rc1(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Environment-type failures keep rc=1 — only missing-arg leaves moved to 2.

    ``status`` / ``output export`` exit rc=1 only when no configuration exists;
    isolate the test from the repo's own ``.autoinfo/config.yaml`` via a clean
    cwd + HOME. ``doctor`` (also rc=1 in a clean room) probes the LLM chain and
    is verified by the live CLI acceptance run, not here.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))

    for argv in (
        ["status"],
        ["output", "export"],
    ):
        result = runner.invoke(main_app, argv)

        assert result.exit_code == 1, f"{argv}: {result.output}"
        assert "No configuration found" in result.output
