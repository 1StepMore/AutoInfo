"""Issue #1098: tutorial synthesis tolerates natural key names and headings.

Covers the two acceptance paths that used to fall back to KB-derived content
unconditionally: JSON answers using ``learning_objectives`` / ``sections`` and
markdown answers using h3, trailing colons or full-line bold headings.
"""

from __future__ import annotations

import pytest

from autoinfo.output import _parse_tutorial_markdown, _tutorial_has_content
from autoinfo.output.tutorial import (
    _normalize_tutorial_keys,
    _tutorial_section_family,
)

_BODY = [{"heading": "H", "body": "T."}]


class TestJsonKeyAliases:
    def test_learning_objectives_alias(self) -> None:
        assert _tutorial_has_content(
            {"learning_objectives": ["a"], "content": _BODY, "summary": "s"}
        )

    def test_learning_goals_alias(self) -> None:
        assert _tutorial_has_content(
            {"learning_goals": ["a"], "content": _BODY, "summary": "s"}
        )

    def test_sections_alias(self) -> None:
        assert _tutorial_has_content(
            {"objectives": ["a"], "sections": _BODY, "summary": "s"}
        )

    def test_remaining_aliases(self) -> None:
        assert _tutorial_has_content(
            {
                "objectives_list": ["a"],
                "content_sections": _BODY,
                "learning_summary": "s",
            }
        )

    def test_canonical_key_wins_over_alias(self) -> None:
        normalized = _normalize_tutorial_keys(
            {"objectives": ["canonical"], "learning_objectives": ["alias"]}
        )
        assert normalized["objectives"] == ["canonical"]


_MARKDOWN_FORMS = {
    "trailing_colon": "## Learning Objectives:\n\n- a\n\n## Content:\n\n### X\n\nT.\n",
    "h3": "### Learning Objectives\n\n- a\n\n### Content\n\nT.\n",
    "full_line_bold": "**Learning Objectives**\n\n- a\n\n**Content**\n\nT.\n",
}


@pytest.mark.parametrize(
    "markdown", _MARKDOWN_FORMS.values(), ids=list(_MARKDOWN_FORMS)
)
def test_markdown_heading_variants_parse_objectives_and_content(
    markdown: str,
) -> None:
    result = _parse_tutorial_markdown(markdown)
    assert result["objectives"]
    assert result["content"]


def test_section_names_are_case_insensitive() -> None:
    result = _parse_tutorial_markdown(
        "## LEARNING OBJECTIVES\n- a\n## CONTENT\n### X\nT.\n## SUMMARY\ns\n"
    )
    assert result["objectives"] == ["a"]
    assert result["content"] == [{"heading": "X", "body": "T."}]
    assert result["summary"] == "s"


def test_canonical_heading_shape_is_unchanged() -> None:
    result = _parse_tutorial_markdown(
        "# Tutorial\nDuration: 5 minutes\n## Learning Objectives\n- A\n"
        "## Content\n### C\nBody.\n## Summary\nWrap.\n"
    )
    assert result["title"] == "Tutorial"
    assert result["duration"] == "5 minutes"
    assert result["objectives"] == ["A"]
    assert result["content"] == [{"heading": "C", "body": "Body."}]
    assert result["summary"] == "Wrap."


class TestNegativeControls:
    def test_prose_without_headings_is_not_usable(self) -> None:
        assert not _tutorial_has_content(
            _parse_tutorial_markdown("Just a paragraph, no headings.")
        )

    def test_empty_dict_is_not_usable(self) -> None:
        assert not _tutorial_has_content({})

    def test_alias_without_summary_is_not_usable(self) -> None:
        assert not _tutorial_has_content(
            {"learning_objectives": ["a"], "sections": _BODY}
        )


