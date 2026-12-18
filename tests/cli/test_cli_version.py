"""#1085 — the CLI exposes its version via ``--version`` and ``version``.

Cross-repo consistency: every sibling product answers ``--version``; AutoInfo
used to exit rc=2 for both forms. The expected string is derived from the
installed distribution metadata at test time (never hard-coded), so a version
bump cannot silently desynchronize the CLI from the package.
"""

from __future__ import annotations

from importlib.metadata import version as dist_version

from typer.testing import CliRunner

from autoinfo.cli import app

runner = CliRunner()


def _expected() -> str:
    return f"autoinfo {dist_version('autoinfo')}"


def test_version_option_exits_zero() -> None:
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0, result.output
    assert result.output.strip() == _expected()


def test_version_subcommand_exits_zero() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0, result.output
    assert result.output.strip() == _expected()


def test_help_lists_version_subcommand() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0, result.output
    assert "version" in result.output
