"""Issue #1237 — a digest summary must not name a country the source never names.

The observed defect (Portuguese-learning digest, entry 1): the article is about
Spain's Cortes Gerais, but the extraction's TL;DR said ``PP e Vox chegaram a um
acordo político em Portugal`` — a one-word country substitution the source does
not support.  G7's prose-entity check deliberately considers only multi-token
Title-Case runs (issue #1223), so a single-token country escaped it, and a flag
would not have removed the text anyway.

Three deterministic layers now close it:

1. :mod:`autoinfo.grounding` gains a country/demonym gazetteer
   (``ungrounded_geo_entities`` / ``strip_ungrounded_geo_claims``) — grounding
   is cross-lingual, because every surface form maps to one canonical entity.
2. G7 checks those single-token geo claims (``kind="geo_entity"``).
3. The extraction path repairs the prose before storage, and the digest
   re-checks each stored summary against its own source so entries already in
   the KB are corrected at render.

TDD: the G7 assertion and the repair/digest assertions are RED on main.
"""

from __future__ import annotations

from typing import Any

from autoinfo.grounding import (
    conflicting_entity_aliases,
    geo_entities,
    strip_conflicting_entity_aliases,
    strip_ungrounded_geo_claims,
    ungrounded_geo_entities,
)
from autoinfo.models import ExtractionResult, Item
from autoinfo.output.entries import _ground_digest_entry_summaries
from autoinfo.process import (
    _ground_extraction_entity_attribution,
    _ground_extraction_geo_claims,
)
from autoinfo.quality import G7EntityFactConsistency
from autoinfo.quality_constraints import SYNTHESIS_ENTITY_ATTRIBUTION_CONSTRAINT
from tests._freshness import fresh_date, fresh_iso

# ---------------------------------------------------------------------------
# Fixtures — the two observed sentences from the Portuguese digest
# ---------------------------------------------------------------------------

_TITLE = "PP e Vox com acordo. Populares vão liderar as Cortes Gerais"
_SOURCE = (
    "As presidências serão entregues ao PP, por ter sido o partido mais votado, "
    "enquanto o Vox irá integrar, pela primeira vez, as mesas do Congresso e do "
    "Senado. PP e Vox negoceiam acordo de Governo."
)
_TLDR = (
    "PP e Vox chegaram a um acordo político em Portugal. O PP, por ter sido o "
    "partido mais votado, ficará com as presidências das assembleias, enquanto o "
    "Vox integrará pela primeira vez as mesas do Congresso e do Senado. Ambos os "
    "partidos estão a negociar um acordo de Governo."
)

_TITLE_6 = 'OE. "Promulgar sem fiscalização é validação do Governo"'
_SOURCE_6 = (
    "O coordenador do Bloco de Esquerda, José Manuel Pureza, diz que se Seguro "
    'promulgar o OE "sem fiscalização do TC, é uma forma de validação" da '
    "postura do Governo perante a AR."
)
_TLDR_6 = (
    "José Manuel Pureza, coordinator of the Bloco de Esquerda, states that if "
    "Portuguese Prime Minister Passos Coelho (Seguro) promulgates the national "
    "budget (OE) without Constitutional Court (TC) oversight, it would "
    "constitute a form of validation of the Government's stance regarding the "
    "AR (Autoridade da Regulação or Assembly of the Republic). The statement "
    "reflects ongoing political tensions in Portugal over the constitutional "
    "review process of the state budget."
)


def _item(content: str = _SOURCE, title: str = _TITLE) -> Item:
    return Item(
        id="item-1237",
        source_name="observador",
        source_type="rss",
        source_platform="observador",
        source_url="https://observador.pt/2026/12/21/pp-e-vox/",
        title=title,
        content=content,
        content_type="text",
        collected_at=fresh_iso(7),
        language="pt",
        domain="portuguese-learning",
        topic_tags=[],
        quality_tier=1,
    )


def _extraction(tl_dr: str, key_points: list[str] | None = None) -> ExtractionResult:
    return ExtractionResult(
        item_id="item-1237",
        title=_TITLE,
        tl_dr=tl_dr,
        key_points=key_points or [],
        entities=[],
        relevance_score=95.0,
    )