class TestNormalizedKeyNames:
    """Issue #1098 round 2: key matching ignores case and separators."""

    @pytest.mark.parametrize(
        "key",
        [
            "learning_objectives",
            "learningObjectives",
            "Learning-Objectives",
            "learning objectives",
            "learning_goals",
        ],
    )
    def test_objective_key_forms(self, key: str) -> None:
        assert _tutorial_has_content(
            {key: ["a"], "content": _BODY, "summary": "s"}
        )

    @pytest.mark.parametrize("key", ["sections", "contentSections", "body"])
    def test_content_key_forms(self, key: str) -> None:
        assert _tutorial_has_content(
            {"objectives": ["a"], key: _BODY, "summary": "s"}
        )

    def test_canonical_value_is_not_overwritten_by_camel_case_alias(self) -> None:
        normalized = _normalize_tutorial_keys(
            {"objectives": ["keep"], "learningObjectives": ["drop"]}
        )
        assert normalized["objectives"] == ["keep"]

    def test_alias_priority_follows_declared_order(self) -> None:
        normalized = _normalize_tutorial_keys(
            {"learningGoals": ["second"], "learning_objectives": ["first"]}
        )
        assert normalized["objectives"] == ["first"]

    def test_unknown_keys_are_preserved(self) -> None:
        normalized = _normalize_tutorial_keys(
            {"learningObjectives": ["a"], "customField": "kept"}
        )
        assert normalized["customField"] == "kept"
        assert normalized["learningObjectives"] == ["a"]


# ---------------------------------------------------------------------------
# Issue #1104: semantic section families
# ---------------------------------------------------------------------------

_FAMILY_ROUTING = {
    # objectives
    "goal": ("## Goal\n\n- a\n", "objectives", ["a"]),
    "learning_outcomes": ("## Learning Outcomes\n\n- b\n", "objectives", ["b"]),
    # content
    "lesson": (
        "## Lesson\n\n### S\n\nBody.\n",
        "content",
        [{"heading": "S", "body": "Body."}],
    ),
    "material": (
        "## Material\n\n### S\n\nBody.\n",
        "content",
        [{"heading": "S", "body": "Body."}],
    ),
    "body": (
        "## Body\n\n### S\n\nBody.\n",
        "content",
        [{"heading": "S", "body": "Body."}],
    ),
    # summary
    "wrap_up": ("## Wrap-up\n\nDone.\n", "summary", "Done."),
    "takeaways": ("## Takeaways\n\nKey.\n", "summary", "Key."),
    # exercises
    "practice": (
        "## Practice\n\n- do it\n",
        "exercises",
        [{"title": "do it", "description": ""}],
    ),
    "quiz": (
        "## Quiz\n\n- q1\n",
        "exercises",
        [{"title": "q1", "description": ""}],
    ),
    # further_reading
    "further_reading": ("## Further Reading\n\n- ref\n", "further_reading", ["ref"]),
    "resources": ("## Resources\n\n- res\n", "further_reading", ["res"]),
}


@pytest.mark.parametrize(
    ("markdown", "field", "expected"),
    _FAMILY_ROUTING.values(),
    ids=list(_FAMILY_ROUTING),
)
def test_semantic_family_routes_heading_to_its_field(
    markdown: str, field: str, expected: object
) -> None:
    result = _parse_tutorial_markdown(markdown)
    assert result[field] == expected


def test_further_reading_family_wins_over_content() -> None:
    """``reading``/``resource`` belong to further_reading, never content."""
    result = _parse_tutorial_markdown(
        "## Content\n\n### First\n\nAlpha.\n\n"
        "## Further Reading\n\n- ref one\n\n"
        "## Reading\n\n- ref two\n\n"
        "## Resources\n\n- ref three\n"
    )
    assert [section["heading"] for section in result["content"]] == ["First"]
    assert result["further_reading"] == ["ref one", "ref two", "ref three"]
    assert all("ref" not in section["body"] for section in result["content"])


def test_unrecognized_heading_keeps_writing_into_open_content() -> None:
    """An unknown heading must not swallow the prose that follows it."""
    result = _parse_tutorial_markdown(
        "## Content\n\n### First\n\nAlpha.\n\n## Case Notes\n\nBeta continues.\n"
    )
    assert [section["heading"] for section in result["content"]] == ["First"]
    body = result["content"][0]["body"]
    assert "Alpha." in body
    assert "Beta continues." in body


def test_unrecognized_heading_with_no_open_section_starts_overview() -> None:
    result = _parse_tutorial_markdown("## Case Notes\n\nSome prose.\n")
    assert [section["heading"] for section in result["content"]] == ["Overview"]
    assert "Some prose." in result["content"][0]["body"]


def test_unrecognized_heading_inside_open_content_without_subheading() -> None:
    result = _parse_tutorial_markdown("## Content\n\n## Case Notes\n\nSome prose.\n")
    assert [section["heading"] for section in result["content"]] == ["Overview"]
    assert "Some prose." in result["content"][0]["body"]


