"""Tests for M5.4 B content gate: deterministic checks + bounded review pass."""

from __future__ import annotations

import json
from datetime import date, timedelta
from typing import Any
from unittest.mock import MagicMock

from autoinfo.output import generate_digest
from autoinfo.output.content_checks import (
    ContentIssue,
    balance_quotes,
    deterministic_issues,
    fragment_reason,
    is_fragment_text,
)
from autoinfo.output.entries import _ground_digest_entry_summaries
from autoinfo.output.review_pass import (
    _response_text,
    _split_chunks,
    _split_long_block,
    infer_language,
    review_and_repair,
)


def _kinds(text: str, *, product_type: str = "DIGEST", language: str = "") -> list[str]:
    return [i.kind for i in deterministic_issues(text, product_type=product_type, language=language)]


def test_placeholder_positive_and_negative() -> None:
    text = "Resumo com TODO, um bloco Lorem ipsum e token {{ title }} e {name}."
    issues = deterministic_issues(text, product_type="DIGEST")
    assert any(i.kind == "placeholder" for i in issues)
    assert any("TODO" in i.quote for i in issues)
    assert any("{{ title }}" in i.quote for i in issues)
    assert any(i.kind == "placeholder_leak" for i in issues)

    clean = "A empresa anunciou hoje um novo produto para o mercado europeu."
    assert deterministic_issues(clean, product_type="DIGEST") == []


def test_placeholder_leak_detects_reviewer_instructions() -> None:
    leaked = (
        "**Summary**: Remove this placeholder entirely before publishing; "
        "replace with actual substantive summary points.\n"
        "TODO: finish this section.\n"
        "Um bloco de placeholder e outro Lorem ipsum.\n"
    )
    issues = [
        i
        for i in deterministic_issues(leaked, product_type="DIGEST")
        if i.kind == "placeholder_leak"
    ]
    assert len(issues) == 3
    assert any("Remove this placeholder" in i.quote for i in issues)
    assert any("TODO:" in i.quote for i in issues)
    assert any("Lorem ipsum" in i.quote for i in issues)

    clean = "O resumo descreve os pontos principais da notícia."
    assert not any(
        i.kind == "placeholder_leak"
        for i in deterministic_issues(clean, product_type="DIGEST")
    )


def test_untranslated_positive_and_negative() -> None:
    english = (
        "The company announced a new product for the market. "
        "It will be available for the customers in the region."
    )
    issues = deterministic_issues(english, product_type="DIGEST", language="pt")
    assert any(i.kind == "untranslated" for i in issues)

    portuguese = (
        "A empresa anunciou um novo produto para o mercado europeu. "
        "O lançamento será disponibilizado aos clientes na próxima semana."
    )
    assert not any(
        i.kind == "untranslated"
        for i in deterministic_issues(portuguese, product_type="DIGEST", language="pt")
    )
    assert not any(
        i.kind == "untranslated"
        for i in deterministic_issues(english, product_type="DIGEST", language="en")
    )


def test_untranslated_single_sentence_summary() -> None:
    text = (
        "## Summary\n\n"
        "The company announced a new product for the market this week.\n"
    )
    issues = deterministic_issues(text, product_type="DIGEST", language="pt")
    assert any(i.kind == "untranslated" for i in issues)

    meta = "**Source**: The company announced a new product for the market this week."
    assert not any(
        i.kind == "untranslated"
        for i in deterministic_issues(meta, product_type="DIGEST", language="pt")
    )

    summary_line = (
        "**Summary**: The article is a brief note on the market outlook for this year."
    )
    issues = deterministic_issues(summary_line, product_type="DIGEST", language="pt")
    assert any(
        i.kind == "untranslated" and i.quote.startswith("The article is a brief note")
        for i in issues
    )


def test_untranslated_multi_sentence_and_low_stopword_summaries() -> None:
    two_sentence = (
        "**Summary**: The article is a brief note by Alberto Gonçalves recalling "
        "details of Clint Eastwood's career on the day of the film star's death. "
        "It is a cultural retrospective rather than a medical or scientific piece."
    )
    assert any(
        i.kind == "untranslated"
        for i in deterministic_issues(two_sentence, product_type="DIGEST", language="pt")
    )
    lufthansa = (
        "**Summary**: Lufthansa group airlines suspended overflights airspace for "
        "at least 24 hours as a preventive measure, following a restriction "
        "established by U.S. authorities."
    )
    assert any(
        i.kind == "untranslated"
        for i in deterministic_issues(lufthansa, product_type="DIGEST", language="pt")
    )


def test_untranslated_does_not_flag_portuguese_low_marker_sentence() -> None:
    pt = "A família anunciou a morte mas não revelou as causas do óbito."
    assert not any(
        i.kind == "untranslated"
        for i in deterministic_issues(pt, product_type="DIGEST", language="pt")
    )


