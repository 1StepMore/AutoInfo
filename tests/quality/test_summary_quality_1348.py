"""Issue #1348 — ingest summary quality: sentence boundary, count consistency.

1. The "Irão. Especialistas" concatenation in the stored Brent summary was not
   a ``summary[:N]`` truncation: the person-name repair regex allowed ``.``
   inside a token and matched ``Irão. Especialistas`` as one two-token name,
   replacing both with ``Especialistas`` and gluing two sentences together.
   A name token must never cross sentence punctuation.
2. The Peniche summary said "Dois indivíduos" while the source URL slug said
   ``tres-pessoas``; the body's "2 facas" made the number look grounded to the
   token check.  A lightweight count check reconciles a summary count that
   contradicts the source headline's count for the same event.
3. The extraction prompt now requires preserving the source's grammatical
   form for names and its stated counts (the ``A EUA`` class of defect).
"""

from __future__ import annotations

from autoinfo.grounding import (
    collect_canonical_person_names,
    reconcile_summary_with_source_numbers,
    strip_entity_attribution_residuals,
)
from autoinfo.llm import EXTRACTION_ENTITY_FIDELITY_CONSTRAINT
from autoinfo.models import ExtractionResult, Item
from autoinfo.process import _ground_extraction_entity_attribution
from tests._freshness import fresh_iso


def _item(title: str, content: str, url: str) -> Item:
    return Item(
        id="item-1348",
        source_name="observador",
        source_type="rss",
        source_platform="observador",
        source_url=url,
        title=title,
        content=content,
        content_type="text",
        collected_at=fresh_iso(1),
        language="pt",
        domain="portuguese-learning",
        topic_tags=[],
        quality_tier=1,
    )


def _extraction(tl_dr: str) -> ExtractionResult:
    return ExtractionResult(
        item_id="item-1348",
        title="",
        tl_dr=tl_dr,
        key_points=[],
        entities=[],
        relevance_score=50.0,
    )


class TestSentenceBoundaryNotMerged:
    def test_person_repair_keeps_the_sentence_boundary(self) -> None:
        title = "Excedente de oferta faz cair Brent para 89 d\u00f3lares"
        content = (
            "Tens\u00f5es no estreito de Ormuz e impasse nas negocia\u00e7\u00f5es "
            "EUA-Ir\u00e3o n\u00e3o travam queda do crude. Especialistas avisam que "
            "pre\u00e7os podem continuar a descer em janeiro."
        )
        summary = (
            "O excedente de oferta fez cair o pre\u00e7o do Brent para 89 d\u00f3lares, "
            "apesar das tens\u00f5es no estreito de Ormuz e do impasse nas "
            "negocia\u00e7\u00f5es entre os EUA e o Ir\u00e3o. Especialistas avisam que os "
            "pre\u00e7os podem continuar a descer em janeiro."
        )
        corpus = f"{title}\n{content}"
        repaired, _removed = strip_entity_attribution_residuals(
            summary,
            title=title,
            corpus=corpus,
            canonical_names=collect_canonical_person_names([corpus]),
        )
        assert "Ir\u00e3o. Especialistas" in repaired
        assert "EUA e o Especialistas" not in repaired


class TestTitleNumberConsistency:
    def test_contradicting_person_count_is_reconciled_to_headline(self) -> None:
        item = _item(
            title="Esfaqueados em Peniche. Pol\u00edcia investiga ajuste de contas",
            content=(
                "Confrontos deram-se no dia em que ia decorrer uma festa da "
                "comunidade timorense. Encontradas 2 facas no local."
            ),
            url=(
                "https://observador.pt/especiais/"
                "tres-pessoas-esfaqueadas-em-peniche-policia-investiga-ajuste-de-contas/"
            ),
        )
        summary = (
            "Dois indiv\u00edduos foram esfaqueados em Peniche, num epis\u00f3dio que a "
            "Pol\u00edcia est\u00e1 a investigar como poss\u00edvel ajuste de contas. "
            "Os confrontos ocorreram no dia em que ia decorrer uma festa da "
            "comunidade timorense, e duas facas foram encontradas no local."
        )
        repaired = _ground_extraction_entity_attribution(_extraction(summary), item)
        assert "Tr\u00eas indiv\u00edduos" in repaired.tl_dr
        assert "Dois indiv\u00edduos" not in repaired.tl_dr
        # The unrelated "duas facas" count stays untouched.
        assert "duas facas" in repaired.tl_dr

    def test_corroborated_headline_count_is_untouched(self) -> None:
        summary = "O Brent caiu para 89 d\u00f3lares em dezembro."
        repaired, changes = reconcile_summary_with_source_numbers(
            summary,
            title="Excedente de oferta faz cair Brent para 89 d\u00f3lares",
            source_url=(
                "https://observador.pt/2026/12/29/"
                "cotacao-do-brent-cai-086-para-8937-dolares/"
            ),
        )
        assert repaired == summary
        assert changes == []


def test_extraction_prompt_constrains_grammar_and_counts() -> None:
    assert "grammatical form" in EXTRACTION_ENTITY_FIDELITY_CONSTRAINT
    assert "number or count" in EXTRACTION_ENTITY_FIDELITY_CONSTRAINT
