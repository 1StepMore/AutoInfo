"""Issue #1238 — References / Sources list the sources the body actually cites.

Two observed defects:

* **premium-briefing** (report path): the body covered 2 takeaways and cited 4
  URLs, while ``## References`` listed 19 — every entry in the domain pool.
* **tutorial**: the body cited 10 URLs while ``## Sources`` listed 305, because
  ``kb_references`` was built from the whole domain set, not the entries the
  LLM was handed (``_TUTORIAL_LLM_ENTRY_CAP``) nor the body's own citations.

The alignment target is the body's inline ``(Source: URL)`` citations, matched
against each reference's ``source_url``.  A citation-free body keeps the
entry-derived list (the historical contract, still bounded by ``ref_limit``).

TDD: the cited-only assertions are RED on main.
"""

from __future__ import annotations

import re
from typing import Any
from unittest.mock import MagicMock, patch

from autoinfo.llm import LLMExtractor
from autoinfo.models import ExtractionResult
from autoinfo.output import (
    PRODUCT_TEMPLATES,
    ProductTemplate,
    _normalize_digest_product_context,
    generate_report,
    generate_tutorial,
)


def _registry_template(name: str) -> ProductTemplate:
    for row in PRODUCT_TEMPLATES:
        if row["name"] == name:
            return row["template"]
    raise AssertionError(f"{name} ProductTemplate row missing")


def _entry(i: int, domain: str = "medical-research") -> dict[str, Any]:
    return {
        "entry_id": f"entry-{i:03d}",
        "title": f"Study number {i}",
        "summary": f"Summary for study {i}.",
        "source_url": f"https://example.com/study/{i}",
        "source_type": "api",
        "source_platform": "pubmed",
        "domain": domain,
        "relevance_score": 99.0 - i,
        "language": "en",
        "tags": "[]",
        "tier": "01-Raw",
    }


def _urls_in_section(markdown: str, heading: str) -> list[str]:
    lines = markdown.splitlines()
    starts = [i for i, ln in enumerate(lines) if ln.strip() == f"## {heading}"]
    assert starts, f"## {heading} not found"
    start = starts[-1]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return re.findall(r"https?://[^\s)]+", "\n".join(lines[start + 1 : end]))


# ---------------------------------------------------------------------------
# premium-briefing — report path
# ---------------------------------------------------------------------------

_CITED_SYNTHESIS_MD = """## Executive Summary
This briefing details 2 selected items (Source: https://example.com/study/1).

## Key Findings
- Biop-C enables detection (Source: https://example.com/study/2).
- Workflow timing matters (Source: https://example.com/study/3).

## Implications
- Act on the detection gap (Source: https://example.com/study/1).

## Risks & Opportunities
- Validation lag | medium | high | Run prospective trials.

## Action Required
- Audit current intervals by 2026-06-30 (Source: https://example.com/study/3).
"""


def _grouping_result() -> ExtractionResult:
    return ExtractionResult(
        item_id="_report_llm_call",
        title="Groups",
        custom_fields={
            "groups": [
                {
                    "theme": "Reproductive medicine",
                    "description": "Advancements.",
                    "entry_ids": ["entry-001"],
                }
            ]
        },
    )