def test_further_reading_requires_source() -> None:
    missing = (
        "## Further Reading\n"
        "- *The Disneylands* by Walt Disney (original essays on park design philosophy)\n"
    )
    issues = deterministic_issues(missing, product_type="REPORT")
    assert any(i.kind == "further_reading_no_source" for i in issues)

    sourced = (
        "## Further Reading\n"
        "- *The Disneylands* — https://example.com/disneylands\n"
        "- Theme park design (Source: https://example.com/design)\n"
    )
    assert not any(
        i.kind == "further_reading_no_source"
        for i in deterministic_issues(sourced, product_type="REPORT")
    )


def test_fragment_positive_and_negative() -> None:
    lowercase = "- the company announced a new product for the market today."
    assert "fragment" in _kinds(lowercase)

    truncated = "- This summary sentence has no terminal punctuation at its end"
    assert "fragment" in _kinds(truncated)

    clean = "- A empresa anunciou um novo produto para o mercado hoje."
    assert "fragment" not in _kinds(clean)


def test_fragment_ignores_metadata_urls_and_headings() -> None:
    meta = "**Domain**: Portuguese Learning\n**Period**: 2026\n**Generated**: today"
    url_line = "- **标题** — https://example.com/article"
    heading = "### 标题 de seção"
    assert "fragment" not in _kinds(meta)
    assert "fragment" not in _kinds(url_line)
    assert "fragment" not in _kinds(heading)

    fragment = "acredita ter abatido os rivais no campeonato regional"
    assert "fragment" in _kinds(fragment)


def test_fragment_checks_summary_meta_text() -> None:
    text = "**Summary**: acredita ter abatido os rivais no campeonato regional"
    issues = deterministic_issues(text, product_type="DIGEST")
    assert any(
        i.kind == "fragment" and i.quote.startswith("acredita")
        for i in issues
    )


def test_dangling_tail_positive_and_negative() -> None:
    truncated = (
        "**Risk / Opportunity:** Trial is pending — likelihood medium / impact high; "
        "mitigation: launch a pilot with a target validation window of."
    )
    issues = deterministic_issues(truncated, product_type="PREMIUM-BRIEFING")
    assert any(i.kind == "dangling_tail" for i in issues)
    assert any("window of." in i.quote for i in issues)

    clean = "The trial launched with a target validation window of two weeks."
    assert not any(
        i.kind == "dangling_tail"
        for i in deterministic_issues(clean, product_type="PREMIUM-BRIEFING")
    )


def test_exec_summary_url_must_appear_in_takeaways() -> None:
    mismatch = (
        "## Executive Summary\n"
        "Progress on Biop-C (Source: https://example.com/biopc), holotomography "
        "(Source: https://example.com/holo) and deep learning (Source: https://example.com/dl).\n\n"
        "## Key Takeaways\n"
        "- **Biop-C** — result https://example.com/biopc.\n"
        "- **Holotomography** — result https://example.com/holo.\n"
    )
    mismatch_issues = [
        i
        for i in deterministic_issues(mismatch, product_type="PREMIUM-BRIEFING")
        if i.kind == "exec_url_mismatch"
    ]
    assert [i.quote for i in mismatch_issues] == ["https://example.com/dl"]

    aligned = mismatch.replace(
        "- **Holotomography** — result https://example.com/holo.\n",
        "- **Holotomography** — result https://example.com/holo.\n"
        "- **Deep learning** — result https://example.com/dl.\n",
    )
    assert not any(
        i.kind == "exec_url_mismatch"
        for i in deterministic_issues(aligned, product_type="PREMIUM-BRIEFING")
    )


def test_reference_missing_positive_and_negative() -> None:
    missing = (
        "## Summary\n"
        "Trecho com fonte (Source: https://example.com/missing).\n\n"
        "## References\n"
        "- https://example.com/present\n"
    )
    issues = [
        i
        for i in deterministic_issues(missing, product_type="PREMIUM-BRIEFING")
        if i.kind == "reference_missing"
    ]
    assert [i.quote for i in issues] == ["https://example.com/missing"]

    present = missing.replace(
        "- https://example.com/present\n",
        "- https://example.com/present\n- https://example.com/missing\n",
    )
    assert not any(
        i.kind == "reference_missing"
        for i in deterministic_issues(present, product_type="PREMIUM-BRIEFING")
    )

    zh = (
        "## 摘要\n"
        "正文引用 (Source: https://example.com/zh).\n\n"
        "## 参考资料\n"
        "- https://example.com/zh\n"
    )
    assert not any(
        i.kind == "reference_missing"
        for i in deterministic_issues(zh, product_type="PREMIUM-BRIEFING")
    )


def test_duplicate_question_positive_and_negative() -> None:
    text = "### O que é X?\nConteúdo.\n\n### O que é X ?\nOutro conteúdo.\n"
    assert "duplicate_question" in _kinds(text, product_type="TUTORIAL")
    assert "duplicate_question" not in _kinds(text, product_type="DIGEST")

    distinct = "### O que é X?\nConteúdo.\n\n### Para que serve Y?\nOutro.\n"
    assert "duplicate_question" not in _kinds(distinct, product_type="TUTORIAL")