# ---------------------------------------------------------------------------
# 1. Gazetteer / cross-lingual grounding
# ---------------------------------------------------------------------------


class TestGeoEntityGazetteer:
    def test_country_name_is_recognised(self) -> None:
        assert geo_entities("Um acordo em Portugal.") == ["Portugal"]

    def test_demonym_and_country_map_to_one_canonical(self) -> None:
        assert set(geo_entities("Portuguese Prime Minister, in Portugal")) == {"Portugal"}

    def test_cross_lingual_source_grounds_the_demonym(self) -> None:
        # A Portuguese source naming "português" grounds the English "Portuguese".
        assert ungrounded_geo_entities("O governo português anunciou.", "O governo de Portugal anunciou.") == []

    def test_country_absent_from_source_is_ungrounded(self) -> None:
        assert ungrounded_geo_entities(_TLDR, _SOURCE) == ["Portugal"]

    def test_different_country_is_ungrounded(self) -> None:
        assert ungrounded_geo_entities(
            "O governo anunciou medidas em Portugal.", "El gobierno de España anunció medidas."
        ) == ["Portugal"]

    def test_empty_corpus_yields_no_findings(self) -> None:
        assert ungrounded_geo_entities(_TLDR, "") == []


# ---------------------------------------------------------------------------
# 2. Deterministic repair
# ---------------------------------------------------------------------------


class TestStripUngroundedGeoClaims:
    def test_observed_country_substitution_is_removed(self) -> None:
        repaired, removed = strip_ungrounded_geo_claims(_TLDR, _SOURCE)
        assert "Portugal" not in repaired
        assert removed == ["Portugal"]
        # The grounded remainder is kept.
        assert "PP e Vox chegaram a um acordo político." in repaired

    def test_nationality_and_country_are_both_removed(self) -> None:
        repaired, removed = strip_ungrounded_geo_claims(_TLDR_6, _SOURCE_6)
        assert set(removed) == {"Portuguese", "Portugal"}
        assert "Portuguese" not in repaired
        assert " in Portugal" not in repaired
        assert "José Manuel Pureza" in repaired

    def test_grounded_summary_is_untouched(self) -> None:
        grounded = "O governo de Portugal anunciou medidas contra a seca."
        repaired, removed = strip_ungrounded_geo_claims(grounded, "O governo de Portugal anunciou.")
        assert repaired == grounded
        assert removed == []

    def test_summary_that_would_be_emptied_is_left_alone(self) -> None:
        # Never empty a summary to remove one word — G7 flags it instead.
        repaired, removed = strip_ungrounded_geo_claims("Portugal.", _SOURCE)
        assert repaired == "Portugal."
        assert removed == []

    def test_no_corpus_returns_text_unchanged(self) -> None:
        repaired, removed = strip_ungrounded_geo_claims(_TLDR, "")
        assert repaired == _TLDR
        assert removed == []


# ---------------------------------------------------------------------------
# 3. G7 flags the single-token geo claim (RED on main)
# ---------------------------------------------------------------------------


class TestG7GeoEntity:
    def test_country_substitution_is_flagged(self) -> None:
        result = G7EntityFactConsistency().check(_item(), _extraction(_TLDR))
        assert result.flagged is True, result.details
        claims = result.details["unsupported_claims"]
        assert any(c.get("kind") == "geo_entity" and c.get("claim") == "Portugal" for c in claims)

    def test_grounded_summary_is_not_flagged(self) -> None:
        result = G7EntityFactConsistency().check(
            _item(),
            _extraction("PP e Vox chegaram a um acordo político. O PP ficará com as presidências."),
        )
        assert result.flagged is False, result.details

    def test_honest_hedge_is_never_flagged(self) -> None:
        result = G7EntityFactConsistency().check(
            _item(),
            _extraction("The country was not disclosed; the parties reached an agreement."),
        )
        assert result.flagged is False, result.details


