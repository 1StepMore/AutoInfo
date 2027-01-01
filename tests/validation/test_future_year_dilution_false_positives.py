"""Regression tests for #1093 — legitimate future-event years and dollar
amounts must not trip ``_no_year_hallucination`` / ``_no_financial_dilution``.

The positive cases are the real product fragments that turned 3 of 21 domains
red in the nightly gap matrix; each was verified to be a false positive:

* ``$10K`` is a money amount, not SEC Form 10-K;
* ``The 2027 French presidential race ...`` is a scheduled future election;
* ``... ahead of the May 2027 regional and municipal elections.`` is a
  scheduled future election (bare month-year + plural event noun).

The reverse controls keep the assertions honest: bare future-year claims and
real SEC form metadata still fail.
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

# ---------------------------------------------------------------------------
# False positives that must pass
# ---------------------------------------------------------------------------


def test_dollar_amount_is_not_sec_form_dilution() -> None:
    text = "# T\n\n### 3. 10% upside in 2027? Where to put $10K now\n"
    r = vm._no_financial_dilution(text, "financial-intelligence", "digest")
    assert r.passed, r.details


def test_spaced_and_budget_amounts_are_not_sec_form_dilution() -> None:
    for amount in ("$8K budget", "put $10K now", "a $ 10K position"):
        sample = f"# T\n\n{amount}\n"
        r = vm._no_financial_dilution(sample, "financial-intelligence", "digest")
        assert r.passed, f"money amount flagged as dilution: {amount!r} -> {r.details!r}"


def test_presidential_race_year_is_not_hallucination() -> None:
    text = (
        "# T\n\n"
        "The 2027 French presidential race is rapidly consolidating around "
        "a Le Pen–Lisnard second-round scenario.\n"
    )
    r = vm._no_year_hallucination(text, "french-learning", "digest")
    assert r.passed, r.details


def test_month_year_regional_elections_is_not_hallucination() -> None:
    text = (
        "# T\n\n"
        "The PSOE faces a period of redefinition ahead of the May 2027 "
        "regional and municipal elections.\n"
    )
    r = vm._no_year_hallucination(text, "spanish-learning", "digest")
    assert r.passed, r.details


# ---------------------------------------------------------------------------
# Reverse controls that must still fail
# ---------------------------------------------------------------------------


def test_bare_future_year_claim_still_fails() -> None:
    r = vm._no_year_hallucination("# T\n\nIn 2031, adoption tripled\n", "d", "report")
    assert not r.passed, r.details
    assert r.severity == "P0"


def test_bare_future_year_shipping_claim_still_fails() -> None:
    r = vm._no_year_hallucination("# T\n\nIn 2027, the company shipped 40 units\n", "d", "report")
    assert not r.passed, r.details
    assert r.severity == "P0"


def test_bare_sec_form_title_still_fails() -> None:
    r = vm._no_financial_dilution(
        "# T\n\n10-K Apple Inc. (2026-01-15)\n", "financial-intelligence", "digest"
    )
    assert not r.passed, r.details


def test_form_ids_still_fail() -> None:
    for sample in ("Form 8-K and 10-Q metadata only", "8-K filing"):
        r = vm._no_financial_dilution(f"# T\n\n{sample}\n", "financial-intelligence", "digest")
        assert not r.passed, f"SEC form id escaped: {sample!r}"


# ---------------------------------------------------------------------------
# #1164 — a straight single-quoted source title is a quotation too
# ---------------------------------------------------------------------------


def test_single_quoted_source_title_year_is_not_hallucination() -> None:
    text = (
        "# T\n\n"
        "Summarize the main finding or conclusion of the entry 'The 2027 "
        "Tipping Point: When Humanoid Robots Walk Onto Campus' in one or two "
        "sentences.\n"
    )
    r = vm._no_year_hallucination(text, "online-education", "tutorial")
    assert r.passed, r.details
    assert "source-grounded" in r.details


def test_real_401k_single_quoted_title_is_not_hallucination() -> None:
    text = (
        "# T\n\n"
        "Summarize the main finding or conclusion of the entry 'The 2027 "
        "401(k) limits are here. See how much more you can save next year.' "
        "in one or two sentences.\n"
    )
    r = vm._no_year_hallucination(text, "financial-news", "tutorial")
    assert r.passed, r.details
    assert "source-grounded" in r.details


def test_bare_future_year_after_single_quote_support_still_fails() -> None:
    r = vm._no_year_hallucination(
        "# T\n\nIn 2027, the company shipped 40 units\n", "d", "report"
    )
    assert not r.passed, r.details
    assert r.severity == "P0"


def test_apostrophes_do_not_pair_as_single_quote_span() -> None:
    text = "# T\n\nDon't stop: in 2027, sales tripled, didn't they?\n"
    r = vm._no_year_hallucination(text, "d", "report")
    assert not r.passed, r.details
    assert r.severity == "P0"