def test_empty_input_returns_empty_mapping() -> None:
    assert _parse_tutorial_markdown("") == {}


def test_unrecognized_heading_keeps_writing_into_open_exercise() -> None:
    result = _parse_tutorial_markdown(
        "## Exercises\n\n### Exercise 1: Practice\n\nDo the thing.\n\n"
        "## Notes\n\nMore detail.\n"
    )
    assert len(result["exercises"]) == 1
    exercise = result["exercises"][0]
    assert exercise["title"] == "Practice"
    assert "Do the thing." in exercise["description"]
    assert "More detail." in exercise["description"]


def test_unrecognized_headings_return_no_family() -> None:
    # No letters at all -> empty canonical form.
    assert _tutorial_section_family("123") is None
    # Letters, but no family alias.
    assert _tutorial_section_family("Case Notes") is None


# ---------------------------------------------------------------------------
# Issue #1104: title aliases and remaining parser branches
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("key", ["tutorial_title", "lesson_title"])
def test_title_key_aliases(key: str) -> None:
    normalized = _normalize_tutorial_keys({key: "My tutorial"})
    assert normalized["title"] == "My tutorial"


def test_learning_outcomes_key_alias() -> None:
    normalized = _normalize_tutorial_keys({"learning_outcomes": ["a"]})
    assert normalized["objectives"] == ["a"]


def test_vocabulary_and_grammar_sections_parse() -> None:
    result = _parse_tutorial_markdown(
        "## Vocabulary\n\n- hola — interjection\n\n## Grammar\n\n- ser vs estar\n"
    )
    assert result["vocabulary"] == ["hola — interjection"]
    assert result["grammar"] == ["ser vs estar"]


def test_deeper_heading_stays_inside_content_subsection() -> None:
    result = _parse_tutorial_markdown(
        "## Content\n\n### Topic\n\nAlpha.\n\n#### Detail\n\nBeta.\n"
    )
    assert result["content"] == [
        {"heading": "Topic", "body": "Alpha.\n\n#### Detail\n\nBeta."}
    ]


def test_deeper_heading_stays_inside_exercise() -> None:
    result = _parse_tutorial_markdown(
        "## Exercises\n\n### Exercise 1: Fill\n\nQuestion?\n\n"
        "#### Answer Key\n\nAnswer: x\n"
    )
    assert len(result["exercises"]) == 1
    description = result["exercises"][0]["description"]
    assert "Answer Key" in description
    assert "Answer: x" in description


def test_prerequisites_line_is_parsed() -> None:
    result = _parse_tutorial_markdown(
        "# T\nPrerequisites: none\n\n## Content\n\n### X\n\nY.\n"
    )
    assert result["prerequisites"] == "none"


def test_further_reading_accepts_plain_lines() -> None:
    result = _parse_tutorial_markdown("## Further Reading\n\nA plain reference line\n")
    assert result["further_reading"] == ["A plain reference line"]


@pytest.mark.parametrize("rule", ["---", "***"])
def test_further_reading_ignores_horizontal_rules(rule: str) -> None:
    result = _parse_tutorial_markdown(f"## Further Reading\n\n{rule}\n")
    assert result["further_reading"] == []


# ---------------------------------------------------------------------------
# Issue #1107: JSON envelopes, unusable-output persistence and EOF flushing
# ---------------------------------------------------------------------------

_ENVELOPE_MARKDOWN = (
    "## Learning Objectives\n- a\n- b\n\n"
    "## Content\n\n### X\n\nT.\n\n"
    "## Summary\n\nS.\n"
)


def test_json_envelope_is_unwrapped() -> None:
    import json

    envelope = json.dumps({"markdown": _ENVELOPE_MARKDOWN})
    result = _parse_tutorial_markdown(envelope)
    assert _tutorial_has_content(result)
    assert result["objectives"] == ["a", "b"]


def test_json_envelope_uses_longest_body_field() -> None:
    import json

    envelope = json.dumps(
        {
            "markdown": "## Learning Objectives\n- short\n",
            "response": _ENVELOPE_MARKDOWN,
        }
    )
    result = _parse_tutorial_markdown(envelope)
    assert result["objectives"] == ["a", "b"]