# ---------------------------------------------------------------------------
# 4. Extraction-path repair
# ---------------------------------------------------------------------------


class TestExtractionGeoRepair:
    def test_summary_is_repaired_before_storage(self) -> None:
        extraction = _ground_extraction_geo_claims(_extraction(_TLDR), _item())
        assert "Portugal" not in extraction.tl_dr
        assert "acordo político." in extraction.tl_dr

    def test_key_points_are_repaired(self) -> None:
        extraction = _ground_extraction_geo_claims(
            _extraction("Acordo político.", ["O acordo foi alcançado em Portugal."]),
            _item(),
        )
        assert extraction.key_points == ["O acordo foi alcançado."]


# ---------------------------------------------------------------------------
# 5. Digest render backstop (already-stored entries)
# ---------------------------------------------------------------------------


class TestDigestEntrySummaryGrounding:
    def test_stored_summary_is_corrected_at_render(self, tmp_path: Any) -> None:
        # The KB file tail also carries ``## Summary`` / ``## Key Points``;
        # grounding must use ONLY the ``## Original Content`` section, or the
        # stored (wrong) summary would ground itself.
        raw = tmp_path / "entry.md"
        raw.write_text(
            "---\ntitle: t\n---\n\n## Original Content\n"
            + _SOURCE
            + "\n\n## Summary\n"
            + _TLDR
            + "\n\n## Key Points\n- O acordo foi alcançado em Portugal.\n",
            encoding="utf-8",
        )
        entries: list[dict[str, Any]] = [
            {
                "entry_id": "e1",
                "title": _TITLE,
                "summary": _TLDR,
                "file_path": str(raw),
            }
        ]
        _ground_digest_entry_summaries(entries)
        assert "Portugal" not in entries[0]["summary"]
        assert "acordo político." in entries[0]["summary"]

    def test_entry_without_source_file_is_untouched(self) -> None:
        entries: list[dict[str, Any]] = [
            {"entry_id": "e1", "title": "t", "summary": _TLDR, "file_path": ""},
        ]
        _ground_digest_entry_summaries(entries)
        assert entries[0]["summary"] == _TLDR


# ---------------------------------------------------------------------------
# 6. Entity-name attribution fidelity (issue #1248)
# ---------------------------------------------------------------------------
#
# The same article's extraction TL;DR carried a SECOND defect the geo repair did
# not touch: it named a DIFFERENT person than the source states — "if Prime
# Minister Passos Coelho (Seguro) promulgates the national budget", where the
# source names only "Seguro".  The parenthetical alias is the tell: an alias
# pair whose two names name different entities is a substitution, and the
# grounded name is the one the source actually states.


class TestConflictingEntityAliases:
    def test_observed_substitution_is_detected(self) -> None:
        assert conflicting_entity_aliases(_TLDR_6, _SOURCE_6) == [
            ("Portuguese Prime Minister Passos Coelho", "Seguro")
        ]

    def test_grounded_expansion_is_not_a_conflict(self) -> None:
        text = "The Biop-C assay (Chromatin) detects rearrangements."
        corpus = "Biop-C is a Chromatin conformation capture assay."
        assert conflicting_entity_aliases(text, corpus) == []

    def test_empty_corpus_yields_no_findings(self) -> None:
        assert conflicting_entity_aliases(_TLDR_6, "") == []


class TestStripConflictingEntityAliases:
    def test_observed_substitution_is_resolved_to_the_grounded_name(self) -> None:
        repaired, removed = strip_conflicting_entity_aliases(_TLDR_6, _SOURCE_6)
        assert "Passos Coelho" not in repaired
        assert removed == ["Portuguese Prime Minister Passos Coelho"]
        # The grounded name and the rest of the sentence survive.
        assert "if Seguro promulgates the national budget (OE)" in repaired
        assert "José Manuel Pureza" in repaired

    def test_grounded_text_is_untouched(self) -> None:
        grounded = "José Manuel Pureza says Seguro promulgates the budget."
        repaired, removed = strip_conflicting_entity_aliases(grounded, _SOURCE_6)
        assert repaired == grounded
        assert removed == []

    def test_no_corpus_returns_text_unchanged(self) -> None:
        repaired, removed = strip_conflicting_entity_aliases(_TLDR_6, "")
        assert repaired == _TLDR_6
        assert removed == []


