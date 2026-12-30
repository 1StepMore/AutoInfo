"""Issue #1227 — tutorial exercises cover only the Content-covered entries,
and the duration reflects the actual volume.

The KB-derived exercise fallback iterated EVERY entry while the Content covered
only the entries the lesson actually cited: a 333-entry domain rendered 333
exercises for a 10-entry lesson, including exercises about entries whose Content
explicitly said they carried no substantive detail.  The header meanwhile read
"Duration: 40 minutes" for that 333-exercise lesson.

Exercises are now derived only from the entries the Content substantively
covers, and the duration is derived deterministically from the final exercise
count.
"""

from __future__ import annotations

from typing import Any

from autoinfo.output import (
    _content_covered_entries,
    _derive_tutorial_duration,
    _ensure_objective_coverage,
    _ensure_tutorial_complete,
)
from autoinfo.output.tutorial import (
    _align_further_reading,
    _entry_derived_sections,
    _grounded_objectives,
)


def _entry(eid: str, title: str, url: str) -> dict[str, Any]:
    return {
        "entry_id": eid,
        "title": title,
        "summary": f"Summary of {title}.",
        "source_url": url,
    }


def _entries(n: int) -> list[dict[str, Any]]:
    return [_entry(f"e{i}", f"Entry {i}", f"https://example.com/{i}") for i in range(1, n + 1)]


class TestContentCoverage:
    def test_covers_entries_cited_by_url(self) -> None:
        entries = _entries(5)
        content = [
            {"heading": "Intro", "body": "Body one. (Source: https://example.com/1)"},
            {"heading": "Second", "body": "Body two. (Source: https://example.com/2)"},
        ]
        covered = _content_covered_entries(content, entries)
        assert [e["entry_id"] for e in covered] == ["e1", "e2"]

    def test_excludes_non_substantive_mentions(self) -> None:
        entries = [
            _entry("e1", "Substantive", "https://example.com/1"),
            _entry("e2", "Thin item", "https://example.com/2"),
        ]
        content = [
            {"heading": "S1", "body": "Real content here. (Source: https://example.com/1)"},
            {
                "heading": "S2",
                "body": "This entry has no substantive policy specifics. "
                "(Source: https://example.com/2)",
            },
        ]
        covered = _content_covered_entries(content, entries)
        assert [e["entry_id"] for e in covered] == ["e1"]

    def test_falls_back_to_all_entries_without_signal(self) -> None:
        entries = _entries(3)
        # Only one title matches, so the covered set is that one entry; but a
        # content list with no URL/title signal at all returns the full set.
        assert _content_covered_entries([], entries) == entries
        assert _content_covered_entries([{"heading": "", "body": ""}], entries) == entries


class TestExerciseCoverage:
    def test_exercises_only_for_covered_entries(self) -> None:
        entries = _entries(10)
        content = [
            {"heading": "Intro", "body": "Intro. (Source: https://example.com/1)"},
            {"heading": "Second", "body": "Second. (Source: https://example.com/2)"},
        ]
        result = _ensure_tutorial_complete(
            {"title": "T", "content": content, "exercises": [], "duration": "40 minutes"},
            "online-education",
            entries,
            "student",
        )
        assert len(result["exercises"]) == 2
        titles = " ".join(ex["title"] for ex in result["exercises"])
        assert "Entry 1" in titles
        assert "Entry 2" in titles
        assert "Entry 3" not in titles

    def test_uncovered_entries_never_appear_in_exercises(self) -> None:
        entries = _entries(10)
        content = [{"heading": "Only", "body": "Body. (Source: https://example.com/1)"}]
        result = _ensure_tutorial_complete(
            {"title": "T", "content": content, "exercises": [], "duration": "40 minutes"},
            "online-education",
            entries,
            "student",
        )
        rendered = " ".join(ex["title"] for ex in result["exercises"])
        for i in range(2, 11):
            assert f"Entry {i}" not in rendered


class TestDurationMatchesVolume:
    def test_duration_scales_with_exercise_count(self) -> None:
        assert _derive_tutorial_duration([{}] * 3) == "3 minutes"
        assert _derive_tutorial_duration([{}] * 10) == "10 minutes"

    def test_duration_floor_is_one_minute(self) -> None:
        assert _derive_tutorial_duration([]) == "1 minutes"

    def test_duration_without_content_text_is_the_exercise_count(self) -> None:
        """#1292: the default ``content_text=""`` keeps the historical reading."""
        assert _derive_tutorial_duration([{}] * 3, "") == "3 minutes"
        assert _derive_tutorial_duration([{}] * 10, "") == "10 minutes"

    def test_llm_duration_overridden_by_volume(self) -> None:
        entries = _entries(2)
        content = [
            {"heading": "S1", "body": "Body. (Source: https://example.com/1)"},
            {"heading": "S2", "body": "Body. (Source: https://example.com/2)"},
        ]
        result = _ensure_tutorial_complete(
            {"title": "T", "content": content, "exercises": [], "duration": "40 minutes"},
            "online-education",
            entries,
            "student",
        )
        # 2 exercises + 1 minute of reading time (#1292: the header counts the
        # Content the reader must read, not just the exercises).
        assert result["duration"] == "3 minutes"


