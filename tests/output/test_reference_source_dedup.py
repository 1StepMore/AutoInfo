"""Issue #1225 — one source, one reference.

Two KB entries can carry the SAME source (same PubMed id, whether the URL is
the efetch endpoint ``?db=pubmed&id=43181645&retmode=xml`` or the canonical
article page ``pubmed.ncbi.nlm.nih.gov/43181645/``) while keeping distinct
summaries from two extraction runs of one paper.  The reference builder listed
both, so a premium briefing rendered the same source twice.

References are now de-duplicated by ``_reference_dedup_key`` (highest-ranked
occurrence kept), so a source is listed once.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from autoinfo.output import (
    _normalize_digest_product_context,
    _reference_dedup_key,
    _sorted_ref_entries,
)


def _entry(eid: str, title: str, summary: str, url: str, relevance: float) -> dict[str, Any]:
    return {
        "entry_id": eid,
        "title": title,
        "summary": summary,
        "source_url": url,
        "source_type": "api",
        "source_platform": "pubmed",
        "domain": "medical-research",
        "relevance_score": relevance,
        "language": "en",
        "tags": "[]",
        "tier": "01-Raw",
        "collected_at": (date.today() - timedelta(days=1)).isoformat(),
    }


_EFETCH = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    "?db=pubmed&id=43181645&retmode=xml"
)
_CANONICAL = "https://pubmed.ncbi.nlm.nih.gov/43181645/"


class TestReferenceDedupKey:
    def test_pubmed_efetch_and_canonical_share_a_key(self) -> None:
        assert _reference_dedup_key({"source_url": _EFETCH}) == "pubmed:43181645"
        assert _reference_dedup_key({"source_url": _CANONICAL}) == "pubmed:43181645"

    def test_empty_url_has_empty_key(self) -> None:
        assert _reference_dedup_key({"source_url": ""}) == ""
        assert _reference_dedup_key({}) == ""

    def test_non_pubmed_url_normalized(self) -> None:
        assert _reference_dedup_key(
            {"source_url": "HTTPS://Example.COM/Path/?b=2&a=1#frag"}
        ) == _reference_dedup_key({"source_url": "https://example.com/Path?a=1&b=2"})


class TestSortedRefEntriesDedup:
    def test_same_pubmed_id_listed_once_highest_ranked_kept(self) -> None:
        first = _entry("a", "Study A (run 1)", "Summary A.", _EFETCH, 90.0)
        second = _entry("b", "Study A (run 2)", "Summary B.", _CANONICAL, 80.0)
        result = _sorted_ref_entries([first, second], domain="medical-research")
        assert len(result) == 1
        assert result[0]["entry_id"] == "a"

    def test_distinct_sources_are_kept(self) -> None:
        entries = [
            _entry("a", "Study A", "Summary A.", "https://pubmed.ncbi.nlm.nih.gov/1/", 90.0),
            _entry("b", "Study B", "Summary B.", "https://pubmed.ncbi.nlm.nih.gov/2/", 80.0),
        ]
        result = _sorted_ref_entries(entries, domain="medical-research")
        assert {e["entry_id"] for e in result} == {"a", "b"}


class TestDigestReferencesListedOnce:
    def test_digest_references_dedupe_same_source(self) -> None:
        entries = [
            _entry("a", "Study A (run 1)", "Summary A.", _EFETCH, 90.0),
            _entry("b", "Study A (run 2)", "Summary B.", _CANONICAL, 80.0),
        ]
        ctx: dict[str, Any] = {
            "title": "Weekly Digest \u2014 medical-research",
            "domain": "medical-research",
            "entries": entries,
            "llm_synthesis": {
                "executive_summary": "Synthesis.",
                "key_findings": [],
                "recommendations": [],
            },
        }
        flat = _normalize_digest_product_context(ctx, "medical-research")
        urls = [ref["source_url"] for ref in flat["references"]]
        assert len(urls) == 1
