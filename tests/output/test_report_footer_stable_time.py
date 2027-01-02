"""Issue #1342 — report footer timestamp must be day-granular and stable.

The report footer used to embed ``datetime.now()`` at minute resolution
(``2027-01-02 07:34 UTC``).  Each process run of a BYOM review round rendered a
fresh timestamp, so the prompt text changed between rounds and the previous
round's answer key (chunk ``req_id``) never matched — the review loop never
converged.  The footer now carries the date only (``YYYY-MM-DD``), matching the
digest footer granularity.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from unittest.mock import MagicMock, patch

from autoinfo.llm import LLMExtractor
from autoinfo.models import ExtractionResult
from autoinfo.output import PRODUCT_TEMPLATES, generate_report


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


def _report_at(fixed: datetime) -> str:
    template = next(
        row["template"] for row in PRODUCT_TEMPLATES if row["name"] == "premium-briefing"
    )
    synthesis = (
        "## Executive Summary\nA briefing.\n\n"
        "## Key Findings\n- Finding one.\n\n"
        "## Recommendations\n- Review the assay specifications.\n\n"
        "## Action Required\n- Audit the vendor contracts.\n"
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

    class _FrozenDatetime(datetime):
        @classmethod
        def now(cls, tz: Any = None) -> datetime:
            return fixed

    with (
        patch("autoinfo.output.datetime", _FrozenDatetime),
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
    return result


def test_report_footer_is_day_granular_and_stable_across_minutes() -> None:
    first = _report_at(datetime(2027, 1, 2, 7, 34, tzinfo=timezone.utc))
    second = _report_at(datetime(2027, 1, 2, 7, 35, tzinfo=timezone.utc))

    footer = "*Premium Briefing · Medical Research · 2027-01-02*"
    assert footer in first
    assert footer in second
    assert first == second
    assert "UTC" not in first
    assert "07:34" not in first
    assert "07:35" not in second