# ---------------------------------------------------------------------------
# Issue #1251 — differentiated exercises, grounded objectives, aligned reading
# ---------------------------------------------------------------------------


class TestExerciseDifferentiation:
    def test_exercises_differ_beyond_the_entry_title(self) -> None:
        """The KB-derived fallback used one identical question for every entry."""
        _, _, exercises, _ = _entry_derived_sections(_entries(5))
        titles = [ex["title"] for ex in exercises]
        assert len(set(titles)) == 5
        # At least four distinct task shapes (not one template repeated).
        shapes = {title.split("'")[0] for title in titles}
        assert len(shapes) >= 4, titles

    def test_exercise_is_anchored_in_the_entry_content(self) -> None:
        entries = [
            {
                "entry_id": "e1",
                "title": "Alpha",
                "summary": "Alpha finding is important. A second sentence follows.",
            }
        ]
        _, _, exercises, _ = _entry_derived_sections(entries)
        assert "Alpha finding is important." in exercises[0]["description"]

    def test_language_learning_exercises_unchanged_shape(self) -> None:
        _, _, exercises, _ = _entry_derived_sections(
            _entries(2), lang_learning=True, target_language="pt"
        )
        assert all("summary in pt" in ex["description"] for ex in exercises)


class TestObjectiveGrounding:
    def test_objective_promising_uncovered_subject_is_dropped(self) -> None:
        content = [
            {
                "heading": "Engineering",
                "body": "The Brooklyn Bridge was an engineering and history milestone.",
            }
        ]
        objectives = [
            "Understand the engineering behind the bridge.",
            "Identify connections between history and broader themes in "
            "education, engineering, and the arts.",
        ]
        assert _grounded_objectives(objectives, content) == [
            "Understand the engineering behind the bridge."
        ]

    def test_ensure_complete_drops_an_unmet_objective(self) -> None:
        entries = [
            {
                "entry_id": "e1",
                "title": "Bridge",
                "summary": "The Brooklyn Bridge was an engineering and history feat.",
            }
        ]
        llm = {
            "title": "T",
            "objectives": [
                "Identify themes in education, engineering, and history."
            ],
            "content": [
                {
                    "heading": "Bridge",
                    "body": "The Brooklyn Bridge was an engineering and history feat.",
                }
            ],
            "exercises": [
                {"title": "A", "description": "B"},
                {"title": "C", "description": "D"},
            ],
            "summary": "S.",
            "further_reading": [],
        }
        result = _ensure_tutorial_complete(llm, "online-education", entries, "student")
        assert all("education" not in objective for objective in result["objectives"])
        assert result["objectives"], "the section must never empty"


class TestFurtherReadingAlignment:
    def test_further_reading_covers_the_cited_sources(self) -> None:
        entries = _entries(5)
        body = " ".join(
            f"Body (Source: https://example.com/{i})." for i in range(1, 6)
        )
        llm = {
            "title": "T",
            "objectives": ["Understand the topic."],
            "content": [{"heading": "S", "body": body}],
            "exercises": [
                {"title": "A", "description": "B"},
                {"title": "C", "description": "D"},
            ],
            "summary": "S.",
            "further_reading": ["Only one reading item."],
        }
        result = _ensure_tutorial_complete(llm, "online-education", entries, "student")
        # Sources lists the 5 cited entries; Further Reading must not list fewer.
        assert len(result["further_reading"]) >= 5

    def test_no_citations_leaves_further_reading_unchanged(self) -> None:
        existing = ["Only one reading item."]
        assert (
            _align_further_reading(existing, [{"heading": "S", "body": "No URL."}], [], "", [])
            == existing
        )

    def test_title_match_prevents_duplicate_reading_item(self) -> None:
        entry: dict[str, Any] = {
            "entry_id": "e1",
            "title": "The Weird Christmas Cards of Victorian England: A Mouse Riding a Lobster",
            "summary": "Victorian cards were bizarre.",
            "source_url": "https://example.com/cards",
        }
        content = [{"heading": "Cards", "body": "Text (Source: https://example.com/cards)."}]
        existing = [
            '- "The Weird Christmas Cards of Victorian England" on Open Culture \u2014 a look'
        ]
        out = _align_further_reading(existing, content, [], "", [entry])
        assert out == existing