class TestPremiumBriefingReferencesCitedOnly:
    def _render(self, entries: list[dict[str, Any]]) -> str:
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch.object(LLMExtractor, "extract", MagicMock(side_effect=[_grouping_result()])),
            patch(
                "autoinfo.output._call_llm_for_report_synthesis",
                MagicMock(return_value=_CITED_SYNTHESIS_MD),
            ),
        ):
            store = MagicMock()
            store.list_entries.return_value = entries
            mock_kb_cls.return_value = store
            result = generate_report(
                domain="medical-research",
                format="markdown",
                report_type="standard",
                product_template=_registry_template("premium-briefing"),
            )
        assert isinstance(result, str)
        return result

    def test_references_list_only_cited_sources(self) -> None:
        rendered = self._render([_entry(i) for i in range(1, 20)])
        refs = _urls_in_section(rendered, "References")
        assert set(refs) == {
            "https://example.com/study/1",
            "https://example.com/study/2",
            "https://example.com/study/3",
        }, refs
        assert len(refs) == 3

    def test_citation_free_body_keeps_entry_derived_references(self) -> None:
        """No inline citation → entry-derived list, bounded by the takeaways.

        Issue #1250 tightened the #1238 contract: a citation-free body lists
        no more sources than it discusses, so the entry-derived list is capped
        at the takeaway count (here the KB fallback's 5 findings → 5 sources,
        never the whole 19-entry pool).
        """
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch.object(LLMExtractor, "extract", MagicMock(side_effect=[_grouping_result()])),
            patch(
                "autoinfo.output._call_llm_for_report_synthesis",
                MagicMock(return_value="## Executive Summary\nA summary with no citations."),
            ),
        ):
            store = MagicMock()
            store.list_entries.return_value = [_entry(i) for i in range(1, 20)]
            mock_kb_cls.return_value = store
            result = generate_report(
                domain="medical-research",
                format="markdown",
                report_type="standard",
                product_template=_registry_template("premium-briefing"),
            )
        assert isinstance(result, str)
        takeaways = len(re.findall(r"^### \d+\.", result, re.MULTILINE))
        refs = _urls_in_section(result, "References")
        assert takeaways == 5
        assert len(refs) == takeaways
        assert len(refs) < 19

    def test_citation_free_body_does_not_outlist_its_takeaways(self) -> None:
        """Issue #1250: the body covers its takeaways, so References must not
        list more sources than it discusses ("2 selected items" vs 4 refs)."""
        synthesis = (
            "## Executive Summary\nThis briefing details 2 selected items.\n\n"
            "## Key Findings\n"
            "- Biop-C enables detection of structural rearrangements.\n"
            "- MEmEBG grades blastocysts with a multitask embedding.\n"
        )
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch.object(LLMExtractor, "extract", MagicMock(side_effect=[_grouping_result()])),
            patch(
                "autoinfo.output._call_llm_for_report_synthesis",
                MagicMock(return_value=synthesis),
            ),
        ):
            store = MagicMock()
            store.list_entries.return_value = [_entry(i) for i in range(1, 20)]
            mock_kb_cls.return_value = store
            result = generate_report(
                domain="medical-research",
                format="markdown",
                report_type="standard",
                product_template=_registry_template("premium-briefing"),
            )
        assert isinstance(result, str)
        refs = _urls_in_section(result, "References")
        assert len(refs) == 2, refs


# ---------------------------------------------------------------------------
# premium-briefing — digest path
# ---------------------------------------------------------------------------


class TestPremiumBriefingDigestPathReferences:
    def _flat(self, synthesis: dict[str, Any]) -> dict[str, Any]:
        ctx = {
            "title": "Medical Research — Premium Briefing",
            "domain": "medical-research",
            "generated_at": "2026-12-27 11:48 UTC",
            "entries": [_entry(i) for i in range(1, 20)],
            "llm_synthesis": synthesis,
        }
        return _normalize_digest_product_context(
            ctx, "medical-research", product_family="premium-briefing"
        )

    def test_references_list_only_cited_sources(self) -> None:
        flat = self._flat(
            {
                "executive_summary": "Two items (Source: https://example.com/study/5).",
                "key_findings": [
                    {"topic": "A", "detail": "Detail (Source: https://example.com/study/7)."}
                ],
                "recommendations": [],
            }
        )
        assert {ref["source_url"] for ref in flat["references"]} == {
            "https://example.com/study/5",
            "https://example.com/study/7",
        }

    def test_enterprise_briefing_references_unchanged(self) -> None:
        """The enterprise ``N key points · drawn from M sources`` pool is intact."""
        ctx = {
            "title": "Medical Research — Enterprise Briefing",
            "domain": "medical-research",
            "generated_at": "2026-12-27 11:48 UTC",
            "entries": [_entry(i) for i in range(1, 20)],
            "llm_synthesis": {
                "executive_summary": "S.",
                "key_findings": [{"topic": "A", "detail": "D."}],
                "recommendations": [],
            },
        }
        flat = _normalize_digest_product_context(
            ctx, "medical-research", product_family="enterprise-briefing"
        )
        assert len(flat["references"]) == 19

    def test_citation_free_body_does_not_outlist_its_takeaways(self) -> None:
        """Issue #1250 (digest path): a citation-free premium body lists no
        more references than its takeaways."""
        flat = self._flat(
            {
                "executive_summary": "This briefing details 2 selected items.",
                "key_findings": [
                    {"topic": "Biop-C", "detail": "Detects structural rearrangements."},
                    {"topic": "MEmEBG", "detail": "Grades blastocysts."},
                ],
                "recommendations": [],
            }
        )
        assert len(flat["references"]) == 2


