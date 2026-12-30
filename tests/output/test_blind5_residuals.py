"""Issue #1258 — blind5 residual defects (summary / placeholder / counts / tutorial / attribution).

Covers the five deterministic fixes:
1. empty ``(target: )`` placeholder removed from actions;
2. ``N selected items`` header and References list share the reference count;
3. digest summary derivation takes the first COMPLETE sentence and never
   treats initials like ``D.`` as sentence ends;
4. repeated tutorial audience-framing closers are de-duplicated;
5. a claim naming a model from one entry while citing another entry's PubMed
   id / URL is dropped by the cross-entry grounding check.
"""

from __future__ import annotations

import datetime as dt
from typing import Any

from autoinfo.grounding import strip_cross_entry_attribution
from autoinfo.output import (
    _dedupe_tutorial_closers,
    _fill_digest_summaries,
    _flag_overdue_deadlines,
    _normalize_digest_product_context,
    _strip_overdue_deadline_text,
    _summary_from_content,
)
from autoinfo.self_claims import self_count_contradictions

# ---------------------------------------------------------------------------
# 1. Empty target placeholder
# ---------------------------------------------------------------------------


class TestEmptyTargetPlaceholder:
    def test_stripped_date_does_not_leave_target_placeholder_after_past_deadline(self) -> None:
        action = (
            "Present a go/no-go assessment at the next review meeting "
            "(target: 2026-03-31)."
        )
        cleaned = _strip_overdue_deadline_text(action, dt.date(2026, 12, 28))
        assert "(target: )" not in cleaned
        assert "(target:" not in cleaned
        assert "2026-03-31" not in cleaned
        assert cleaned.endswith("review meeting.")

    def test_direct_empty_placeholder_is_removed(self) -> None:
        action = "Present the assessment at the review meeting (target: )."
        flag = _flag_overdue_deadlines([action], "2026-12-28 12:24 UTC")
        assert flag == ["Present the assessment at the review meeting."]

    def test_empty_placeholder_removed_without_parseable_date(self) -> None:
        action = "Present the assessment at the review meeting (target: )."
        flag = _flag_overdue_deadlines([action], None)
        assert flag == ["Present the assessment at the review meeting."]


# ---------------------------------------------------------------------------
# 2. Selected-item count == References count
# ---------------------------------------------------------------------------


def _entry(i: int, title: str = "", url: str = "") -> dict[str, Any]:
    return {
        "entry_id": f"e{i}",
        "title": title or f"Study number {i}",
        "summary": f"Summary for study {i}.",
        "source_url": url or f"https://example.com/study/{i}",
        "source_type": "api",
        "source_platform": "pubmed",
        "domain": "medical-research",
        "relevance_score": 99.0 - i,
        "language": "en",
        "tags": "[]",
        "tier": "01-Raw",
    }


class TestSelectedCountMatchesKeyFindings:
    def test_header_keeps_key_findings_count_when_two_findings_cite_four_sources(self) -> None:
        entries = [_entry(i) for i in range(1, 6)]
        synthesis = {
            "executive_summary": "This briefing details 2 selected items.",
            "key_findings": [
                {
                    "topic": "AI",
                    "detail": (
                        "First finding (Source: https://example.com/study/1), "
                        "second source (Source: https://example.com/study/2), "
                        "third source (Source: https://example.com/study/3)."
                    ),
                },
                {
                    "topic": "Biop-C",
                    "detail": "Second finding (Source: https://example.com/study/4).",
                },
            ],
            "recommendations": [],
        }
        flat = _normalize_digest_product_context(
            {
                "title": "Medical Research — Premium Briefing",
                "domain": "medical-research",
                "generated_at": "2026-12-28 12:24 UTC",
                "entries": entries,
                "llm_synthesis": synthesis,
            },
            "medical-research",
            product_family="premium-briefing",
        )
        assert len(flat["references"]) == 4
        # #314 contract: "N selected items" counts the Key Findings the
        # briefing covers; a References list may cite several sources per item.
        assert "2 selected items" in flat["executive_summary"]

    def test_self_claim_gate_flags_selected_items_over_key_takeaways(self) -> None:
        body = (
            "# Medical Research — Premium Briefing\n"
            "## Executive Summary\n"
            "This briefing details 4 selected items.\n"
            "## Key Takeaways\n"
            "- First\n"
            "- Second\n"
            "## References\n"
            "1. **A** — https://example.com/1\n"
            "2. **B** — https://example.com/2\n"
            "3. **C** — https://example.com/3\n"
            "4. **D** — https://example.com/4\n"
        )
        defects = self_count_contradictions(body)
        assert any("4 selected items" in d for d in defects)