def test_cross_item_url_positive_and_negative() -> None:
    text = (
        "## Item A\n"
        "- **Alpha**\n"
        "Texto https://example.com/shared.\n\n"
        "## Item B\n"
        "- **Beta**\n"
        "Texto https://example.com/shared.\n"
    )
    issues = deterministic_issues(text, product_type="REPORT")
    assert [i.kind for i in issues] == ["cross_item_url"]
    assert issues[0].quote == "https://example.com/shared"

    same_item = (
        "## Item A\n"
        "- **Alpha**\n"
        "Texto https://example.com/one.\n"
        "De novo https://example.com/one.\n"
    )
    assert deterministic_issues(same_item, product_type="REPORT") == []


def test_empty_markup_positive_and_negative() -> None:
    assert "empty_markup" in _kinds("- ****: Título sem conteúdo")
    assert "empty_markup" in _kinds("****")
    assert "empty_markup" in _kinds("Texto com ** ** vazio no meio.")
    # Adjacent bold spans share a `** **` seam but are not an empty bold.
    assert "empty_markup" not in _kinds("**Risk:** **Next** e **Summary**: resumo.")
    assert "empty_markup" not in _kinds("A empresa anunciou um novo produto hoje.")


def test_unbalanced_quote_positive_and_negative() -> None:
    assert "unbalanced_quote" in _kinds('### 32. "Com a preventiva, o Presidente')
    assert "unbalanced_quote" in _kinds("Faz “brinde” e “outro sem fechar.")
    assert "unbalanced_quote" in _kinds("Cita «algo sem fechar.")
    assert "unbalanced_quote" not in _kinds('### 3. OE. "Promulgar sem fiscalização"')
    assert "unbalanced_quote" not in _kinds("A empresa anunciou um novo produto hoje.")


def test_dangling_preposition_positive_and_negative() -> None:
    assert "dangling_preposition" in _kinds(
        "Trump justificou os ataques contra, descrevendo a ação como um sucesso."
    )
    assert "dangling_preposition" in _kinds(
        "He acted against, describing the decision as wrong."
    )
    assert "dangling_preposition" not in _kinds(
        "The report dealt with the question, among others."
    )
    assert "dangling_preposition" not in _kinds("It came in, on, and by the book.")
    assert "dangling_preposition" not in _kinds(
        "A empresa anunciou um novo produto para o mercado europeu."
    )


def test_entry_missing_field_positive_and_negative() -> None:
    missing_source = (
        "### 1. Primeira notícia\n"
        "**Source**: observador\n"
        "**Summary**: Um resumo substantivo sobre a primeira notícia.\n"
        "[Ver Fonte](https://example.com/a)\n\n"
        "### 2. Segunda notícia\n"
        "**Summary**: Um resumo substantivo sobre a segunda notícia.\n"
        "[Ver Fonte](https://example.com/b)\n"
    )
    issues = [
        i
        for i in deterministic_issues(missing_source, product_type="DIGEST")
        if i.kind == "entry_missing_field"
    ]
    assert [i.quote for i in issues] == ["### 2. Segunda notícia"]

    missing_url = (
        "### 1. Primeira notícia\n"
        "**Summary**: Um resumo substantivo sobre a primeira notícia.\n"
        "[Ver Fonte](https://example.com/a)\n\n"
        "### 2. Segunda notícia\n"
        "**Summary**: Um resumo substantivo sobre a segunda notícia.\n"
    )
    issues = [
        i
        for i in deterministic_issues(missing_url, product_type="DIGEST")
        if i.kind == "entry_missing_field"
    ]
    assert [i.quote for i in issues] == ["### 2. Segunda notícia"]

    complete = missing_source.replace(
        "**Summary**: Um resumo substantivo sobre a segunda notícia.\n",
        "**Source**: observador\n"
        "**Summary**: Um resumo substantivo sobre a segunda notícia.\n",
    )
    assert "entry_missing_field" not in _kinds(complete, product_type="DIGEST")
    assert "entry_missing_field" not in _kinds(
        missing_source, product_type="PREMIUM-BRIEFING"
    )


def test_label_mixing_positive_and_negative() -> None:
    text = (
        "### 1. A\n**Summary**: resumo um.\n"
        "### 2. B\n**Summary**: resumo dois.\n"
        "### 3. C\n**Resumo**: resumo três.\n"
    )
    issues = [
        i
        for i in deterministic_issues(text, product_type="DIGEST")
        if i.kind == "label_mixing"
    ]
    assert [i.quote for i in issues] == ["**Resumo**: resumo três."]

    link = (
        "[View Source](https://example.com/a)\n"
        "[View Source](https://example.com/b)\n"
        "[Ver Fonte](https://example.com/c)\n"
    )
    issues = [
        i
        for i in deterministic_issues(link, product_type="DIGEST")
        if i.kind == "label_mixing"
    ]
    assert [i.quote for i in issues] == ["[Ver Fonte](https://example.com/c)"]

    clean = (
        "**Summary**: resumo um.\n"
        "**Summary**: resumo dois.\n"
        "[View Source](https://example.com/a)\n"
    )
    assert "label_mixing" not in _kinds(clean, product_type="DIGEST")


