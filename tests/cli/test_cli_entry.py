"""Tests for the ``python -m autoinfo.cli`` module entry point (issue #137).

The ``autoinfo`` console script (pyproject ``[project.scripts] autoinfo =
"autoinfo.cli:app"``) is the primary entry point. ``python -m autoinfo.cli``
must behave identically; this guards against regressions of the module entry
(e.g. the file being removed or the guard being dropped).
"""

from __future__ import annotations

import inspect
import os
import subprocess
import sys
from pathlib import Path

import pytest

import autoinfo.cli.__main__ as cli_main
from autoinfo.cli import app as cli_app
from tests._ansi import strip_ansi


def _console_script(name: str) -> Path:
    """绝对路径：与当前解释器同目录的 console script。

    不能走 PATH（#993）：机器上可能还装着同一脚本的其它副本（编辑器 venv、
    Hermes runtime venv、``pip install --user`` 等），一旦 ``autoinfo`` 命中
    那一份，比较的就是两个**不同安装**的 help 渲染（不同 typer 版本带不带
    ``<bool>`` 类型列），会稳定假红。``sys.executable`` 指向被测 venv，
    它的同目录就是该 venv 的 scripts 目录。
    """
    suffix = ".exe" if os.name == "nt" else ""
    return Path(sys.executable).parent / f"{name}{suffix}"



def test_main_module_imports_cleanly() -> None:
    """``import autoinfo.cli.__main__`` succeeds."""
    assert cli_main is not None


def test_main_module_uses_name_main_guard() -> None:
    """The module entry runs the app only under ``__main__`` (no side effects on import)."""
    source = inspect.getsource(cli_main)
    assert 'if __name__ == "__main__":' in source
    assert "app()" in source


def test_main_module_app_is_cli_app() -> None:
    """``__main__`` imports the same Typer app as the console script."""
    assert cli_main.app is cli_app


def test_python_m_autoinfo_cli_help_exit_zero() -> None:
    """``python -m autoinfo.cli --help`` exits 0 and prints usage."""
    result = subprocess.run(
        [sys.executable, "-m", "autoinfo.cli", "--help"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert "Usage" in strip_ansi(result.stdout)


def _normalize_help(text: str) -> list[str]:
    """Normalize rich help output for comparison.

    ``python -m autoinfo.cli`` is longer than ``autoinfo``, so rich pads
    every line of the panel to the wider invocation's width. Normalize the
    invocation name and strip trailing padding so both outputs compare equal.
    ANSI styling is removed first: rich's escape sequences wrap the panel
    padding, which would otherwise make ``rstrip()`` no-ops and the two
    renderings compare unequal when the environment forces color output.
    """
    normalized: list[str] = []
    for line in strip_ansi(text).splitlines():
        line = line.replace("python -m autoinfo.cli", "autoinfo")
        normalized.append(line.rstrip())
    return normalized


@pytest.mark.skipif(
    not _console_script("autoinfo").is_file(),
    reason="autoinfo console script not installed next to the running interpreter",
)
def test_python_m_matches_console_script_help() -> None:
    """Module entry help is identical to the console script (same Typer app)."""
    module = subprocess.run(
        [sys.executable, "-m", "autoinfo.cli", "--help"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    script = subprocess.run(
        [str(_console_script("autoinfo")), "--help"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert module.returncode == 0, module.stderr
    assert script.returncode == 0, script.stderr
    assert _normalize_help(module.stdout) == _normalize_help(script.stdout)


def test_python_m_autoinfo_cli_lists_subcommands() -> None:
    """``python -m autoinfo.cli`` exposes the expected top-level commands."""
    result = subprocess.run(
        [sys.executable, "-m", "autoinfo.cli", "--help"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0
    for cmd in ("collect", "process", "doctor", "kb", "output"):
        assert cmd in strip_ansi(result.stdout)