# ---------------------------------------------------------------------------
# 3. Sentence-boundary summary truncation
# ---------------------------------------------------------------------------


class TestSummarySentenceBoundary:
    def test_initial_d_is_not_a_sentence_boundary(self) -> None:
        content = (
            "Há 50 anos, morria Duarte Nuno de Bragança, o pretendente ao trono "
            "de Portugal após a morte de D. João IV de Portugal. Outra frase "
            "curta."
        )
        summary = _summary_from_content(content)
        # The first sentence runs past "D. João" (an initial, not a sentence
        # end) and stops at the real sentence end; both complete sentences fit
        # within the default budget, so the second is kept too (#1298).
        assert summary == (
            "Há 50 anos, morria Duarte Nuno de Bragança, o pretendente ao trono "
            "de Portugal após a morte de D. João IV de Portugal. Outra frase "
            "curta."
        )

    def test_fills_budget_with_rumor_then_conclusion(self) -> None:
        # D3 shape: a rumor sentence followed by the fact-check conclusion.
        rumor = "Nas redes, diz-se que a carta atribuída a Bill Gates é real."
        conclusion = "A carta atribuída a Bill Gates é falsa."
        summary = _summary_from_content(f"{rumor} {conclusion}")
        assert summary == f"{rumor} {conclusion}"

    def test_second_sentence_dropped_when_over_budget(self) -> None:
        # The second sentence alone fits the budget, but it does not fit next
        # to the first, so only the leading complete sentence is kept (#1298).
        first = "First sentence is short."
        second = "Second sentence fits alone."
        summary = _summary_from_content(f"{first} {second}", max_chars=40)
        assert summary == first

    def test_truncates_at_last_complete_sentence_not_mid_sentence(self) -> None:
        first = "First sentence is short."
        second = "Second sentence " + "word " * 60 + "ends here."
        summary = _summary_from_content(f"{first} {second}", max_chars=80)
        assert summary == first
        assert "\u2026" not in summary

    def test_no_complete_sentence_returns_empty(self) -> None:
        content = "A single sentence that is far longer than the limit " * 8 + "end."
        assert _summary_from_content(content, max_chars=40) == ""

    def test_body_without_sentence_end_returns_empty(self) -> None:
        assert _summary_from_content("no terminal punctuation here") == ""

    def test_entry_dropped_when_only_fragment_cannot_fit(self) -> None:
        entries = [
            _entry(1, title="Blocked summary", url="https://example.com/1"),
            {
                **{**_entry(2, title="Too long", url="https://example.com/2"), "summary": ""},
                "content": "A single very long sentence " * 12 + "end.",
            },
        ]
        kept = _fill_digest_summaries(entries)
        assert [e["entry_id"] for e in kept] == ["e1"]


# ---------------------------------------------------------------------------
# 4. Tutorial closer de-duplication
# ---------------------------------------------------------------------------