def test_reference_mismatch_positive_and_negative() -> None:
    title_mismatch = (
        "### 1. Alpha study\n"
        "Corpo.\n\n"
        "### 2. Gamma report\n"
        "Corpo.\n\n"
        "## References\n"
        "1. **Alpha study** — https://example.com/a\n"
        "2. **Delta report** — https://example.com/b\n"
    )
    issues = [
        i
        for i in deterministic_issues(title_mismatch, product_type="DIGEST")
        if i.kind == "reference_mismatch"
    ]
    assert [i.quote for i in issues] == ["Delta report"]

    url_mismatch = (
        "### 1. Alpha study\n"
        "[View Source](https://example.com/missing)\n\n"
        "## References\n"
        "1. **Alpha study** — https://example.com/present\n"
    )
    issues = [
        i
        for i in deterministic_issues(url_mismatch, product_type="DIGEST")
        if i.kind == "reference_mismatch"
    ]
    assert [i.quote for i in issues] == ["https://example.com/missing"]

    aligned = title_mismatch.replace("**Delta report**", "**Gamma report**")
    assert "reference_mismatch" not in _kinds(aligned, product_type="DIGEST")


def test_name_variant_positive_and_negative() -> None:
    text = (
        "O documentário *Disneyland Handcrafted* é citado.\n"
        "Ver *Disneyland's Handcrafted* na lista.\n"
    )
    issues = [
        i
        for i in deterministic_issues(text, product_type="REPORT")
        if i.kind == "name_variant"
    ]
    assert sorted(i.quote for i in issues) == [
        "Disneyland Handcrafted",
        "Disneyland's Handcrafted",
    ]

    repeated = (
        "O documentário *Disneyland Handcrafted* é citado.\n"
        "De novo *Disneyland Handcrafted* no fim.\n"
    )
    assert "name_variant" not in _kinds(repeated, product_type="REPORT")


def test_repeated_sentence_positive_and_negative() -> None:
    sentence = "A empresa anunciou um novo produto para o mercado europeu nesta semana."
    issues = [
        i
        for i in deterministic_issues(f"{sentence} {sentence}", product_type="DIGEST")
        if i.kind == "repeated_sentence"
    ]
    assert [i.quote for i in issues] == [sentence]

    other = "O mercado reagiu ao anúncio com otimismo nos primeiros dias úteis."
    assert "repeated_sentence" not in _kinds(
        f"{sentence} {other}", product_type="DIGEST"
    )


def test_invented_word_positive_and_negative() -> None:
    issues = [
        i
        for i in deterministic_issues(
            "O tuíte saiu incendiarizando a relação com o país.", product_type="DIGEST"
        )
        if i.kind == "invented_word"
    ]
    assert [i.quote for i in issues] == ["incendiarizando"]
    assert "invented_word" not in _kinds(
        "A empresa anunciou um novo produto hoje.", product_type="DIGEST"
    )


def test_fragment_ignores_emphasis_wrapped_meta_line() -> None:
    assert _kinds("*Digest · Portuguese Learning · 2026-12-29*") == []
    assert (
        _kinds("*Premium Briefing · Medical Research · 2026-12-29 11:33 UTC*") == []
    )
    assert "fragment" in _kinds("acredita ter abatido os rivais no campeonato regional")


def test_pt_misspelling_positive_and_negative() -> None:
    assert "pt_misspelling" in _kinds("O probição geral de voos.", language="pt")
    assert "pt_misspelling" in _kinds("O ex-diretorda comunicação.", language="pt")
    assert "pt_misspelling" not in _kinds("O probição geral de voos.", language="en")
    assert "pt_misspelling" not in _kinds("A proibição geral de voos.", language="pt")


def test_title_inconsistency_positive_and_negative() -> None:
    conflicting = (
        "O Ministro da Saúde apresentou o plano.\n"
        "A Ministra da Saúde aprovou o texto.\n"
    )
    assert "title_inconsistency" in _kinds(conflicting)
    # Two genuinely different roles are not an inconsistency.
    distinct = (
        "O Ministro cubano dos Negócios Estrangeiros falou.\n"
        "A Ministra da Saúde aprovou o texto.\n"
    )
    assert "title_inconsistency" not in _kinds(distinct)


def test_further_reading_source_name_positive_and_negative() -> None:
    def _tutorial(name: str) -> str:
        return (
            "# Lesson\n\n## Sources\n\n"
            "1. **The 2027 In-and-Out List** — https://example.com/list\n\n"
            "## Further Reading\n\n"
            f"- {name} — ongoing coverage (Source: https://example.com/list)\n"
        )

    assert "further_reading_source_name" in _kinds(
        _tutorial("Inside Higher Education"), product_type="TUTORIAL"
    )
    assert "further_reading_source_name" not in _kinds(
        _tutorial("The 2027 In-and-Out List"), product_type="TUTORIAL"
    )


