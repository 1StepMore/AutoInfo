"""Issue #1222 — a digest entry must always carry a Summary line.

``digest.md.j2`` renders ``**Summary**`` only when the entry carries one.  A
failed extraction (empty ``tl_dr``) still stores the entry (``process.py``
writes it with an empty summary), and ``_enrich_product_entries`` loads its
body from the KB file so ``_is_test_entry`` keeps it — producing a digest row
with a title and a source but no Summary (observed: digest entries 13 and 14).

The digest path now drops entries whose summary is empty/placeholder, so a
digest never lists an entry it cannot summarise (the KB keeps it; the #1053
input-health count is taken before this filter).
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any
from unittest.mock import MagicMock, patch

from autoinfo.output import (
    _fill_digest_summaries,
    _filter_digest_entries,
    generate_digest,
)


def _entry(
    eid: str,
    title: str,
    summary: str,
    *,
    file_path: str = "",
    url: str | None = None,
) -> dict[str, Any]:
    return {
        "entry_id": eid,
        "title": title,
        "summary": summary,
        "domain": "medical-research",
        "tier": "01-Raw",
        "language": "en",
        "source_url": url or f"https://example.com/{eid}",
        "source_type": "api",
        "source_platform": "pubmed",
        "collected_at": (date.today() - timedelta(days=1)).isoformat(),
        "relevance_score": 80.0,
        "tags": "[]",
        "quality_tier": 1,
        "dedup_status": "unique",
        "file_path": file_path,
    }


def _body_file(tmp_path: Any, name: str) -> str:
    path = tmp_path / name
    path.write_text("## Original Content\n\nSome real article body text.\n", encoding="utf-8")
    return str(path)


class TestFillDigestSummaries:
    def test_backfills_summary_from_body(self) -> None:
        entries = [
            _entry("ok", "A real story", "A real summary."),
            {
                **_entry("empty", "A summaryless story", ""),
                "content": "Some real article body text. Another sentence.",
            },
        ]
        kept = _fill_digest_summaries(entries)
        assert [e["entry_id"] for e in kept] == ["ok", "empty"]
        assert kept[1]["summary"] == (
            "Some real article body text. Another sentence."
        )  # #1298: fill the max_chars budget with complete sentences

    def test_drops_entry_with_no_summary_and_no_body(self) -> None:
        entries = [
            _entry("ok", "A real story", "A real summary."),
            _entry("empty", "A summaryless story", ""),
        ]
        kept = _fill_digest_summaries(entries)
        assert [e["entry_id"] for e in kept] == ["ok"]


class TestFilterDigestEntriesBackfills:
    def test_backfills_entry_kept_only_by_its_file_body(self, tmp_path: Any) -> None:
        """A failed extraction with a KB file body keeps its digest row, with a Summary."""
        body = _body_file(tmp_path, "entry.md")
        entries = [
            _entry("ok", "A real story", "A real summary."),
            _entry("empty", "A summaryless story", "", file_path=body),
        ]
        result = _filter_digest_entries(entries)
        by_id = {e["entry_id"]: e for e in result}
        assert "empty" in by_id
        assert by_id["empty"]["summary"] == "Some real article body text."


class TestDigestRenderSummaryAlwaysPresent:
    @patch("autoinfo.output.KBStore")
    @patch("autoinfo.output._call_llm_for_digest")
    def test_markdown_digest_has_summary_for_every_entry(
        self, mock_llm: MagicMock, mock_kb: MagicMock, tmp_path: Any
    ) -> None:
        body = _body_file(tmp_path, "entry.md")
        entries = [
            _entry("ok", "A real story", "A real summary.", url="https://example.com/ok"),
            _entry(
                "empty",
                "A summaryless story",
                "",
                file_path=body,
                url="https://example.com/empty",
            ),
        ]
        mock_llm.return_value = {}
        store = MagicMock()
        store.list_entries.return_value = entries
        mock_kb.return_value = store

        result = generate_digest(domain="medical-research", period="weekly", format="markdown")
        body_text = str(result)
        assert "A real story" in body_text
        assert "A summaryless story" in body_text
        assert "**Summary**: A real summary." in body_text
        assert "**Summary**: Some real article body text." in body_text
