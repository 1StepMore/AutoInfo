"""Issue #1239 — premium-briefing Actions must not carry a deadline in the past.

The observed product was generated ``2026-12-27 11:48 UTC`` while its Actions
said ``by 2026-Q1`` / ``by 2026-03-31`` / ``by 2026-06-30`` — every deadline had
already passed, because the synthesis was never told "today".

Two layers close it:

1. :data:`autoinfo.quality_constraints.SYNTHESIS_DEADLINE_FRESHNESS_CONSTRAINT`
   rides both synthesis prompts (digest + report).
2. :func:`autoinfo.output._flag_overdue_deadlines` annotates an overdue action
   with a human-readable note (issue #1249: an internal marker previously leaked
   into customer-facing text) — the deadline is never rewritten into a new claim.

TDD: the deterministic-marking assertions are RED on main.
"""

from __future__ import annotations

from typing import Any

from autoinfo.output import (
    _build_digest_llm_prompt,
    _deadline_is_past,
    _flag_overdue_deadlines,
)
from autoinfo.output.report import _build_report_synthesis_prompt
from autoinfo.quality_constraints import SYNTHESIS_DEADLINE_FRESHNESS_CONSTRAINT

_GENERATED = "2026-12-27 11:48 UTC"


def _entry(i: int) -> dict[str, Any]:
    return {
        "entry_id": f"entry-{i:03d}",
        "title": f"Study number {i}",
        "summary": f"Summary for study {i}.",
        "source_url": f"https://example.com/study/{i}",
        "source_type": "api",
        "source_platform": "pubmed",
        "domain": "medical-research",
        "relevance_score": 99.0 - i,
        "language": "en",
        "tags": "[]",
        "tier": "01-Raw",
    }


# ---------------------------------------------------------------------------
# 1. Deterministic deadline check
# ---------------------------------------------------------------------------


class TestDeadlineIsPast:
    def test_past_iso_date(self) -> None:
        import datetime as dt

        assert _deadline_is_past("ship it by 2026-03-31", dt.date(2026, 12, 27)) is True

    def test_future_iso_date(self) -> None:
        import datetime as dt

        assert _deadline_is_past("ship it by 2027-03-31", dt.date(2026, 12, 27)) is False

    def test_past_quarter(self) -> None:
        import datetime as dt

        assert _deadline_is_past("report by 2026-Q1", dt.date(2026, 12, 27)) is True

    def test_current_quarter_is_not_past(self) -> None:
        import datetime as dt

        assert _deadline_is_past("report by 2026-Q4", dt.date(2026, 12, 27)) is False


class TestFlagOverdueDeadlines:
    def test_past_deadlines_are_stripped_not_annotated(self) -> None:
        actions = [
            "Lead labs should establish a committee by 2026-Q1 to track validation.",
            "Audit current intervals and present findings by 2026-03-31, with review.",
            "Fund prospective validation trials.",
        ]
        flagged = _flag_overdue_deadlines(actions, _GENERATED)
        # Issue #1255: the past deadline phrase is removed and the human note
        # "The stated deadline has already passed." never reaches the reader.
        for item in flagged[:2]:
            assert "The stated deadline has already passed." not in item
            assert "2026-" not in item
        assert "**[overdue]**" not in flagged[0]
        assert flagged[0].startswith("Lead labs should establish a committee")
        assert flagged[2] == "Fund prospective validation trials."

    def test_future_deadline_is_untouched(self) -> None:
        actions = ["Ship the Q3 experiment by 2027-09-15."]
        assert _flag_overdue_deadlines(actions, _GENERATED) == actions

    def test_prior_annotation_note_and_past_date_are_removed(self) -> None:
        actions = ["Ship it by 2026-03-31. The stated deadline has already passed."]
        flagged = _flag_overdue_deadlines(actions, _GENERATED)
        assert "The stated deadline has already passed." not in flagged[0]
        assert "2026-03-31" not in flagged[0]

    def test_missing_generated_at_is_a_noop(self) -> None:
        actions = ["Ship it by 2026-03-31."]
        assert _flag_overdue_deadlines(actions, "") == actions
        assert _flag_overdue_deadlines(actions, None) == actions

    def test_empty_list_is_a_noop(self) -> None:
        assert _flag_overdue_deadlines([], _GENERATED) == []


# ---------------------------------------------------------------------------
# 2. Prompt constraint rides both synthesis paths
# ---------------------------------------------------------------------------


class TestDeadlineFreshnessConstraint:
    def test_digest_prompt_carries_the_constraint(self) -> None:
        prompt = _build_digest_llm_prompt(
            [_entry(1)], product_family="premium-briefing"
        )
        assert SYNTHESIS_DEADLINE_FRESHNESS_CONSTRAINT in prompt
        assert "AFTER today" in prompt

    def test_report_prompt_relies_on_the_deterministic_backstop(self) -> None:
        """The report prompt is at its condensed-size budget (#1226 precedent),
        so the rule rides the digest prompt and the report-path backstop."""
        prompt = _build_report_synthesis_prompt(
            [_entry(1)], "medical-research", product_family="premium-briefing"
        )
        assert SYNTHESIS_DEADLINE_FRESHNESS_CONSTRAINT not in prompt
        flagged = _flag_overdue_deadlines(["x by 2026-03-31"], _GENERATED)
        assert "2026-03-31" not in flagged[0]
        assert "The stated deadline has already passed." not in flagged[0]


# ---------------------------------------------------------------------------
# 3. Premium briefing render marks overdue actions
# ---------------------------------------------------------------------------


class TestPremiumBriefingOverdueRender:
    def test_rendered_action_is_annotated_without_internal_marker(self) -> None:
        from unittest.mock import MagicMock, patch

        from autoinfo.llm import LLMExtractor
        from autoinfo.models import ExtractionResult
        from autoinfo.output import PRODUCT_TEMPLATES, generate_report

        template = next(
            row["template"] for row in PRODUCT_TEMPLATES if row["name"] == "premium-briefing"
        )
        synthesis = (
            "## Executive Summary\nA briefing.\n\n"
            "## Key Findings\n- Finding one.\n\n"
            "## Action Required\n"
            "- Review the assay specifications by 2026-06-30, including consultation.\n"
        )
        grouping = ExtractionResult(
            item_id="_report_llm_call",
            title="Groups",
            custom_fields={
                "groups": [
                    {"theme": "T", "description": "D", "entry_ids": ["entry-001"]}
                ]
            },
        )
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch.object(LLMExtractor, "extract", MagicMock(side_effect=[grouping])),
            patch(
                "autoinfo.output._call_llm_for_report_synthesis",
                MagicMock(return_value=synthesis),
            ),
        ):
            store = MagicMock()
            store.list_entries.return_value = [_entry(1)]
            mock_kb_cls.return_value = store
            result = generate_report(
                domain="medical-research",
                format="markdown",
                report_type="standard",
                product_template=template,
            )
        assert isinstance(result, str)
        # Issue #1255: neither the internal marker nor an overdue note/past
        # deadline reaches the rendered product.
        assert "**[overdue]**" not in result
        assert "The stated deadline has already passed." not in result
        assert "2026-06-30" not in result
        assert "**Actions:** Review the assay specifications" in result
