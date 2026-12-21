"""B3 thin shell: 9 visible human-facing entries, every other group hidden.

Hidden means "not advertised", never "removed": each hidden group keeps its
registration and stays callable by name (old scripts keep working), so the
derived ``cli_groups`` fact remains 31.
"""

from __future__ import annotations

import pytest

from autoinfo.cli import app
from tests._ansi import strip_ansi

#: The 9 human-facing entries advertised by default ``autoinfo --help``.
VISIBLE = (
    "init",
    "collect",
    "process",
    "status",
    "kb",
    "output",
    "doctor",
    "serve",
    "version",
)

#: Groups registered with ``hidden=True`` (callable, just not advertised).
HIDDEN_GROUPS = (
    "sources",
    "topics",
    "topic-group",
    "domain",
    "audit",
    "billing",
    "cefr",
    "clean",
    "email",
    "cron",
    "summaries",
    "keywords",
    "knowledge",
    "cost",
    "enduser",
    "portal",
    "trace",
    "validate",
    "validate-restore",
    "validation",
    "import-kb",
    "query-collected",
    "alert-rules",
    "agent-callback",
    "mvp",
)


def _command_names(help_text: str) -> set[str]:
    """First-column names from the Commands table of a Typer/Rich help page.

    Descriptions may mention a group's name in prose (collect's help says
    "configured sources", sources' help says "domains"), so presence checks
    must look at the table's first column instead of raw substrings.
    """
    names: set[str] = set()
    for line in strip_ansi(help_text).splitlines():
        if not line.startswith("│"):
            continue
        body = line[1:]
        # Entry rows are ``│ name  description``; wrapped description lines
        # have a blank first column and start with the column padding.
        if body.startswith(" ") and not body.startswith("  "):
            names.add(body.strip().split(" ", 1)[0])
    return names


def test_default_help_shows_only_the_nine_visible_entries() -> None:
    from typer.testing import CliRunner

    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0, result.output

    names = _command_names(result.stdout)
    assert names & set(VISIBLE) == set(VISIBLE), f"missing visible entries in {sorted(names)}"
    assert not (names & set(HIDDEN_GROUPS)), f"hidden groups leaked: {names & set(HIDDEN_GROUPS)}"
    # `gov` is a hidden command, not a group.
    assert "gov" not in names


@pytest.mark.parametrize("entry", ["sources", "topics", "domain", "validate", "mvp", "gov"])
def test_hidden_entry_stays_callable(entry: str) -> None:
    """Hidden != removed: the entry still answers its own ``--help``."""
    from typer.testing import CliRunner

    result = CliRunner().invoke(app, [entry, "--help"])
    assert result.exit_code == 0, result.output
    assert "Usage:" in strip_ansi(result.stdout)


def test_sources_list_help_still_works() -> None:
    """A hidden group's subcommand keeps its full help page."""
    from typer.testing import CliRunner

    result = CliRunner().invoke(app, ["sources", "list", "--help"])
    assert result.exit_code == 0, result.output
    assert "--domain" in strip_ansi(result.stdout)


def test_registered_groups_count_unchanged() -> None:
    """Hiding changes no registration, so the derived fact stays 31."""
    from autoinfo.gov import facts

    assert len([i.name for i in app.registered_groups if i.name]) == 31
    assert facts.cli_groups() == 31