def test_cross_item_url_ignored_for_tutorial() -> None:
    text = (
        "## Item A\n"
        "- **Alpha**\n"
        "Texto https://example.com/shared.\n\n"
        "## Item B\n"
        "- **Beta**\n"
        "Texto https://example.com/shared.\n"
    )
    assert "cross_item_url" not in _kinds(text, product_type="TUTORIAL")
    assert "cross_item_url" in _kinds(text, product_type="REPORT")


def test_clean_digest_has_zero_issues() -> None:
    clean = (
        "# Weekly Digest\n\n"
        "## Sumário Executivo\n\n"
        "O período foi marcado por avanços económicos e sociais.\n\n"
        "## Entries\n\n"
        "### 1. Primeira notícia\n\n"
        "**Source**: observador\n\n"
        "**Summary**: Um resumo substantivo sobre a notícia do dia.\n\n"
        "[View Source](https://example.com/a)\n"
    )
    assert deterministic_issues(clean, product_type="DIGEST", language="pt") == []


def _reply(issues: list[dict[str, str]]) -> str:
    return json.dumps({"issues": issues})


class _FakeMessage:
    def __init__(self, content: str) -> None:
        self.content = content


class _FakeChoice:
    def __init__(self, content: str) -> None:
        self.message = _FakeMessage(content)


class _FakeModelResponse:
    def __init__(self, content: str) -> None:
        self.choices = [_FakeChoice(content)]


def test_response_text_handles_litellm_model_response() -> None:
    raw = '{"issues": []}'
    assert _response_text(_FakeModelResponse(raw)) == raw
    dict_form = {"choices": [{"message": {"content": raw}}]}
    assert _response_text(dict_form) == raw


def test_review_rewrites_with_model_response_shape(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    calls: list[Any] = []

    def fake_call(messages: Any, **kwargs: Any) -> Any:
        calls.append(messages)
        if len(calls) == 1:
            payload = _reply(
                [{"quote": "TODO", "problem": "placeholder", "replacement": "feito"}]
            )
            return _FakeModelResponse(payload)
        return _FakeModelResponse(_reply([]))

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fake_call)
    text = "Resumo com TODO no final."
    repaired, unresolved = review_and_repair(text, product_type="DIGEST", language="pt")
    assert "feito" in repaired
    assert "TODO" not in repaired
    assert unresolved == []
    assert len(calls) == 2


def test_review_repairs_issue_and_returns_clean(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    calls: list[Any] = []

    def fake_call(messages: Any, **kwargs: Any) -> str:
        calls.append(messages)
        if len(calls) == 1:
            return _reply([{"quote": "TODO", "problem": "placeholder", "replacement": "feito"}])
        return _reply([])

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fake_call)
    text = "Resumo com TODO no final."
    repaired, unresolved = review_and_repair(text, product_type="DIGEST", language="pt")
    assert "feito" in repaired
    assert "TODO" not in repaired
    assert unresolved == []
    assert len(calls) == 2


def test_review_is_bounded_to_two_rounds(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    calls = 0

    def fake_call(messages: Any, **kwargs: Any) -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            return _reply([{"quote": "TODO", "problem": "p", "replacement": "TBD"}])
        return _reply([{"quote": "TBD", "problem": "p", "replacement": "TODO"}])

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fake_call)
    repaired, unresolved = review_and_repair("TODO", product_type="DIGEST", language="")
    assert calls == 2
    assert unresolved
    assert "TODO" in repaired or "TBD" in repaired


def test_review_guard_rejects_numeric_and_url_edits(monkeypatch: Any) -> None:
    from autoinfo.output.review_pass import _replacement_block_reason

    assert _replacement_block_reason("desde 2016", "desde 2015") == "numeric set changed"
    assert _replacement_block_reason(
        "veja https://example.com/2026/12/a", "veja https://example.com/2026/12/b"
    ) == "URL set changed"
    assert _replacement_block_reason("sem link", "veja https://example.com/x") == (
        "URL set changed"
    )
    assert _replacement_block_reason(
        "O preço subiu 10%.", "O preço subiu 10% em Portugal."
    ) is None


def test_review_guard_rejects_markdown_structure_edits(monkeypatch: Any) -> None:
    from autoinfo.output.review_pass import _replacement_block_reason

    assert _replacement_block_reason("**Summary**: foo", "foo") == (
        "markdown bold label set changed"
    )
    assert _replacement_block_reason(
        "**Summary**: English text", "**Summary**: texto"
    ) is None
    assert _replacement_block_reason(
        "- **US military strikes on Cuba**: The US attacked",
        "- **Ataques militares dos EUA a Cuba**: Os EUA atacaram",
    ) is None
    assert _replacement_block_reason(
        "[View Source](https://example.com/x)", "[Ver Fonte](https://example.com/x)"
    ) == "markdown link set changed"
    assert _replacement_block_reason("texto simples", "texto simples revisado") is None


