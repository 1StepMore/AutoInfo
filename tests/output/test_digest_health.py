"""#1053: ``generate_digest`` reports input health on the returned text.

The CLI needs to tell "nothing collected" from "collected but every summary is
an empty placeholder" without re-querying the KB.  The returned ``DigestText``
(str subclass) carries ``diagnostics`` counted before the product filters drop
the unusable entries, so the counts describe what the domain actually holds.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock, patch

from autoinfo.output import generate_digest
from tests._freshness import fresh_date


def _entry(entry_id: str, summary: str) -> dict[str, Any]:
    return {
        "entry_id": entry_id,
        "title": f"Entry {entry_id}",
        "language": "en",
        "domain": "medical-research",
        "tier": "01-Raw",
        "source_url": f"https://example.com/{entry_id}",
        "source_type": "api",
        "source_platform": "pubmed",
        "collected_at": fresh_date(1),
        "summary": summary,
        "tags": "[]",
        "quality_tier": 1,
        "relevance_score": 80.0,
        "dedup_status": "unique",
        "file_path": "",
    }


def _generate(entries: list[dict[str, Any]]) -> dict[str, Any]:
    store = MagicMock()
    store.list_entries.return_value = entries
    with (
        patch("autoinfo.output.KBStore", return_value=store),
        patch("autoinfo.output._call_llm_for_digest", return_value={}),
    ):
        result = generate_digest(domain="medical-research", period="weekly")
    assert isinstance(result, str)
    return result.diagnostics  # type: ignore[attr-defined,no-any-return]


def test_all_placeholders_are_reported() -> None:
    diagnostics = _generate([_entry("p1", ""), _entry("p2", ""), _entry("p3", "")])

    assert diagnostics["entries"] == 3
    assert diagnostics["usable"] == 0
    assert diagnostics["placeholders"] == 3


def test_partial_placeholders_are_reported() -> None:
    diagnostics = _generate(
        [_entry("ok", "A real summary."), _entry("p1", ""), _entry("p2", "")]
    )

    assert diagnostics["entries"] == 3
    assert diagnostics["usable"] == 1
    assert diagnostics["placeholders"] == 2


def test_zero_entries_are_reported() -> None:
    diagnostics = _generate([])

    assert diagnostics["entries"] == 0
    assert diagnostics["usable"] == 0
    assert diagnostics["placeholders"] == 0


def test_all_usable_are_reported() -> None:
    diagnostics = _generate([_entry("a", "Summary A."), _entry("b", "Summary B.")])

    assert diagnostics["entries"] == 2
    assert diagnostics["usable"] == 2
    assert diagnostics["placeholders"] == 0
