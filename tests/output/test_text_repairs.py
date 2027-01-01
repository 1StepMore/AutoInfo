"""Deterministic repairs for the M8 floor-layer residues (issue #1330).

Each class of residue the M8 blind review found in the p01/p03 products gets
one repair here, and each repair is the exact inverse of a deterministic check
in :mod:`autoinfo.output.content_checks`.  The inputs are synthetic: the sample
text is never written into a test or a regex.
"""

from __future__ import annotations

import pytest

from autoinfo.output.content_checks import deterministic_issues
from autoinfo.output.text_repairs import (
    deterministic_repair,
    repair_entity_titles,
    repair_fragment_sentences,
    repair_further_reading_source_names,
    repair_label_mixing,
    repair_pt_misspellings,
    repair_unbalanced_quotes,
)


def _kinds(text: str, product_type: str = "DIGEST", language: str = "") -> list[str]:
    return [
        issue.kind
        for issue in deterministic_issues(
            text, product_type=product_type, language=language
        )
    ]


class TestBulletSentenceCompletion:
    def test_lowercase_bullet_is_capitalized_and_terminated(self) -> None:
        text = "- acredita ter abatido um míssil de cruzeiro no centro do país"
        out = repair_fragment_sentences(text)
        assert out == "- Acredita ter abatido um míssil de cruzeiro no centro do país."

    def test_short_bullet_is_untouched(self) -> None:
        text = "- short item"
        assert repair_fragment_sentences(text) == text

    def test_meta_summary_lowercase_is_capitalized(self) -> None:
        text = "**Summary**: abateu um aparelho aéreo suspeito no centro do país."
        assert repair_fragment_sentences(text) == (
            "**Summary**: Abateu um aparelho aéreo suspeito no centro do país."
        )

    def test_fenced_code_is_untouched(self) -> None:
        text = "```\n- a lowercase bullet that is long enough to be a fragment\n```"
        assert repair_fragment_sentences(text) == text

    def test_link_only_bullet_is_untouched(self) -> None:
        text = "- [View Source](https://example.com/a/very/long/path/name)"
        assert repair_fragment_sentences(text) == text

    def test_repaired_bullet_no_longer_reports_a_fragment(self) -> None:
        text = "- Ameaças crescentes de cibersegurança nos setores bancário e público\n"
        assert "fragment" in _kinds(text)
        assert "fragment" not in _kinds(deterministic_repair(text))

    def test_trailing_newline_is_preserved(self) -> None:
        text = "- Ameaças crescentes de cibersegurança nos setores bancário e público.\n"
        assert deterministic_repair(text).endswith("\n")


class TestUnbalancedQuotes:
    def test_mixed_quote_styles_are_balanced(self) -> None:
        text = '### 58. Marcelo faz \u201cbrinde especial" a Seguro'
        out = repair_unbalanced_quotes(text)
        assert out.count('"') % 2 == 0
        assert out.count("\u201c") == out.count("\u201d")
        assert "unbalanced_quote" not in _kinds(out)

    def test_balanced_line_is_untouched(self) -> None:
        text = 'He said "hello" and left.'
        assert repair_unbalanced_quotes(text) == text

    def test_url_line_is_untouched(self) -> None:
        text = '**Title with a stray " quote** — https://example.com/a?b="c'
        assert repair_unbalanced_quotes(text) == text


class TestLabelMixing:
    def test_minority_label_is_normalized_to_the_majority(self) -> None:
        text = (
            "[View Source](https://a.example/1)\n"
            "[View Source](https://a.example/2)\n"
            "[Ver Fonte](https://a.example/3)\n"
        )
        out = repair_label_mixing(text)
        assert "[Ver Fonte]" not in out
        assert out.count("[View Source]") == 3
        assert "label_mixing" not in _kinds(out)

    def test_tie_without_a_majority_is_left_alone(self) -> None:
        text = "[View Source](https://a.example/1)\n[Ver Fonte](https://a.example/2)\n"
        assert repair_label_mixing(text) == text


class TestPortugueseMisspellings:
    def test_known_misspellings_are_fixed(self) -> None:
        text = "O probição geral e o ex-diretorda comunicação."
        out = repair_pt_misspellings(text, "pt")
        assert "probição" not in out
        assert "proibição" in out
        assert "diretorda" not in out
        assert "diretora" in out

    def test_capitalized_misspelling_keeps_its_case(self) -> None:
        assert repair_pt_misspellings("Probição geral.", "pt") == "Proibição geral."

    def test_non_portuguese_product_is_untouched(self) -> None:
        text = "O probição geral."
        assert repair_pt_misspellings(text, "en") == text

    def test_misspelling_is_reported_for_portuguese_only(self) -> None:
        assert "pt_misspelling" in _kinds("O probição geral.", language="pt")
        assert "pt_misspelling" not in _kinds("O probição geral.", language="en")


