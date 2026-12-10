"""#1053: ``output digest`` must not exit 0 for an empty product.

The CLI grades the exit code from the generator's input-health diagnostics,
keeping the two kinds of "empty" apart:

* entries exist but none has a usable summary -> 2 (placeholders);
* no entries at all -> 0, the historical code (existing tests pin it), plus
  a one-line stderr hint to collect first;
* at least one usable entry -> 0, unchanged.

The rendered body is still printed in every case (backward compatible).
"""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from autoinfo.cli import app
from autoinfo.output import DigestText

EMPTY_DIGEST = (
    "# Gaming \u2014 Digest\n\n"
    "## Entries\n\nThis edition has no curated items yet.\n\n"
    "## References\n\nNo sources for this edition.\n"
)
REAL_DIGEST = "# Gaming \u2014 Digest\n\n## Entries\n\n- A real entry.\n"


def _fake_digest(diagnostics: dict[str, int], content: str):
    """Stand-in for ``generate_digest`` that reports input health."""

    def _generate(**kwargs: Any) -> DigestText:
        return DigestText(content, diagnostics)

    return _generate


@pytest.fixture
def cli_runner() -> CliRunner:
    return CliRunner()


def test_all_placeholders_exits_2_and_names_the_count(
    cli_runner: CliRunner,
) -> None:
    with patch(
        "autoinfo.output.generate_digest",
        _fake_digest({"entries": 3, "usable": 0, "placeholders": 3}, EMPTY_DIGEST),
    ):
        result = cli_runner.invoke(
            app, ["output", "digest", "--domain", "gaming", "--period", "weekly"]
        )

    assert result.exit_code == 2, result.output
    assert "no usable entries for domain 'gaming' in weekly" in result.output
    assert "3 empty-summary placeholder(s)" in result.output
    assert "autoinfo process --resume-from start" in result.output
    # The body is still rendered (backward compatible).
    assert "No sources for this edition." in result.output


def test_no_entries_keeps_exit_0_and_points_at_collect(cli_runner: CliRunner) -> None:
    """Nothing collected stays rc=0 (pinned); the hint is the only addition."""
    with patch(
        "autoinfo.output.generate_digest",
        _fake_digest({"entries": 0, "usable": 0, "placeholders": 0}, EMPTY_DIGEST),
    ):
        result = cli_runner.invoke(
            app, ["output", "digest", "--domain", "gaming", "--period", "weekly"]
        )

    assert result.exit_code == 0, result.output
    assert "no entries for domain 'gaming' in weekly" in result.output
    assert "autoinfo collect --domain gaming" in result.output
    assert "no usable entries" not in result.output


def test_usable_entries_keep_exit_0_and_body(cli_runner: CliRunner) -> None:
    with patch(
        "autoinfo.output.generate_digest",
        _fake_digest({"entries": 2, "usable": 2, "placeholders": 0}, REAL_DIGEST),
    ):
        result = cli_runner.invoke(
            app, ["output", "digest", "--domain", "gaming", "--period", "weekly"]
        )

    assert result.exit_code == 0, result.output
    assert "A real entry." in result.output
    assert "no usable entries" not in result.output
    assert "no entries collected" not in result.output


def test_mixed_entries_keep_exit_0(cli_runner: CliRunner) -> None:
    """At least one usable entry is enough: placeholders alone never fail it."""
    with patch(
        "autoinfo.output.generate_digest",
        _fake_digest({"entries": 3, "usable": 1, "placeholders": 2}, REAL_DIGEST),
    ):
        result = cli_runner.invoke(
            app, ["output", "digest", "--domain", "gaming", "--period", "weekly"]
        )

    assert result.exit_code == 0, result.output
    assert "A real entry." in result.output