def test_review_guard_rejects_placeholder_instructions(monkeypatch: Any) -> None:
    from autoinfo.output.review_pass import _replacement_block_reason

    for phrase in (
        "Remove this placeholder entirely.",
        "replace with actual summary",
        "TODO: rewrite",
        "a placeholder was here",
    ):
        reason = _replacement_block_reason("texto curto", phrase)
        assert reason is not None and "placeholder/instruction" in reason


def test_review_skips_guarded_replacement_and_keeps_text(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback",
        lambda messages, **kw: _reply(
            [{"quote": "desde 2016", "problem": "date", "replacement": "desde 2015"}]
        ),
    )
    text = "**Summary**: Relações rompidas desde 2016."
    repaired, unresolved = review_and_repair(
        text, product_type="DIGEST", language="pt", max_rounds=1
    )
    assert repaired == text
    assert any("numeric set changed" in item for item in unresolved)


def test_review_skips_placeholder_leak_replacement(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback",
        lambda messages, **kw: _reply(
            [
                {
                    "quote": "Resumo antigo.",
                    "problem": "summary",
                    "replacement": "Remove this placeholder entirely before publishing.",
                }
            ]
        ),
    )
    text = "**Summary**: Resumo antigo."
    repaired, unresolved = review_and_repair(
        text, product_type="DIGEST", language="pt", max_rounds=1
    )
    assert repaired == text
    assert any("placeholder/instruction" in item for item in unresolved)


def test_review_fails_open_on_error_and_bad_json(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    text = "Resumo com TODO."

    def raising_call(messages: Any, **kwargs: Any) -> str:
        raise RuntimeError("down")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", raising_call)
    repaired, _ = review_and_repair(text, product_type="DIGEST", language="pt")
    assert repaired == text

    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback", lambda messages, **kw: "not json at all"
    )
    repaired, _ = review_and_repair(text, product_type="DIGEST", language="pt")
    assert repaired == text