class TestExtractionAttributionRepair:
    def test_summary_is_repaired_before_storage(self) -> None:
        extraction = _ground_extraction_entity_attribution(
            _extraction(_TLDR_6), _item(_SOURCE_6, _TITLE_6)
        )
        assert "Passos Coelho" not in extraction.tl_dr
        assert "José Manuel Pureza" in extraction.tl_dr

    def test_key_points_are_repaired(self) -> None:
        extraction = _ground_extraction_entity_attribution(
            _extraction(
                "Acordo político.",
                ["If Prime Minister Passos Coelho (Seguro) promulgates the OE."],
            ),
            _item(_SOURCE_6, _TITLE_6),
        )
        assert "Passos Coelho" not in extraction.key_points[0]


class TestDigestEntryAttributionGrounding:
    def test_stored_summary_is_corrected_at_render(self, tmp_path: Any) -> None:
        raw = tmp_path / "entry.md"
        raw.write_text(
            "---\ntitle: t\n---\n\n## Original Content\n"
            + _SOURCE_6
            + "\n\n## Summary\n"
            + _TLDR_6
            + "\n",
            encoding="utf-8",
        )
        entries: list[dict[str, Any]] = [
            {
                "entry_id": "e1",
                "title": _TITLE_6,
                "summary": _TLDR_6,
                "file_path": str(raw),
            }
        ]
        _ground_digest_entry_summaries(entries)
        assert "Passos Coelho" not in entries[0]["summary"]
        assert "Seguro" in entries[0]["summary"]


class TestSynthesisEntityAttributionConstraint:
    def test_digest_prompt_carries_the_constraint(self) -> None:
        from autoinfo.output import _build_digest_llm_prompt

        prompt = _build_digest_llm_prompt([_entry(1)], product_family="digest")
        assert SYNTHESIS_ENTITY_ATTRIBUTION_CONSTRAINT in prompt
        assert "merge two entities" in prompt

    def test_extraction_constraint_names_the_attribution_failure(self) -> None:
        from autoinfo.llm import EXTRACTION_ENTITY_FIDELITY_CONSTRAINT

        assert "merge two entities" in EXTRACTION_ENTITY_FIDELITY_CONSTRAINT
        assert "a bank is not a hospital" in EXTRACTION_ENTITY_FIDELITY_CONSTRAINT

    def test_report_prompt_carries_the_constraint(self) -> None:
        from autoinfo.output.report import _build_report_synthesis_prompt

        prompt = _build_report_synthesis_prompt("entries", product_family="premium-briefing")
        assert SYNTHESIS_ENTITY_ATTRIBUTION_CONSTRAINT in prompt
        assert "merge two entities" in prompt

    def test_report_path_resolves_alias_substitution(self) -> None:
        from unittest.mock import MagicMock, patch

        from autoinfo.llm import LLMExtractor
        from autoinfo.output import PRODUCT_TEMPLATES, generate_report

        template = next(
            row["template"] for row in PRODUCT_TEMPLATES if row["name"] == "premium-briefing"
        )
        grouping = ExtractionResult(
            item_id="_report_llm_call",
            title="Groups",
            custom_fields={
                "groups": [
                    {
                        "theme": "Politics",
                        "description": "Budget.",
                        "entry_ids": ["entry-001"],
                    }
                ]
            },
        )
        synthesis = (
            "## Executive Summary\n"
            "If Portuguese Prime Minister Passos Coelho (Seguro) promulgates the "
            "budget, tensions rise.\n\n"
            "## Key Findings\n"
            "- Seguro may promulgate the national budget.\n\n"
            "## Recommendations\n"
            "- Track the budget process.\n"
        )
        entry: dict[str, Any] = {
            "entry_id": "entry-001",
            "title": _TITLE_6,
            "summary": _SOURCE_6,
            "source_url": "https://example.com/oe",
            "source_type": "api",
            "source_platform": "pubmed",
            "domain": "medical-research",
            "relevance_score": 99.0,
            "language": "en",
            "tags": "[]",
            "tier": "01-Raw",
        }
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch.object(LLMExtractor, "extract", MagicMock(side_effect=[grouping])),
            patch(
                "autoinfo.output._call_llm_for_report_synthesis",
                MagicMock(return_value=synthesis),
            ),
        ):
            store = MagicMock()
            store.list_entries.return_value = [entry]
            mock_kb_cls.return_value = store
            result = generate_report(
                domain="medical-research",
                format="markdown",
                report_type="standard",
                product_template=template,
            )
        assert isinstance(result, str)
        assert "Passos Coelho" not in result
        assert "Seguro" in result