class TestTutorialCloserDeduplication:
    def test_repeated_for_students_frames_are_dropped_after_first(self) -> None:
        content = [
            {
                "heading": "One",
                "body": "Fact one. For students studying media, this matters.",
            },
            {
                "heading": "Two",
                "body": "Fact two. For students, this is the lesson about change.",
            },
            {
                "heading": "Three",
                "body": "Fact three. For students, compare the two cases.",
            },
        ]
        cleaned = _dedupe_tutorial_closers(content)
        assert "For students studying media" in cleaned[0]["body"]
        assert "Fact two." in cleaned[1]["body"]
        assert "For students" not in cleaned[1]["body"]
        assert cleaned[2]["body"] == "Fact three."

    def test_important_distinction_frame_only_once(self) -> None:
        content = [
            {
                "heading": "One",
                "body": "A. This is an important distinction for students: it teaches X.",
            },
            {
                "heading": "Two",
                "body": "B. This is an important distinction for students: it teaches Y.",
            },
        ]
        cleaned = _dedupe_tutorial_closers(content)
        assert "important distinction" in cleaned[0]["body"]
        assert "important distinction" not in cleaned[1]["body"]

    def test_mixed_student_framing_variants_collapse_to_one(self) -> None:
        content = [
            {
                "heading": "One",
                "body": "Fact one. For students studying media, this matters.",
            },
            {
                "heading": "Two",
                "body": (
                    "Fact two. This is an important distinction for students: "
                    "it teaches X. Understanding this helps students see why."
                ),
            },
        ]
        cleaned = _dedupe_tutorial_closers(content)
        assert "For students" in cleaned[0]["body"]
        assert cleaned[1]["body"] == "Fact two."


# ---------------------------------------------------------------------------
# 5. Cross-entry attribution
# ---------------------------------------------------------------------------

_P02_ENTRIES = [
    _entry(
        1,
        title="Embryo euploidy and cycle-level euploid embryo availability in women with diminished ovarian reserve.",
        url="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=43230868&retmode=xml",
    ),
    _entry(
        2,
        title="Biop-C: a low-input chromatin conformation capture assay enables genome-wide detection of balanced and unbalanced rearrangements.",
        url="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=43225576&retmode=xml",
    ),
    _entry(
        3,
        title="Multitasking Embedding for Embryo Blastocyst Grading Prediction (MEmEBG).",
        url="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=43232001&retmode=xml",
    ),
    _entry(
        4,
        title="Gated Transformer for Blastocyst Formation Prediction.",
        url="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=43232181&retmode=xml",
    ),
]


class TestCrossEntryAttribution:
    def test_conflicting_risk_title_is_dropped(self) -> None:
        bad = (
            "Gated transformer interpretability gap in MEmEBG single-task models "
            "(PubMed 43232001)."
        )
        fixed, removed = strip_cross_entry_attribution(bad, _P02_ENTRIES)
        assert fixed == ""
        assert removed == [bad]

    def test_matching_attribution_is_kept(self) -> None:
        good = "Gated Transformer predicts blastocyst formation (PubMed 43232181)."
        fixed, removed = strip_cross_entry_attribution(good, _P02_ENTRIES)
        assert fixed == good
        assert removed == []

    def test_premium_flat_context_drops_misattributed_risk(self) -> None:
        synthesis = {
            "executive_summary": "This briefing details 2 selected items.",
            "key_findings": [
                {
                    "topic": "AI",
                    "detail": (
                        "MEmEBG grades blastocysts "
                        "(Source: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=43232001&retmode=xml)."
                    ),
                },
                {
                    "topic": "Biop-C",
                    "detail": (
                        "Biop-C detects rearrangements "
                        "(Source: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=43225576&retmode=xml)."
                    ),
                },
            ],
            "risks": [
                {
                    "title": (
                        "Gated transformer interpretability gap in MEmEBG "
                        "single-task models (PubMed 43232001)"
                    ),
                    "likelihood": "Medium",
                    "impact": "High",
                    "mitigation": "Require documentation.",
                }
            ],
            "action_required": ["Evaluate both models."],
            "implications": ["Interpretability matters."],
            "recommendations": [],
        }
        flat = _normalize_digest_product_context(
            {
                "title": "Medical Research — Premium Briefing",
                "domain": "medical-research",
                "generated_at": "2026-12-28 12:24 UTC",
                "entries": _P02_ENTRIES,
                "llm_synthesis": synthesis,
            },
            "medical-research",
            product_family="premium-briefing",
        )
        assert flat["risks"][0]["title"] == ""
        # The other risk fields were not misattributed and survive.
        assert flat["risks"][0]["mitigation"] == "Require documentation."