# ---------------------------------------------------------------------------
# Issue #1292 — every Content section is named by some objective
# ---------------------------------------------------------------------------


class TestObjectiveCoverage:
    """A Content section no objective names is an under-described lesson.

    Observed: three Content sections, one objective.  ``_grounded_objectives``
    (#1251) drops an objective that promises an uncovered subject area but
    never adds one back for a section nothing promises.
    """

    _OBJECTIVE = (
        "Examine how ambitious projects \u2014 from bridges to theme parks \u2014 "
        "overcome seemingly impossible challenges."
    )
    _CONTENT = [
        {"heading": "The Reinvention of Christmas", "body": "Body one."},
        {"heading": "Building the Impossible: From Bridges to Theme Parks", "body": "Body two."},
        {
            "heading": "Learning Across the Ages: From Ancient Greece to Modern Universities",
            "body": "Body three.",
        },
    ]

    def test_uncovered_sections_get_a_derived_objective(self) -> None:
        out = _ensure_objective_coverage([self._OBJECTIVE], self._CONTENT)
        # The existing objective is kept verbatim, in place.
        assert out[0] == self._OBJECTIVE
        assert len(out) == 3
        assert "Understand the key findings in 'The Reinvention of Christmas'" in out
        assert (
            "Understand the key findings in "
            "'Learning Across the Ages: From Ancient Greece to Modern Universities'" in out
        )

    def test_a_section_already_covered_is_not_duplicated(self) -> None:
        # The objective names 4 of the heading's 5 salient words (building,
        # impossible, bridges, theme, parks) -> >=50% -> already covered.
        out = _ensure_objective_coverage([self._OBJECTIVE], [self._CONTENT[1]])
        assert out == [self._OBJECTIVE]

    def test_fully_covered_content_is_returned_unchanged(self) -> None:
        objectives = [
            "Understand the key findings in 'Alpha Findings'",
            "Understand the key findings in 'Beta Findings'",
        ]
        content = [
            {"heading": "Alpha Findings", "body": "Body."},
            {"heading": "Beta Findings", "body": "Body."},
        ]
        assert _ensure_objective_coverage(objectives, content) == objectives

    def test_no_content_leaves_the_objectives_unchanged(self) -> None:
        assert _ensure_objective_coverage([self._OBJECTIVE], []) == [self._OBJECTIVE]

    def test_heading_without_salient_words_is_skipped(self) -> None:
        # Every word is a stopword or shorter than four characters.
        assert _ensure_objective_coverage([], [{"heading": "The Art of It", "body": "B."}]) == []

    def test_ensure_complete_covers_every_content_section(self) -> None:
        entries = _entries(3)
        content = [
            {"heading": "Alpha Results", "body": "Body (Source: https://example.com/1)."},
            {"heading": "Beta Methods", "body": "Body two (Source: https://example.com/2)."},
            {"heading": "Gamma Context", "body": "Body three (Source: https://example.com/3)."},
        ]
        result = _ensure_tutorial_complete(
            {
                "title": "T",
                "objectives": ["Understand the key findings in 'Beta Methods'"],
                "content": content,
                "exercises": [
                    {"title": "A", "description": "B"},
                    {"title": "C", "description": "D"},
                ],
                "summary": "S.",
            },
            "online-education",
            entries,
            "student",
        )
        assert result["objectives"][0] == "Understand the key findings in 'Beta Methods'"
        assert len(result["objectives"]) == 3
        rendered = " ".join(result["objectives"])
        for heading in ("Alpha Results", "Beta Methods", "Gamma Context"):
            assert heading in rendered


class TestDurationIncludesReadingTime:
    """#1292: the header counts the Content the reader must read, not just exercises."""

    def test_reading_time_is_added_to_the_exercise_volume(self) -> None:
        assert _derive_tutorial_duration([{}] * 10, "word " * 2000) == "20 minutes"

    def test_reading_time_rounds_up_to_a_whole_minute(self) -> None:
        # 2001 words -> 11 minutes of reading on top of 1 exercise.
        assert _derive_tutorial_duration([{}], "word " * 2001) == "12 minutes"

    def test_cjk_content_is_counted_in_characters(self) -> None:
        # 500 CJK characters = 1 minute at 500 characters/minute.
        assert _derive_tutorial_duration([], "\u5b66\u4e60" * 250) == "1 minutes"
        # 1000 CJK characters = 2 minutes.
        assert _derive_tutorial_duration([], "\u5b66\u4e60" * 500) == "2 minutes"

    def test_empty_content_text_keeps_the_exercise_only_reading(self) -> None:
        assert _derive_tutorial_duration([{}] * 3) == "3 minutes"
