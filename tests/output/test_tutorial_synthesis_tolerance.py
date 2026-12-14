"""Issue #1098: tutorial synthesis tolerates natural key names and headings.

Covers the two acceptance paths that used to fall back to KB-derived content
unconditionally: JSON answers using ``learning_objectives`` / ``sections`` and
markdown answers using h3, trailing colons or full-line bold headings.
"""

from __future__ import annotations

import pytest

from autoinfo.output import _parse_tutorial_markdown, _tutorial_has_content
from autoinfo.output.tutorial import _normalize_tutorial_keys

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
