"""Issue #1223 — G7 flags proper nouns in the summary prose that the source
never names.

The observed misattribution ("Portuguese Prime Minister Passos Coelho" for a
source naming only "Seguro") lived in the ``tl_dr`` prose, not in the
structured ``entities`` list, so the pre-existing G7 entity check could not see
it.  G7 now also checks multi-token proper nouns from the extraction prose
(title / TL;DR / key points) against the source.  Deterministic, no LLM, and
honest hedges are never flagged.
"""

from __future__ import annotations

from autoinfo.models import ExtractionResult, Item
from autoinfo.quality import G7EntityFactConsistency

_SOURCE = (
    "O coordenador do Bloco de Esquerda, Jos\u00e9 Manuel Pureza, afirma que se "
    "Seguro promulgar o Or\u00e7amento do Estado sem fiscaliza\u00e7\u00e3o do "
    "Tribunal Constitucional, isso seria uma valida\u00e7\u00e3o do Governo."
)


def _item(content: str = _SOURCE, title: str = "OE e fiscaliza\u00e7\u00e3o") -> Item:
    return Item(
        id="item-1223-g7",
        source_name="observador",
        source_type="rss",
        source_platform="observador",
        source_url="https://observador.pt/programas/o-sof-do-parlamento/",
        title=title,
        content=content,
        content_type="text",
        collected_at="2026-12-23T00:00:00Z",
        language="pt",
        domain="portuguese-learning",
        topic_tags=[],
        quality_tier=1,
    )


def _extraction(tl_dr: str) -> ExtractionResult:
    return ExtractionResult(
        item_id="item-1223-g7",
        title="OE e fiscaliza\u00e7\u00e3o",
        tl_dr=tl_dr,
        key_points=[],
        entities=[],
        relevance_score=90.0,
    )


class TestProseEntityGrounding:
    def test_invented_person_name_is_flagged(self) -> None:
        result = G7EntityFactConsistency().check(
            _item(),
            _extraction(
                "Jos\u00e9 Manuel Pureza afirma que o primeiro-ministro Passos Coelho "
                "promulgar\u00e1 o Or\u00e7amento do Estado."
            ),
        )
        assert result.flagged is True
        claims = result.details["unsupported_claims"]
        assert any(c.get("kind") == "prose_entity" for c in claims)
        assert any("Passos Coelho" in str(c.get("claim")) for c in claims)

    def test_grounded_prose_is_not_flagged(self) -> None:
        result = G7EntityFactConsistency().check(
            _item(),
            _extraction(
                "Jos\u00e9 Manuel Pureza, do Bloco de Esquerda, afirma que Seguro "
                "promulgar\u00e1 o Or\u00e7amento do Estado."
            ),
        )
        assert result.flagged is False, result.details

    def test_honest_hedge_is_never_flagged(self) -> None:
        result = G7EntityFactConsistency().check(
            _item(),
            _extraction(
                "The name of the acting president was not disclosed; a report "
                "mentions Passos Coelho."
            ),
        )
        assert result.flagged is False, result.details