def test_gate_runs_content_review_without_delivery_gate_config(monkeypatch: Any) -> None:
    from autoinfo.output.gates import _apply_delivery_gates

    monkeypatch.delenv("AUTOINFO_CONTENT_GATE", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    responses = iter(
        [
            _reply([{"quote": "TODO", "problem": "p", "replacement": "feito"}]),
            _reply([]),
        ]
    )
    monkeypatch.setattr("autoinfo.output.call_with_fallback", lambda messages, **kw: next(responses))
    out = _apply_delivery_gates(
        "## Resumo\n\nTexto com TODO.",
        "markdown",
        [],
        {},
        "DIGEST",
        delivery_gate_configs=None,
    )
    assert "TODO" not in out.output
    assert "feito" in out.output
    assert not out.delivery_blocked


def test_gate_content_gate_env_off_disables_review(monkeypatch: Any) -> None:
    from autoinfo.output.gates import _apply_delivery_gates

    monkeypatch.setenv("AUTOINFO_CONTENT_GATE", "off")

    def fail_if_called(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("content gate must be disabled")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fail_if_called)
    text = "## Resumo\n\nTexto com TODO."
    out = _apply_delivery_gates(
        text, "markdown", [], {}, "DIGEST", delivery_gate_configs=None
    )
    assert out.output == text


def test_review_chunks_entries(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    prompts: list[str] = []

    def fake_call(messages: Any, **kwargs: Any) -> str:
        prompts.append(messages[0]["content"])
        return _reply([])

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fake_call)
    text = (
        "### Entrada A\nA empresa anunciou um novo produto.\n\n"
        "### Entrada B\nO mercado reagiu ao lançamento.\n\n"
        "### Entrada C\nOs clientes pediram mais detalhes.\n"
    )
    review_and_repair(text, product_type="DIGEST", language="pt", max_rounds=1)
    assert len(prompts) >= 2
    assert all(len(p) < 12000 for p in prompts)


def test_infer_language_pt_and_en() -> None:
    pt = (
        "A empresa anunciou um novo produto para o mercado.\n\n"
        "Os clientes ficaram satisfeitos com a novidade.\n\n"
        "O lançamento será feito na próxima semana."
    )
    en = (
        "The company announced a new product for the market.\n\n"
        "The customers were happy with that news.\n\n"
        "The launch will happen and it is ready for them."
    )
    assert infer_language(pt) == "pt"
    assert infer_language(en) == "en"


def test_review_without_key_returns_original(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    def fail_if_called(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("LLM must not be called without a key")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fail_if_called)
    text = "Resumo com TODO."
    assert review_and_repair(text, product_type="DIGEST", language="pt") == (text, [])


def test_split_long_block_returns_short_block_unchanged() -> None:
    assert _split_long_block("short", 10) == ["short"]


def test_split_long_block_splits_paragraphs_at_boundary() -> None:
    block = "abcdefghij\n\nklmnopqrst"
    chunks = _split_long_block(block, 10)
    assert chunks == ["abcdefghij", "\n\n", "klmnopqrst"]
    assert "".join(chunks) == block


def test_split_long_block_hard_cuts_single_long_paragraph() -> None:
    block = "x" * 25
    chunks = _split_long_block(block, 10)
    assert chunks == ["xxxxxxxxxx", "xxxxxxxxxx", "xxxxx"]
    assert "".join(chunks) == block


def test_split_chunks_empty_and_text_without_headings() -> None:
    assert _split_chunks("") == []
    plain = "Texto sem titulo.\n\nOutro paragrafo."
    assert _split_chunks(plain) == [plain]


def test_split_chunks_keeps_preamble_before_first_heading() -> None:
    text = "Preamble line\n\n### Entrada A\nConteudo.\n\n### Entrada B\nMais."
    chunks = _split_chunks(text)
    assert chunks[0] == "Preamble line\n\n"
    assert chunks[1].startswith("### Entrada A")
    assert chunks[2].startswith("### Entrada B")
    assert "".join(chunks) == text


def test_infer_language_chinese_and_no_letters() -> None:
    assert infer_language("这是一个中文测试内容") == "zh"
    assert infer_language("12345 !!!") == ""


def test_review_max_rounds_zero_returns_original(monkeypatch: Any) -> None:
    def fail_if_called(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("LLM must not be called when max_rounds <= 0")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fail_if_called)
    text = "Resumo com TODO."
    assert review_and_repair(
        text, product_type="DIGEST", language="pt", max_rounds=0
    ) == (text, [])


def test_review_skips_issue_without_quote(monkeypatch: Any) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    monkeypatch.setattr("autoinfo.output.call_with_fallback", lambda messages, **kw: _reply([]))
    monkeypatch.setattr(
        "autoinfo.output.review_pass.deterministic_issues",
        lambda text, **kw: [ContentIssue(kind="placeholder", detail="d", quote="")],
    )
    text = "Resumo sem marcador."
    repaired, unresolved = review_and_repair(
        text, product_type="DIGEST", language="pt", max_rounds=1
    )
    assert repaired == text
    assert unresolved


def test_generate_digest_runs_content_gate_when_config_none(monkeypatch: Any) -> None:
    monkeypatch.delenv("AUTOINFO_CONTENT_GATE", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    monkeypatch.setattr(
        "autoinfo.output._resolve_delivery_gate_configs", lambda domain, configs: None
    )
    monkeypatch.setattr(
        "autoinfo.output._call_llm_for_digest",
        lambda prompt, **kwargs: {
            "executive_summary": "Resumo substantivo do período para o teste.",
            "key_findings": [
                {"topic": "Destaque", "detail": "Resumo com TODO no final."}
            ],
            "trends": ["Tendência do período."],
            "recommendations": ["Revisar os destaques do período."],
        },
    )
    mock_store = MagicMock()
    mock_store.list_entries.return_value = [
        {
            "entry_id": "e-1",
            "title": "Sample entry",
            "language": "pt",
            "domain": "test-domain",
            "tier": "01-Raw",
            "source_url": "https://example.com/a",
            "source_type": "rss",
            "source_platform": "rss",
            "collected_at": (date.today() - timedelta(days=1)).isoformat(),
            "summary": "Resumo substantivo da entrada para o teste.",
            "tags": "[]",
            "quality_tier": 1,
            "relevance_score": 90.0,
            "dedup_status": "unique",
            "file_path": "",
        }
    ]
    monkeypatch.setattr("autoinfo.output.KBStore", lambda: mock_store)

    def fake_call(messages: Any, **kwargs: Any) -> Any:
        prompt = messages[0]["content"]
        if "TODO" in prompt:
            return _FakeModelResponse(
                _reply([{"quote": "TODO", "problem": "placeholder", "replacement": "feito"}])
            )
        return _FakeModelResponse(_reply([]))

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fake_call)

    result = generate_digest(domain="test-domain", period="weekly", format="markdown")

    assert isinstance(result, str)
    assert "feito" in result
    assert "TODO" not in result


# --- Issue #1307: ingest/render text hygiene for digest entries --------------


def test_balance_quotes_removes_unmatched_marks() -> None:
    # an opening quote with no matching close is dropped
    assert balance_quotes("\u201cCom a preventiva, o Presidente perderia") == (
        "Com a preventiva, o Presidente perderia"
    )
    # a balanced title is returned verbatim
    balanced = "\u201cRisco de escalada\u201d. Finl\u00e2ndia ter\u00e1 abatido m\u00edssil"
    assert balance_quotes(balanced) == balanced
    # a stray closing mark is dropped
    assert balance_quotes("um t\u00edtulo\u201d") == "um t\u00edtulo"
    # straight quotes pair in order; the odd (unmatched) one is dropped
    assert balance_quotes('"Risco de escalada". Finl\u00e2ndia') == (
        '"Risco de escalada". Finl\u00e2ndia'
    )
    assert balance_quotes('"Com a preventiva, o Presidente') == (
        "Com a preventiva, o Presidente"
    )
    # guillemets
    assert balance_quotes("\u00abola") == "ola"


def test_fragment_reason_is_the_check_predicate() -> None:
    fragment = "acredita ter abatido um m\u00edssil de cruzeiro Kh-101"
    assert is_fragment_text(fragment)
    assert any(
        i.kind == "fragment"
        for i in deterministic_issues(fragment, product_type="DIGEST")
    )
    truncated = "Este resumo foi cortado no meio da frase sem pontua"
    assert fragment_reason(truncated) is not None
    complete = "A empresa anunciou um novo produto para o mercado europeu."
    assert fragment_reason(complete) is None
    assert not is_fragment_text(complete)


def test_ground_digest_entry_balances_title_quotes() -> None:
    title = "\u201cCom a preventiva, o Presidente perderia o controlo do tempo"
    entries = [
        {
            "title": title,
            "summary": "O jornalista analisou a op\u00e7\u00e3o pol\u00edtica em detalhe.",
            "language": "pt",
            "content": "O jornalista analisou a op\u00e7\u00e3o pol\u00edtica em detalhe.",
        }
    ]
    _ground_digest_entry_summaries(entries, "pt")
    assert entries[0]["title"] == (
        "Com a preventiva, o Presidente perderia o controlo do tempo"
    )


def test_ground_digest_entry_regenerates_fragment_summary() -> None:
    source = (
        "Alexander Stubb afirmou que o pa\u00eds acredita ter abatido um m\u00edssil "
        "de cruzeiro Kh-101 na quarta-feira, num dos incidentes mais graves "
        "contra pa\u00edses da NATO."
    )
    entries = [
        {
            "title": "Risco de escalada",
            "summary": "acredita ter abatido um m\u00edssil de cruzeiro Kh-101, "
            "segundo o presidente",
            "language": "pt",
            "content": source,
        }
    ]
    _ground_digest_entry_summaries(entries, "pt")
    summary = entries[0]["summary"]
    assert summary.startswith("Alexander Stubb afirmou")
    assert not is_fragment_text(summary)


def test_ground_digest_entry_uses_product_language_when_entry_has_none() -> None:
    source = (
        "A Pol\u00edcia Judici\u00e1ria deteve dois cidad\u00e3os estrangeiros no "
        "Algarve, membros de uma organiza\u00e7\u00e3o criminosa."
    )
    english = "The police arrested two foreign citizens in the Algarve this week."
    entries = [
        {"title": "Detidos no Algarve", "summary": english, "language": "", "content": source}
    ]
    _ground_digest_entry_summaries(entries, "pt")
    assert entries[0]["summary"].startswith("A Pol\u00edcia Judici\u00e1ria deteve")


def test_ground_digest_entry_replaces_english_summary_when_source_unpunctuated() -> None:
    # the source clause lost its final period at extraction, so the complete-
    # sentence fallback yields nothing; the terminated clause must be used
    source = (
        "Alberto Gon\u00e7alves recorda alguns pormenores da carreira de Clint "
        "Eastwood no dia da morte da estrela do cinema"
    )
    english = (
        "The article is a brief note by Alberto Gon\u00e7alves recalling details of "
        "Clint Eastwood's career on the day of the film star's death."
    )
    entries = [
        {
            "title": "O mundo perfeito de Clint Eastwood",
            "summary": english,
            "language": "pt",
            "content": source,
        }
    ]
    _ground_digest_entry_summaries(entries, "pt")
    summary = entries[0]["summary"]
    assert summary.startswith("Alberto Gon\u00e7alves recorda")
    assert summary.endswith(".")
    assert not any(
        i.kind == "untranslated"
        for i in deterministic_issues(summary, product_type="DIGEST", language="pt")
    )


def test_digest_entry_hygiene_leaves_no_fragment_or_unbalanced_quote() -> None:
    entries = [
        {
            "title": "\u201cCom a preventiva, o Presidente perderia o controlo do tempo",
            "summary": "acredita ter abatido um m\u00edssil de cruzeiro, segundo o presidente",
            "language": "pt",
            "content": "O presidente afirmou que o pa\u00eds acredita ter abatido um "
            "m\u00edssil de cruzeiro russo na quarta-feira, num incidente grave.",
        },
        {
            "title": "Excedente de oferta faz cair Brent para 89 d\u00f3lares",
            "summary": "O excedente fez cair o Brent para 89 d\u00f3lares, apesar do "
            "impasse nas negocia\u00e7\u00f5es entre os EUA e o Especialistas avisam "
            "que os pre\u00e7os podem continuar a des",
            "language": "pt",
            "content": "Tens\u00f5es no estreito de Ormuz e impasse nas negocia\u00e7\u00f5es "
            "n\u00e3o travam a queda do crude. Especialistas avisam que os pre\u00e7os "
            "podem continuar a descer em janeiro.",
        },
    ]
    _ground_digest_entry_summaries(entries, "pt")
    body = "\n".join(
        f"### {i}. {e['title']}\n\n**Summary**: {e['summary']}\n"
        for i, e in enumerate(entries, 1)
    )
    kinds = [
        i.kind
        for i in deterministic_issues(body, product_type="DIGEST", language="pt")
    ]
    assert "fragment" not in kinds
    assert "unbalanced_quote" not in kinds

