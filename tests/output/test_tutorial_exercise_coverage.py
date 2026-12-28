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
        assert result["duration"] == "2 minutes"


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