def test_json_envelope_accepts_a_decoded_mapping() -> None:
    from autoinfo.output.tutorial import _unwrap_tutorial_payload

    assert _unwrap_tutorial_payload({"tutorial_markdown": _ENVELOPE_MARKDOWN}) == (
        _ENVELOPE_MARKDOWN
    )


def test_non_body_json_is_not_unwrapped() -> None:
    from autoinfo.output.tutorial import _unwrap_tutorial_payload

    assert _unwrap_tutorial_payload('{"title": "A tutorial"}') == ""


def test_plain_markdown_is_not_an_envelope() -> None:
    from autoinfo.output.tutorial import _unwrap_tutorial_payload

    assert _unwrap_tutorial_payload(_ENVELOPE_MARKDOWN) == ""


def test_objectives_and_content_survive_document_end() -> None:
    """Issue #1107 probe: a document that ends right after content keeps it."""
    result = _parse_tutorial_markdown(
        "## Learning Objectives\n- a\n- b\n\n## Content\n\n### X\n\nT.\n"
    )
    assert result["objectives"] == ["a", "b"]
    assert result["content"] == [{"heading": "X", "body": "T."}]


def test_exercise_survives_document_end() -> None:
    result = _parse_tutorial_markdown(
        "## Exercises\n\n### Exercise 1: Practice\n\nDo the thing.\n"
    )
    assert result["exercises"] == [
        {"title": "Practice", "description": "Do the thing."}
    ]


def _redirect_home(monkeypatch: pytest.MonkeyPatch, home: object) -> None:
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))


