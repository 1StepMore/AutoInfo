"""`autoinfo --version` must work without a subcommand (issue #1007).

The CLI harness that drives AutoInfo end-to-end asks every binary it manages
"what version are you?", and Typer answered with exit code 2 (missing command)
until this option existed — so the harness could not gate on version at all.
"""

from __future__ import annotations

from typing import Any

import pytest

from autoinfo._version import __version__


@pytest.fixture
def cli_runner() -> Any:
    from typer.testing import CliRunner

    return CliRunner()


def test_version_long_flag_prints_and_exits_zero(cli_runner: Any) -> None:
    from autoinfo.cli import app

    result = cli_runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert __version__ in result.output


def test_version_short_flag_matches(cli_runner: Any) -> None:
    from autoinfo.cli import app

    result = cli_runner.invoke(app, ["-V"])

    assert result.exit_code == 0
    assert __version__ in result.output


def test_version_does_not_swallow_subcommands(cli_runner: Any) -> None:
    """`--version` is eager, but it must not change normal command dispatch."""
    from autoinfo.cli import app

    result = cli_runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "--version" in result.output
