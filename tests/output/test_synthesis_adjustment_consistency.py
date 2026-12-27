"""Issue #1226 — an unadjusted finding must never read as adjusted.

The Executive Summary and Key Findings are produced in one synthesis pass from
the same entries, so a source that reports the same result under BOTH an
adjusted and an unadjusted analysis can be conflated across the two fields.
The observed premium briefing said the Executive Summary found ethnicity
associated with "live birth and pregnancy loss \u2014 even after adjustment for
age, BMI and AMH" while Key Takeaway #1 correctly placed the pregnancy-loss
difference "in unadjusted analysis".

The fix has two layers, both covered here: the prompt constraint
(``SYNTHESIS_ADJUSTMENT_DISAMBIGUATION_CONSTRAINT``, asserted in the built
prompts) and the deterministic cross-field reconciliation.
"""

from __future__ import annotations

from autoinfo.output import (
    _adjustment_claim_conflicts,
    _build_digest_llm_prompt,
    _reconcile_adjustment_claims,
)
from autoinfo.output.report import _build_report_synthesis_prompt
from autoinfo.quality_constraints import SYNTHESIS_ADJUSTMENT_DISAMBIGUATION_CONSTRAINT

_EXEC = (
    "The period's most consequential development is a multicentre retrospective "
    "cohort study from New Zealand reporting that self-reported ethnicity was "
    "associated with IVF outcomes \u2014 including live birth and pregnancy loss "
    "\u2014 even after adjustment for age, BMI and AMH, suggesting that "
    "ethnicity-related differences may not be fully accounted for by those "
    "clinical factors."
)
_FINDING = (
    "Ethnicity and IVF outcomes in New Zealand: self-reported ethnicity was "
    "associated with IVF outcomes, including live birth and pregnancy loss, "
    "after adjustment for age, BMI and AMH; several non-European ethnic groups "
    "had lower odds of live birth, with pregnancy loss differing by ethnicity "
    "in unadjusted analysis."
)


class TestAdjustmentConflictDetection:
    def test_detects_adjusted_summary_against_unadjusted_finding(self) -> None:
        conflicts = _adjustment_claim_conflicts(_EXEC, [{"text": _FINDING}])
        assert len(conflicts) == 1
        assert "even after adjustment" in conflicts[0]

    def test_no_unadjusted_finding_no_conflict(self) -> None:
        conflicts = _adjustment_claim_conflicts(
            _EXEC, [{"text": "A finding with no adjustment qualifier."}]
        )
        assert conflicts == []

    def test_summary_without_adjusted_claim_no_conflict(self) -> None:
        conflicts = _adjustment_claim_conflicts(
            "A plain summary that makes no adjustment claim.",
            [{"text": _FINDING}],
        )
        assert conflicts == []

    def test_summary_already_mentions_unadjusted_no_conflict(self) -> None:
        summary = (
            "Self-reported ethnicity was associated with IVF outcomes in "
            "adjusted analysis, with pregnancy loss differing in unadjusted "
            "analysis."
        )
        assert _adjustment_claim_conflicts(summary, [{"text": _FINDING}]) == []


class TestReconcileAdjustmentClaims:
    def test_drops_conflicting_summary_sentence(self) -> None:
        synthesis = {"executive_summary": _EXEC, "key_findings": [{"text": _FINDING}]}
        out = _reconcile_adjustment_claims(synthesis)
        assert "even after adjustment" not in out["executive_summary"]
        assert out["executive_summary"].strip()

    def test_leaves_consistent_synthesis_unchanged(self) -> None:
        synthesis = {
            "executive_summary": "A plain summary with no adjustment claim.",
            "key_findings": [{"text": _FINDING}],
        }
        out = _reconcile_adjustment_claims(dict(synthesis))
        assert out["executive_summary"] == synthesis["executive_summary"]

    def test_handles_non_string_and_missing_fields(self) -> None:
        assert _reconcile_adjustment_claims({"executive_summary": None})["executive_summary"] is None
        assert _reconcile_adjustment_claims({}) == {}


class TestAdjustmentConstraintRidesPrompts:
    def test_digest_prompt_carries_the_constraint(self) -> None:
        prompt = _build_digest_llm_prompt(
            [{"title": "T", "summary": "S", "source_url": "https://example.com/1"}]
        )
        assert SYNTHESIS_ADJUSTMENT_DISAMBIGUATION_CONSTRAINT in prompt

    def test_report_prompt_stays_within_its_size_budget(self) -> None:
        # The report path is already at its condensed-prompt budget, so the
        # constraint is NOT appended there; the deterministic reconciliation
        # covers it.  Guard that the prompt is unchanged by this fix.
        prompt = _build_report_synthesis_prompt("Entry: T \u2014 S")
        assert SYNTHESIS_ADJUSTMENT_DISAMBIGUATION_CONSTRAINT not in prompt
