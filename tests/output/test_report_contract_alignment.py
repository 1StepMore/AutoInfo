"""Issue #1101: the parse-failure retry keeps the Markdown contract.

The first report prompt asks for ``## Executive Summary`` / ``## Key Findings``
/ ``## Recommendations`` Markdown.  The retry used to append a JSON suffix,
which is mutually exclusive with that request: the model answered

    {"error": "The final instruction requested a JSON object, but the requested
     response format is plain Markdown ... these instructions are contradictory"}

so the synthesis was judged empty and the product flipped between L3 and the
KB fallback.  These tests pin the unified contract, the camelCase JSON
fallback normalization, and the diagnosable provenance when both answers are
refusals.
"""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import MagicMock, patch

from autoinfo.output import (
    _generate_executive_summary,
    llm_provenance,
    reset_llm_provenance,
)
from autoinfo.output.report import _normalize_report_keys

_PROSE_WITHOUT_SECTIONS = (
    "The field is advancing quickly, with several strong results reported "
    "across the collected entries."
)

_CANONICAL_MARKDOWN = (
    "## Executive Summary\n\n"
    "The field is advancing.\n\n"
    "## Key Findings\n"
    "- Finding one\n\n"
    "## Recommendations\n"
    "- Recommendation one\n"
)

_CONTRADICTION_REFUSAL = (
    '{\n  "error": "The final instruction requested a JSON object, but the '
    "requested response format is plain Markdown with the headings ## Executive "
    "Summary, ## Key Findings, and ## Recommendations; these instructions are "
    'contradictory and cannot both be satisfied."\n}'
)


def _report_inputs() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    entries = [
        {
            "entry_id": f"e{i}",
            "title": f"Title {i}",
            "summary": "Summary text",
            "source_url": f"https://example.test/{i}",
            "source_type": "article",
            "relevance_score": 90 - i,
        }
        for i in range(2)
    ]
    return entries, [{"theme": "Theme", "entries": entries}]


def _run_report(side_effect: list[Any]) -> tuple[dict[str, Any], MagicMock]:
    entries, groupings = _report_inputs()
    fake = MagicMock(side_effect=side_effect)
    with (
        patch("autoinfo.output._get_rmb_usd_rate", return_value=7.2),
        patch("autoinfo.output._call_llm_for_report_synthesis", fake),
    ):
        result = _generate_executive_summary(
            MagicMock(),
            entries,
            groupings,
            max_synthesis_attempts=4,
            retry_backoff_seconds=0.0,
            sleep_fn=lambda _seconds: None,
        )
    return result, fake


def test_retry_keeps_markdown_contract_and_recovers() -> None:
    """Prose first, canonical Markdown second -> parsed summary, no JSON ask."""
    result, fake = _run_report([_PROSE_WITHOUT_SECTIONS, _CANONICAL_MARKDOWN])

    assert fake.call_count == 2
    assert result["executive_summary"] == "The field is advancing."
    assert result["key_findings"] == ["Finding one"]
    assert result["recommendations"] == ["Recommendation one"]

    retry_prompt = fake.call_args_list[1].args[0]
    # The nail for #1101: the retry must never reintroduce the JSON contract.
    assert "JSON object" not in retry_prompt
    assert "## Executive Summary" in retry_prompt
    assert "## Key Findings" in retry_prompt
    assert "## Recommendations" in retry_prompt
    assert fake.call_args_list[1].kwargs["json_mode"] is False


def test_camel_case_json_keys_are_normalized() -> None:
    """A JSON answer with camelCase keys still populates the report schema."""
    payload = json.dumps(
        {
            "executiveSummary": "Camel summary.",
            "keyFindings": ["Finding one"],
            "recommendations": ["Recommendation one"],
            "riskMatrix": [
                {
                    "title": "Risk",
                    "likelihood": "low",
                    "impact": "high",
                    "mitigation": "Mitigate.",
                }
            ],
            "actionRequired": ["Act."],
            "keyMetrics": [{"metric": "m", "value": "1", "source": "s"}],
        }
    )

    result, fake = _run_report([payload])

    assert fake.call_count == 1
    assert result["executive_summary"] == "Camel summary."
    assert result["key_findings"] == ["Finding one"]
    assert result["recommendations"] == ["Recommendation one"]
    assert result["risks"][0]["title"] == "Risk"
    assert result["action_required"] == ["Act."]
    assert result["key_metrics"][0]["metric"] == "m"


def test_normalization_never_overwrites_a_non_empty_canonical_key() -> None:
    normalized = _normalize_report_keys(
        {"executive_summary": "canonical", "summary": "alias"}
    )
    assert normalized["executive_summary"] == "canonical"


def test_two_refusals_leave_diagnosable_provenance_without_raising() -> None:
    """Both answers are the contradictory-contract refusal -> tier recorded."""
    reset_llm_provenance()
    try:
        result, fake = _run_report(
            [_CONTRADICTION_REFUSAL, _CONTRADICTION_REFUSAL]
        )

        assert fake.call_count == 2
        # The deterministic KB fallback keeps the report complete (D1).
        assert result["executive_summary"]
        reasons = llm_provenance()["kb_fallback_reasons"]
        assert reasons, "provenance must name why the synthesis fell back"
        assert any("no_json_after_retry" in reason for reason in reasons)
        assert "report_synthesis_empty" not in reasons
    finally:
        reset_llm_provenance()
