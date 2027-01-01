"""#1229 — _no_year_hallucination: day-dated future dates are informational,
and source grounding looks back across the whole markdown entry block.

Two real false positives (gaming + russian-learning nightly 2026-12-26) were
caused by (A) a complete date with an explicit day number being treated as a
bare future year, and (B) source markers living on a different line of the same
### entry block.  Both are span/block-scoped exemptions; unrelated bare future
years on the same line or in unsourced blocks must still fail P0.
"""

from __future__ import annotations

import pytest

from autoinfo import validation_matrix as vm


@pytest.fixture(autouse=True)
def _pin_current_year_2026(monkeypatch: pytest.MonkeyPatch) -> None:
    """These cases hard-code 2027 as a FUTURE year (authored in 2026).

    Freeze ``_current_year`` so the year-based branches keep their original
    meaning after the calendar rolls past 2026.
    """
    monkeypatch.setattr(vm, "_current_year", lambda: 2026)


def test_day_first_date_in_sourced_block_passes() -> None:
    # Real gaming shape: day-first date; Source is on a previous line in block.
    text = (
        "### 26. Rand Miller is leaving Cyan Worlds\n\n"
        "**Source**: rock-paper-shotgun\n\n"
        "**Summary**: ... His final day is 1 January 2027, with Hannah Gamiel ...\n\n\n"
        "[View Source](https://example.com/a)\n"
    )
    r = vm._no_year_hallucination(text, "gaming", "digest-markdown")
    assert r.passed is True
    assert r.severity == "P1"


def test_as_of_month_day_year_in_sourced_block_passes() -> None:
    # Real russian-learning shape: "as of January 12, 2027" in a sourced block.
    text = (
        "### 27. Rosneft dividends\n\n"
        "**Source**: tass\n\n"
        "**Summary**: ... will be determined as of January 12, 2027.\n\n\n"
        "[View Source](https://example.com/b)\n"
    )
    r = vm._no_year_hallucination(text, "russian-learning", "digest-markdown")
    assert r.passed is True
    assert r.severity == "P1"


def test_day_dated_but_no_source_still_informational() -> None:
    # Day is present => informational even without a source marker.
    text = "# T\n\nHe will retire on 1 January 2027.\n"
    r = vm._no_year_hallucination(text, "gaming", "digest-markdown")
    assert r.passed is True
    assert r.severity == "P1"


def test_bare_month_year_no_day_no_source_still_fails() -> None:
    # No day, no source, no URL => still a P0 hallucination.
    text = "# T\n\nJanuary 2027 will be a big month.\n"
    r = vm._no_year_hallucination(text, "gaming", "digest-markdown")
    assert r.passed is False
    assert r.severity == "P0"


def test_bare_future_year_no_source_still_fails() -> None:
    text = "# T\n\nIn 2027, the company shipped 40 units.\n"
    r = vm._no_year_hallucination(text, "gaming", "digest-markdown")
    assert r.passed is False
    assert r.severity == "P0"


def test_block_without_source_marker_still_fails() -> None:
    # A ### block with no Source/URL is not auto-grounded; bare month-year fails.
    # (No day number, no source marker/link/URL in the block.)
    text = "### 1. Something\n\n**Summary**: In January 2027, revenue doubled.\n"
    r = vm._no_year_hallucination(text, "gaming", "digest-markdown")
    assert r.passed is False
    assert r.severity == "P0"