class TestEntityTitleConsistency:
    def test_same_role_is_normalized_to_the_majority_gender(self) -> None:
        text = (
            "O Ministro da Saúde apresentou o plano.\n"
            "A Ministra da Saúde aprovou o texto.\n"
            "A Ministra da Saúde falou à imprensa.\n"
        )
        out = repair_entity_titles(text)
        assert out.count("Ministra da Saúde") == 3
        assert "Ministro da Saúde" not in out
        assert "title_inconsistency" not in _kinds(out)

    def test_different_roles_are_left_alone(self) -> None:
        text = "O Ministro cubano dos Negócios Estrangeiros. A Ministra da Saúde falou."
        assert repair_entity_titles(text) == text

    def test_title_inside_a_url_slug_is_not_a_mention(self) -> None:
        text = (
            "https://example.com/insultos-de-diretor-municipal\n"
            "A Diretora-Geral falou.\n"
        )
        assert repair_entity_titles(text) == text
        assert "title_inconsistency" not in _kinds(text)


class TestFurtherReadingSourceName:
    @staticmethod
    def _product() -> str:
        return (
            "# Lesson\n\n"
            "## Sources\n\n"
            "1. **The 2027 In-and-Out List** — https://example.com/list\n"
            "2. **Disneyland Was Built in Just One Year** — https://example.com/dl\n\n"
            "## Further Reading\n\n"
            "- Inside Higher Education — ongoing coverage (Source: https://example.com/list)\n"
            "- Disneyland Was Built in Just One Year — explores the making "
            "(Source: https://example.com/dl)\n"
        )

    def test_ungrounded_name_is_rewritten_to_the_sources_title(self) -> None:
        out = repair_further_reading_source_names(self._product())
        assert "Inside Higher Education" not in out
        assert "- The 2027 In-and-Out List — ongoing coverage" in out

    def test_grounded_name_is_kept(self) -> None:
        out = repair_further_reading_source_names(self._product())
        assert "Disneyland Was Built in Just One Year — explores" in out

    def test_check_reports_only_the_ungrounded_name(self) -> None:
        issues = [
            i
            for i in deterministic_issues(self._product(), product_type="TUTORIAL")
            if i.kind == "further_reading_source_name"
        ]
        assert [i.quote for i in issues] == ["Inside Higher Education"]


class TestDeterministicRepairEntry:
    def test_repair_is_idempotent(self) -> None:
        text = (
            "**Summary**: acredita ter abatido um míssil de cruzeiro no país.\n"
            "[View Source](https://a.example/1)\n"
            "[View Source](https://a.example/2)\n"
            "[Ver Fonte](https://a.example/3)\n"
            "O probição geral.\n"
        )
        once = deterministic_repair(text, product_type="DIGEST", language="pt")
        twice = deterministic_repair(once, product_type="DIGEST", language="pt")
        assert once == twice

    def test_repair_does_not_introduce_new_check_findings(self) -> None:
        text = (
            "**Summary**: acredita ter abatido um míssil de cruzeiro no país.\n"
            "### Faz \u201cbrinde especial\" a Seguro\n"
            "[View Source](https://a.example/1)\n"
            "[Ver Fonte](https://a.example/2)\n"
            "O probição geral.\n"
        )
        before = set(_kinds(text, language="pt"))
        after = set(_kinds(deterministic_repair(text, language="pt"), language="pt"))
        assert after <= before


class TestReviewPassUsesDeterministicRepair:
    def test_review_and_repair_repairs_without_an_llm_key(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from autoinfo.output.review_pass import review_and_repair

        monkeypatch.setattr(
            "autoinfo.output._llm_key_available", lambda cfg=None: False
        )
        text = "**Summary**: acredita ter abatido um míssil de cruzeiro no país."
        out, _unresolved = review_and_repair(text, product_type="DIGEST", language="pt")
        assert out == "**Summary**: Acredita ter abatido um míssil de cruzeiro no país."

    def test_review_guard_rejects_a_label_rewrite(self) -> None:
        from autoinfo.output.review_pass import _replacement_block_reason

        assert _replacement_block_reason("[View Source]", "[Ver Fonte]") == (
            "markdown label set changed"
        )
        assert _replacement_block_reason("[View Source]", "[View Source]") is None


class TestGenerationConstraint:
    """The deterministic repair is the backstop; the prompt is the first line."""

    def test_digest_synthesis_prompt_asks_for_complete_sentences(self) -> None:
        from autoinfo.output import _build_digest_llm_prompt
        from autoinfo.quality_constraints import (
            SYNTHESIS_COMPLETE_SENTENCE_CONSTRAINT,
        )

        prompt = _build_digest_llm_prompt(
            [{"title": "T", "summary": "S"}], product_family="digest"
        )
        assert SYNTHESIS_COMPLETE_SENTENCE_CONSTRAINT in prompt
        assert "complete sentence" in prompt

    def test_report_synthesis_prompt_asks_for_complete_sentences(self) -> None:
        from autoinfo.output.report import _build_report_synthesis_prompt
        from autoinfo.quality_constraints import (
            SYNTHESIS_COMPLETE_SENTENCE_CONSTRAINT,
        )

        prompt = _build_report_synthesis_prompt("Entry: T \u2014 S")
        assert SYNTHESIS_COMPLETE_SENTENCE_CONSTRAINT in prompt