@pytest.fixture(autouse=True)
def _isolated_home(
    tmp_path: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Issue #1118: never write synthesis diagnostics to the real home.

    ``_call_llm_for_tutorial`` persists every unusable answer under
    ``Path.home() / ".autoinfo" / "logs"``.  Without this redirect the test
    fixtures crowd out the newest-5 real diagnostic files, so every test in
    this module runs with HOME/USERPROFILE pointed at a throwaway directory.
    """
    _redirect_home(monkeypatch, tmp_path)


def test_unusable_output_is_persisted(
    tmp_path: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pathlib import Path

    from autoinfo.output.tutorial import _persist_unusable_tutorial

    home = Path(str(tmp_path))
    _redirect_home(monkeypatch, home)
    saved = _persist_unusable_tutorial("raw model answer")
    assert saved is not None
    path = Path(saved)
    assert path.parent == home / ".autoinfo" / "logs"
    assert path.read_text(encoding="utf-8") == "raw model answer"


def test_only_five_unusable_outputs_are_kept(
    tmp_path: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    import os
    from pathlib import Path

    from autoinfo.output.tutorial import _persist_unusable_tutorial

    home = Path(str(tmp_path))
    _redirect_home(monkeypatch, home)
    log_dir = home / ".autoinfo" / "logs"
    log_dir.mkdir(parents=True)
    for index in range(7):
        old = log_dir / f"tutorial-unusable-old{index}.md"
        old.write_text(f"old {index}", encoding="utf-8")
        os.utime(old, (1_000 + index, 1_000 + index))

    saved = _persist_unusable_tutorial("newest")
    assert saved is not None
    remaining = sorted(p.name for p in log_dir.glob("tutorial-unusable-*.md"))
    assert len(remaining) == 5
    assert "tutorial-unusable-old0.md" not in remaining
    assert "tutorial-unusable-old1.md" not in remaining
    assert "tutorial-unusable-old2.md" not in remaining


def test_persist_failure_never_breaks_generation(
    tmp_path: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pathlib import Path

    from autoinfo.output.tutorial import (
        _log_unparseable_tutorial,
        _persist_unusable_tutorial,
    )

    home = Path(str(tmp_path))
    _redirect_home(monkeypatch, home)
    # A file where the log directory should be makes mkdir fail with OSError.
    (home / ".autoinfo").write_text("not a directory", encoding="utf-8")
    assert _persist_unusable_tutorial("raw") is None
    _log_unparseable_tutorial("## Heading\nbody", usable=False)


def test_unusable_log_line_reports_saved_path(
    tmp_path: object, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    from pathlib import Path

    from autoinfo.output.tutorial import _log_unparseable_tutorial

    home = Path(str(tmp_path))
    _redirect_home(monkeypatch, home)
    with caplog.at_level("WARNING", logger="autoinfo.output"):
        _log_unparseable_tutorial("## Heading\nbody", usable=False)
    message = caplog.text
    assert "tutorial-unusable-" in message
    assert "saved=" in message
    assert len(list((home / ".autoinfo" / "logs").glob("tutorial-unusable-*.md"))) == 1


# ---------------------------------------------------------------------------
# Issue #1111: truncation-aware retry and sections[] normalization
# ---------------------------------------------------------------------------

_LONG_PARAGRAPH = "p" * 80

_USABLE_MARKDOWN = """# Tutorial

## Learning Objectives
- Explain the pipeline

## Content
### Part 1
Body text for part one.

## Summary
Wrap up in one sentence.
"""


def _tutorial_response(content: str, finish_reason: str = "stop") -> object:
    from unittest.mock import MagicMock

    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = content
    response.choices[0].finish_reason = finish_reason
    return response


class TestSectionShapeNormalization:
    @pytest.mark.parametrize(
        "section",
        [
            {"heading": "H", "paragraphs": [_LONG_PARAGRAPH, _LONG_PARAGRAPH]},
            {"heading": "H", "content": [_LONG_PARAGRAPH, _LONG_PARAGRAPH]},
            {"title": "H", "text": _LONG_PARAGRAPH},
        ],
        ids=["paragraphs", "content-list", "title-text"],
    )
    def test_every_section_shape_becomes_heading_body(
        self, section: dict[str, object]
    ) -> None:
        from autoinfo.output.tutorial import _normalize_tutorial_sections

        normalized = _normalize_tutorial_sections([section])
        assert normalized[0]["heading"] == "H"
        assert normalized[0]["body"]

    def test_paragraphs_are_joined_with_blank_lines(self) -> None:
        from autoinfo.output.tutorial import _normalize_tutorial_sections

        assert _normalize_tutorial_sections(
            [{"heading": "H", "paragraphs": ["a", "b"]}]
        ) == [{"heading": "H", "body": "a\n\nb"}]

    def test_top_level_string_list_becomes_overview(self) -> None:
        from autoinfo.output.tutorial import _normalize_tutorial_sections

        assert _normalize_tutorial_sections(["a", "b"]) == [
            {"heading": "Overview", "body": "a\n\nb"}
        ]

    def test_json_answer_is_usable_through_parse_markdown(self) -> None:
        import json

        payload = {
            "title": "t",
            "learning_objectives": ["a"],
            "sections": [{"heading": "H", "paragraphs": [_LONG_PARAGRAPH, _LONG_PARAGRAPH]}],
            "summary": "s",
        }
        assert _tutorial_has_content(_parse_tutorial_markdown(json.dumps(payload)))


class TestTruncatedJsonSalvage:
    def test_salvage_keeps_last_complete_element(self) -> None:
        from autoinfo.output.tutorial import _salvage_truncated_json

        truncated = (
            '{"title":"t","learning_objectives":["a"],'
            '"sections":[{"heading":"H","paragraphs":["half sent'
        )
        salvaged = _salvage_truncated_json(truncated)
        assert salvaged["learning_objectives"] == ["a"]
        assert salvaged["sections"] == [{"heading": "H"}]

    def test_salvage_closes_a_structurally_truncated_object(self) -> None:
        from autoinfo.output.tutorial import _salvage_truncated_json

        assert _salvage_truncated_json('{"a": 1, "b": [2, 3]') == {"a": 1, "b": [2, 3]}

    def test_salvage_returns_empty_for_non_json(self) -> None:
        from autoinfo.output.tutorial import _salvage_truncated_json

        assert _salvage_truncated_json("just prose, no braces") == {}

    def test_parse_markdown_salvages_truncated_json(self) -> None:
        truncated = '{"title":"t","learning_objectives":["a"],"summary":"s"'
        result = _parse_tutorial_markdown(truncated)
        assert result["objectives"] == ["a"]
        assert result["summary"] == "s"


class TestTruncationRetry:
    @staticmethod
    def _patches(responses: list[object]) -> tuple[object, object]:
        from unittest.mock import patch

        return (
            patch("autoinfo.output.get_config_path", return_value=None),
            patch("autoinfo.output.call_with_fallback", side_effect=responses),
        )

    def test_length_finish_reason_spends_one_short_markdown_retry(self) -> None:
        from autoinfo.output import _call_llm_for_tutorial

        config_patch, call_patch = self._patches(
            [
                _tutorial_response('{"title": "t", "sections": [', "length"),
                _tutorial_response(_USABLE_MARKDOWN),
            ]
        )
        with config_patch, call_patch as calls:
            result = _call_llm_for_tutorial("prompt")

        assert calls.call_count == 2
        retry_kwargs = calls.call_args_list[1].kwargs
        assert "Return ONLY markdown, no JSON" in retry_kwargs["messages"][1]["content"]
        assert retry_kwargs["json_mode"] is False
        assert _tutorial_has_content(result)

    def test_length_then_unusable_records_truncated_tier(self) -> None:
        from autoinfo.output import (
            _call_llm_for_tutorial,
            _kb_fallback_reason,
            llm_provenance,
            mark_kb_fallback,
            reset_llm_provenance,
        )

        reset_llm_provenance()
        try:
            config_patch, call_patch = self._patches(
                [
                    _tutorial_response('{"title": "t"', "length"),
                    _tutorial_response("still prose"),
                ]
            )
            with config_patch, call_patch:
                _call_llm_for_tutorial("prompt")
            mark_kb_fallback(_kb_fallback_reason("tutorial_llm_unusable"))
            assert llm_provenance()["kb_fallback_reasons"] == [
                "tutorial_llm_unusable:truncated"
            ]
        finally:
            reset_llm_provenance()

    def test_unusable_answer_persists_under_isolated_home(
        self, tmp_path: object, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Issue #1118: diagnostics land in the test home, never the real one."""
        from pathlib import Path

        from autoinfo.output import _call_llm_for_tutorial

        home = Path(str(tmp_path))
        assert Path.home() == home
        config_patch, call_patch = self._patches(
            [
                _tutorial_response('{"title": "t"', "length"),
                _tutorial_response("still prose"),
            ]
        )
        with config_patch, call_patch:
            _call_llm_for_tutorial("prompt")

        saved = list((home / ".autoinfo" / "logs").glob("tutorial-unusable-*.md"))
        assert saved, "unusable answer must be persisted under the test home"

    def test_truncated_json_is_salvaged_without_a_retry(self) -> None:
        from autoinfo.output import _call_llm_for_tutorial

        truncated = (
            '{"title":"t","learning_objectives":["a"],'
            '"sections":[{"heading":"H","body":"B"}],"summary":"s"'
        )
        config_patch, call_patch = self._patches([_tutorial_response(truncated)])
        with config_patch, call_patch as calls:
            result = _call_llm_for_tutorial("prompt")

        assert calls.call_count == 1
        assert _tutorial_has_content(result)


class TestContentlessJsonRetry:
    """Issue #1113: a parsed-but-empty answer gets the single strict retry."""

    _CONTENTLESS = '{"This response is Markdown as requested" : "See below" }'

    def test_contentless_json_spends_one_strict_markdown_retry(
        self, tmp_path: object, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from autoinfo.output import _call_llm_for_tutorial

        _redirect_home(monkeypatch, tmp_path)
        config_patch, call_patch = TestTruncationRetry._patches(
            [
                _tutorial_response(self._CONTENTLESS),
                _tutorial_response(_USABLE_MARKDOWN),
            ]
        )
        with config_patch, call_patch as calls:
            result = _call_llm_for_tutorial("prompt")

        assert calls.call_count == 2
        assert calls.call_args_list[1].kwargs["json_mode"] is False
        assert _tutorial_has_content(result)

    def test_contentless_json_retries_only_once(
        self, tmp_path: object, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from autoinfo.output import _call_llm_for_tutorial

        _redirect_home(monkeypatch, tmp_path)
        config_patch, call_patch = TestTruncationRetry._patches(
            [
                _tutorial_response(self._CONTENTLESS),
                _tutorial_response('{"still": "not a tutorial"}'),
            ]
        )
        with config_patch, call_patch as calls:
            result = _call_llm_for_tutorial("prompt")

        assert calls.call_count == 2
        assert isinstance(result, dict)
        assert not _tutorial_has_content(result)


# ---------------------------------------------------------------------------
# Issue #1114: unwrap the envelope before normalization; a missing Summary
# section no longer makes a complete tutorial a shell
# ---------------------------------------------------------------------------

_LONG_SECTION_BODY = (
    "This section walks through the collection pipeline in enough detail to be "
    "real prose: every entry keeps its source, its raw payload and its parsed "
    "summary, and the tutorial explains how each stage hands off to the next. "
) * 8

_NO_SUMMARY_MARKDOWN = f"""# Tutorial

## Learning Objectives
- Explain the pipeline

## Content
### Part 1
{_LONG_SECTION_BODY}

## Exercises
### Exercise 1: Trace it
Follow one entry through the pipeline.
"""


class TestEnvelopeBeforeNormalization:
    """Issue #1114: the raw answer is unwrapped before key normalization."""

    def test_first_answer_json_envelope_is_unwrapped_without_retry(self) -> None:
        import json

        from autoinfo.output import _call_llm_for_tutorial

        envelope = json.dumps({"content": _NO_SUMMARY_MARKDOWN})
        config_patch, call_patch = TestTruncationRetry._patches(
            [_tutorial_response(envelope)]
        )
        with config_patch, call_patch as calls:
            result = _call_llm_for_tutorial("prompt")

        assert calls.call_count == 1
        assert _tutorial_has_content(result)

    def test_envelope_wins_over_the_normalized_blob(self) -> None:
        """Without the ordering fix the normalized blob shadows the tutorial."""
        import json

        from autoinfo.output import _call_llm_for_tutorial

        envelope = json.dumps({"content": _NO_SUMMARY_MARKDOWN, "summary": "S."})
        config_patch, call_patch = TestTruncationRetry._patches(
            [_tutorial_response(envelope)]
        )
        with config_patch, call_patch as calls:
            result = _call_llm_for_tutorial("prompt")

        assert calls.call_count == 1
        assert result["objectives"] == ["Explain the pipeline"]
        assert [section["heading"] for section in result["content"]] == ["Part 1"]

    def test_retry_envelope_is_unwrapped(
        self, tmp_path: object, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import json

        from autoinfo.output import _call_llm_for_tutorial

        _redirect_home(monkeypatch, tmp_path)
        config_patch, call_patch = TestTruncationRetry._patches(
            [
                _tutorial_response('{"title": "t"}'),
                _tutorial_response(json.dumps({"content": _NO_SUMMARY_MARKDOWN})),
            ]
        )
        with config_patch, call_patch as calls:
            result = _call_llm_for_tutorial("prompt")

        assert calls.call_count == 2
        assert _tutorial_has_content(result)

    def test_unwrap_rejects_the_normalized_section_list(self) -> None:
        """Locks the new order: normalization destroys the envelope shape."""
        from autoinfo.output.tutorial import _unwrap_tutorial_payload

        normalized = _normalize_tutorial_keys({"content": _NO_SUMMARY_MARKDOWN})
        assert isinstance(normalized["content"], list)
        assert _unwrap_tutorial_payload(normalized) == ""


class TestMissingSummaryIsNotAShell:
    def test_complete_markdown_without_summary_is_usable(self) -> None:
        result = _parse_tutorial_markdown(_NO_SUMMARY_MARKDOWN)
        assert result["summary"] == ""
        assert _tutorial_has_content(result)

    @pytest.mark.parametrize(
        "shell",
        [
            {"content": "todo"},
            {"objectives": ["a"], "content": "", "summary": "b"},
        ],
        ids=["short-content", "empty-content"],
    )
    def test_shell_stays_unusable_and_records_fallback(
        self, shell: dict[str, object], tmp_path: object, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import json

        from autoinfo.output import (
            _call_llm_for_tutorial,
            _kb_fallback_reason,
            llm_provenance,
            mark_kb_fallback,
            reset_llm_provenance,
        )

        _redirect_home(monkeypatch, tmp_path)
        reset_llm_provenance()
        try:
            config_patch, call_patch = TestTruncationRetry._patches(
                [
                    _tutorial_response(json.dumps(shell)),
                    _tutorial_response(json.dumps(shell)),
                ]
            )
            with config_patch, call_patch as calls:
                result = _call_llm_for_tutorial("prompt")

            assert calls.call_count == 2
            assert not _tutorial_has_content(result)
            mark_kb_fallback(_kb_fallback_reason("tutorial_llm_unusable"))
            assert llm_provenance()["kb_fallback_reasons"] == [
                "tutorial_llm_unusable:no_json_after_retry"
            ]
        finally:
            reset_llm_provenance()
