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