# ---------------------------------------------------------------------------
# tutorial — Sources
# ---------------------------------------------------------------------------

_TUTORIAL_ENTRY = {
    "entry_id": "e1",
    "title": "Time-lapse imaging improves IVF outcomes",
    "domain": "medical-research",
    "tier": "01-Raw",
    "source_url": "https://example.com/study/1",
    "source_type": "api",
    "source_platform": "pubmed",
    "summary": "Time-lapse imaging improves live birth rates.",
    "tags": "[]",
    "quality_tier": 1,
    "relevance_score": 92.0,
}


def _tutorial_entries(n: int) -> list[dict[str, Any]]:
    return [
        {**_TUTORIAL_ENTRY, "entry_id": f"e{i}", "source_url": f"https://example.com/study/{i}"}
        for i in range(1, n + 1)
    ]


def _tutorial_result(cited: list[int]) -> dict[str, Any]:
    body = " ".join(
        f"Time-lapse imaging improves outcomes (Source: https://example.com/study/{i})."
        for i in cited
    )
    return {
        "title": "IVF Imaging — Tutorial",
        "duration": "30 minutes",
        "prerequisites": "None",
        "objectives": ["Understand time-lapse imaging."],
        "content": [{"heading": "Imaging", "body": body, "key_takeaway": "Better outcomes."}],
        "exercises": [{"title": "Key finding", "description": "Summarize."}],
        "summary": "Time-lapse imaging improves IVF outcomes.",
        "further_reading": [],
    }


class TestTutorialSourcesCitedOnly:
    def _render(self, entries: list[dict[str, Any]], cited: list[int]) -> str:
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch("autoinfo.output._call_llm_for_tutorial", MagicMock(return_value=_tutorial_result(cited))),
        ):
            store = MagicMock()
            store.list_entries.return_value = entries
            mock_kb_cls.return_value = store
            result = generate_tutorial(domain="medical-research", format="markdown")
        assert isinstance(result, str)
        return result

    def test_sources_list_only_cited_sources(self) -> None:
        out = self._render(_tutorial_entries(300), [1, 2, 3])
        sources = _urls_in_section(out, "Sources")
        assert set(sources) == {
            "https://example.com/study/1",
            "https://example.com/study/2",
            "https://example.com/study/3",
        }, sources

    def test_uncited_domain_does_not_dump_every_entry(self) -> None:
        """A citation-free body still lists its sources, bounded by ref_limit."""
        out = self._render(_tutorial_entries(300), [])
        sources = _urls_in_section(out, "Sources")
        assert len(sources) <= 60, len(sources)


# ---------------------------------------------------------------------------
# Issue #1255 — "details 2 selected items" vs 5 References
# ---------------------------------------------------------------------------


class TestPremiumBriefingSelectedCountConsistency:
    def test_stated_item_count_matches_references(self) -> None:
        synthesis = (
            "## Executive Summary\n"
            "This briefing details 2 selected items from the period.\n\n"
            "## Key Findings\n"
            "- Finding one (Source: https://example.com/study/1).\n"
            "- Finding two (Source: https://example.com/study/2).\n"
            "- Finding three (Source: https://example.com/study/3).\n"
            "- Finding four (Source: https://example.com/study/4).\n"
            "- Finding five (Source: https://example.com/study/5).\n"
        )
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch.object(LLMExtractor, "extract", MagicMock(side_effect=[_grouping_result()])),
            patch(
                "autoinfo.output._call_llm_for_report_synthesis",
                MagicMock(return_value=synthesis),
            ),
        ):
            store = MagicMock()
            store.list_entries.return_value = [_entry(i) for i in range(1, 20)]
            mock_kb_cls.return_value = store
            result = generate_report(
                domain="medical-research",
                format="markdown",
                report_type="standard",
                product_template=_registry_template("premium-briefing"),
            )
        assert isinstance(result, str)
        refs = _urls_in_section(result, "References")
        assert len(refs) == 5
        # #1330: the claim names the items chosen from the source pool.
        assert "2 selected items" not in result
        assert "5 items selected from 5 sources in References" in result