class TestDigestSynthesisAliasGrounding:
    def test_exec_summary_alias_is_resolved_against_entries(self) -> None:
        from autoinfo.output import _normalize_digest_product_context

        ctx: dict[str, Any] = {
            "title": "Portuguese Learning — Digest",
            "domain": "portuguese-learning",
            "generated_at": fresh_date(0),
            "entries": [
                {
                    "entry_id": "e1",
                    "title": "OE",
                    "summary": "José Manuel Pureza diz que se Seguro promulgou o OE.",
                    "source_url": "https://example.org/1",
                    "source_type": "rss",
                    "source_platform": "observador",
                    "tier": "01-Raw",
                }
            ],
            "llm_synthesis": {
                "executive_summary": (
                    "If Prime Minister Passos Coelho (Seguro) promulgates the budget."
                ),
                "key_findings": [
                    {"topic": "OE", "detail": "Passos Coelho (Seguro) signs the budget."}
                ],
                "recommendations": [],
            },
        }
        flat = _normalize_digest_product_context(
            ctx, "portuguese-learning", product_family="digest"
        )
        assert "Passos Coelho" not in flat["executive_summary"]
        assert "Seguro" in flat["executive_summary"]
        assert "Passos Coelho" not in flat["key_findings"][0]["text"]


class TestReportSynthesisAliasGrounding:
    def test_report_exec_summary_alias_is_resolved(self) -> None:
        from unittest.mock import MagicMock, patch

        from autoinfo.llm import LLMExtractor
        from autoinfo.output import PRODUCT_TEMPLATES, generate_report

        template = next(
            row["template"] for row in PRODUCT_TEMPLATES if row["name"] == "premium-briefing"
        )
        synthesis = (
            "## Executive Summary\nThis briefing details 1 selected item. If Prime "
            "Minister Passos Coelho (Seguro) promulgates the budget.\n\n"
            "## Key Findings\n- The budget proceeds (Source: https://example.com/1).\n"
        )
        grouping = ExtractionResult(
            item_id="_report_llm_call",
            title="Groups",
            custom_fields={
                "groups": [{"theme": "T", "description": "D", "entry_ids": ["entry-001"]}]
            },
        )
        entries: list[dict[str, Any]] = [
            {
                "entry_id": "entry-001",
                "title": "OE",
                "summary": "José Manuel Pureza diz que se Seguro promulgou o OE.",
                "source_url": "https://example.com/1",
                "source_type": "api",
                "source_platform": "pubmed",
                "domain": "medical-research",
                "relevance_score": 99.0,
                "language": "en",
                "tags": "[]",
                "tier": "01-Raw",
            }
        ]
        with (
            patch("autoinfo.output.KBStore") as mock_kb_cls,
            patch.object(LLMExtractor, "extract", MagicMock(side_effect=[grouping])),
            patch(
                "autoinfo.output._call_llm_for_report_synthesis",
                MagicMock(return_value=synthesis),
            ),
        ):
            store = MagicMock()
            store.list_entries.return_value = entries
            mock_kb_cls.return_value = store
            result = generate_report(
                domain="medical-research",
                format="markdown",
                report_type="standard",
                product_template=template,
            )
        assert isinstance(result, str)
        assert "Passos Coelho" not in result
        assert "Seguro" in result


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
