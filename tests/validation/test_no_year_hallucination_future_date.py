"""Tests for #1009 — "modal future + on <Month> <D>, <YYYY>" is not a P0
future-year hallucination.

English news legitimately schedules a FUTURE date: "He will assume the role
on February 8, 2027".  Pre-#1009 that sentence fell through ``_MONTH_YEAR_RE``
(day present, so no month-year match), landed on the bare ``_YEAR_RE`` branch,
and failed P0 because ``_FORWARD_LOOKING_RE`` has no ``will assume`` and
``_NAMED_YEAR_RE`` needs a title noun after the year.  The exemption is
SPAN-SCOPED: only the year inside the date phrase is informational, so a bare
hallucinated year elsewhere on the same line still fails P0.

Deterministic unit test: no LLM, no network.  Exercises the real
``_no_year_hallucination`` paths directly.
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


def test_will_assume_role_on_date_passes() -> None:
    """The issue's original sentence — "will assume the role on February 8,
    2027" — is a scheduled future date, not a hallucination."""
    r = vm._no_year_hallucination(
        "# T\n\nPablo Hernandez de Cos, a long-serving Banco de España official, "
        "has been selected as the next president of the European Central Bank. "
        "He will assume the role on **February 8, 2027**, tasked with "
        "navigating weak growth and persistent inflation.\n",
        "spanish-learning",
        "digest",
    )
    assert r.passed, r.details
    assert r.severity != "P0"
    assert "forward-looking date" in r.details


def test_handover_set_to_take_place_on_date_passes() -> None:
    """A "set to take place on <Month> <D>, <YYYY>" schedule passes."""
    r = vm._no_year_hallucination(
        "# T\n\nThe handover is set to take place on March 1, 2028.\n",
        "spanish-learning",
        "digest",
    )
    assert r.passed, r.details
    assert r.severity != "P0"


def test_rules_take_effect_on_date_passes() -> None:
    """A "take effect on <Month> <D>, <YYYY>" compliance date passes, and an
    unrelated normal sentence afterwards does not resurrect the failure."""
    r = vm._no_year_hallucination(
        "# T\n\nThe new rules take effect on January 15, 2027. Analysts expect "
        "a smooth transition for affected firms.\n",
        "spanish-learning",
        "digest",
    )
    assert r.passed, r.details
    assert r.severity != "P0"


def test_bare_future_year_still_p0_fails() -> None:
    """The exemption must not weaken the P0 gate: a bare completed-fact
    future year still fails."""
    r = vm._no_year_hallucination(
        "# T\n\nIn 2031, adoption tripled.\n",
        "spanish-learning",
        "digest",
    )
    assert not r.passed
    assert r.severity == "P0"
    assert "future year 2031" in r.details


def test_bare_future_year_with_revenue_still_p0_fails() -> None:
    """A completed-fact revenue claim with a future year still fails."""
    r = vm._no_year_hallucination(
        "# T\n\nThe 2029 revenue was 4.2B.\n",
        "spanish-learning",
        "digest",
    )
    assert not r.passed
    assert r.severity == "P0"
    assert "future year 2029" in r.details


def test_modal_date_on_same_line_does_not_exempt_other_year() -> None:
    """Span scoping: a legitimate modal date and a bare hallucinated year on
    the SAME line — the modal date is informational, the bare year still
    fails P0."""
    r = vm._no_year_hallucination(
        "# T\n\nMaria Lopez will assume the role on February 8, 2027, tasked "
        "with the transition. In 2031, revenue hit 4.2B on the same line.\n",
        "spanish-learning",
        "digest",
    )
    assert not r.passed
    assert r.severity == "P0"
    assert "future year 2031" in r.details
    assert "future date-year '2027'" in r.details
