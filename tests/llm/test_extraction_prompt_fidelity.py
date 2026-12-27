"""Issues #1223 / #1224 — the extraction prompt grounds entities and stays
domain-agnostic.

#1223: the extraction prompt carried no entity-fidelity rule, so a Portuguese
digest summary attributed a statement to "Portuguese Prime Minister Passos
Coelho" when the article named only "Seguro".  The prompt now carries
``EXTRACTION_ENTITY_FIDELITY_CONSTRAINT``.

#1224: ``FIELD_DESCRIPTIONS["relevance_score"]`` read "indicating relevance to
medical research" — a hard-coded demo-domain phrase that leaked into every
non-medical extraction prompt and made the model echo cross-domain boilerplate
("It contains no medical or health-related information.") into a politics
digest.  The description is now domain-agnostic.
"""

from __future__ import annotations

from autoinfo.config import Config
from autoinfo.llm import (
    EXTRACTION_ENTITY_FIDELITY_CONSTRAINT,
    FIELD_DESCRIPTIONS,
    LLMExtractor,
)
from autoinfo.models import Item


def _item() -> Item:
    return Item(
        id="item-1223",
        source_name="observador",
        source_type="rss",
        source_platform="observador",
        source_url="https://observador.pt/programas/o-sof-do-parlamento/",
        title="OE. Promulgar sem fiscaliza\u00e7\u00e3o \u00e9 valida\u00e7\u00e3o do Governo",
        content=(
            "Jos\u00e9 Manuel Pureza, coordenador do Bloco de Esquerda, afirma que "
            "se Seguro promulgar o Or\u00e7amento do Estado sem fiscaliza\u00e7\u00e3o "
            "do Tribunal Constitucional, isso seria uma valida\u00e7\u00e3o do Governo."
        ),
        content_type="text",
        collected_at="2026-12-23T00:00:00Z",
        language="pt",
        domain="portuguese-learning",
        topic_tags=[],
        quality_tier=1,
    )


class TestRelevanceFieldDescriptionIsDomainAgnostic:
    def test_does_not_name_a_demo_domain(self) -> None:
        assert "medical research" not in FIELD_DESCRIPTIONS["relevance_score"].lower()
        assert "medical" not in FIELD_DESCRIPTIONS["relevance_score"].lower()

    def test_names_the_configured_domain(self) -> None:
        assert "domain" in FIELD_DESCRIPTIONS["relevance_score"].lower()


class TestExtractionPromptEntityFidelity:
    def test_system_prompt_carries_the_constraint(self) -> None:
        system, _user = LLMExtractor(config=Config())._build_prompt(_item())
        assert EXTRACTION_ENTITY_FIDELITY_CONSTRAINT in system

    def test_system_prompt_is_domain_agnostic(self) -> None:
        system, _user = LLMExtractor(config=Config())._build_prompt(_item())
        assert "medical research" not in system.lower()

    def test_constraint_names_the_misattribution_failure(self) -> None:
        # The pinned constraint must say the two things that would have prevented
        # the observed defects: do not add/substitute a name or place, and do
        # not add domain boilerplate.
        assert "substitute" in EXTRACTION_ENTITY_FIDELITY_CONSTRAINT
        assert "boilerplate" in EXTRACTION_ENTITY_FIDELITY_CONSTRAINT
