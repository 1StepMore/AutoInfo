"""Issue #1004 — ``quality_gate_status`` disambiguates "not blocked" from "not run".

``quality_flags`` is a legacy boolean map: ``false`` cannot tell whether a gate
ran and passed or never ran at all (LLM unreachable / misconfigured).  The
tri-state ``quality_gate_status`` map (``pass`` / ``flag`` / ``unevaluated``)
is written alongside it without changing ``quality_flags`` semantics.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import yaml

from autoinfo.kb import KBStore, _build_frontmatter
from autoinfo.models import KBEntry
from autoinfo.quality import QualityResult


def _entry() -> KBEntry:
    return KBEntry(entry_id="e1", title="T", domain="d")


def _make_results() -> dict[str, QualityResult]:
    return {
        # judged=True by default, not flagged → "pass"
        "G0-SchemaIntegrity": QualityResult(
            gate_name="G0-SchemaIntegrity", passed=True, flagged=False
        ),
        # ran and flagged → "flag"
        "G2-Dedup": QualityResult(gate_name="G2-Dedup", passed=True, flagged=True),
        # could not run (LLM unreachable) → "unevaluated"
        "G3-RelevanceScoring": QualityResult(
            gate_name="G3-RelevanceScoring", passed=False, flagged=False, judged=False
        ),
    }


def _parse(frontmatter: str) -> dict[str, object]:
    parsed = yaml.safe_load(frontmatter)
    assert isinstance(parsed, dict)
    return parsed


class TestGateStatusFrontmatter:
    def test_tri_state_values(self) -> None:
        fm = _parse(_build_frontmatter(_entry(), _make_results()))

        assert fm["quality_gate_status"] == {
            "G0-SchemaIntegrity": "pass",
            "G2-Dedup": "flag",
            "G3-RelevanceScoring": "unevaluated",
        }

    def test_quality_flags_unchanged(self) -> None:
        """Backward compatibility: quality_flags keeps its legacy values."""
        entry = _entry()
        entry.quality_flags = {"G1-SourceAuthority": False}
        results = _make_results()

        fm = _parse(_build_frontmatter(entry, results))

        expected = dict(entry.quality_flags)
        for gate_name, result in results.items():
            expected[gate_name] = result.flagged
        assert fm["quality_flags"] == expected

    def test_existing_gate_status_merges_and_overrides(self) -> None:
        entry = _entry()
        entry.quality_gate_status = {
            "G0-SchemaIntegrity": "flag",  # overridden by this run → "pass"
            "G1-SourceAuthority": "flag",  # untouched (not in this run)
        }

        fm = _parse(_build_frontmatter(entry, _make_results()))

        assert fm["quality_gate_status"] == {
            "G0-SchemaIntegrity": "pass",
            "G1-SourceAuthority": "flag",
            "G2-Dedup": "flag",
            "G3-RelevanceScoring": "unevaluated",
        }

    def test_round_trips_into_kbentry(self) -> None:
        fm = _parse(_build_frontmatter(_entry(), _make_results()))

        entry = KBEntry.from_dict(fm)

        assert entry.quality_gate_status == {
            "G0-SchemaIntegrity": "pass",
            "G2-Dedup": "flag",
            "G3-RelevanceScoring": "unevaluated",
        }
        assert entry.quality_flags == {
            "G0-SchemaIntegrity": False,
            "G2-Dedup": True,
            "G3-RelevanceScoring": False,
        }


class TestGateStatusReadPath:
    def test_reindex_reads_gate_status(self, tmp_path: Path) -> None:
        store = KBStore(base_path=tmp_path / "knowledge", min_content_chars=0)
        md = store.base_path / "d" / "01-Raw" / "entry.md"
        md.parent.mkdir(parents=True, exist_ok=True)
        md.write_text(
            "---\n"
            "entry_id: e1\n"
            "title: T\n"
            "domain: d\n"
            "tier: 01-Raw\n"
            "quality_flags:\n"
            "  G3-RelevanceScoring: true\n"
            "quality_gate_status:\n"
            "  G3-RelevanceScoring: flag\n"
            "---\n\n# Body\n",
            encoding="utf-8",
        )

        captured: list[KBEntry] = []
        with patch.object(store.index, "index_entry", side_effect=captured.append):
            result = store.reindex_knowledge_base(domain="d")

        assert result["errors"] == []
        assert len(captured) == 1
        assert captured[0].quality_gate_status == {"G3-RelevanceScoring": "flag"}

    def test_old_frontmatter_without_gate_status(self, tmp_path: Path) -> None:
        store = KBStore(base_path=tmp_path / "knowledge", min_content_chars=0)
        md = store.base_path / "d" / "01-Raw" / "old.md"
        md.parent.mkdir(parents=True, exist_ok=True)
        md.write_text(
            "---\n"
            "entry_id: old1\n"
            "title: Old\n"
            "domain: d\n"
            "tier: 01-Raw\n"
            "quality_flags:\n"
            "  G0-SchemaIntegrity: false\n"
            "---\n\n# Body\n",
            encoding="utf-8",
        )

        captured: list[KBEntry] = []
        with patch.object(store.index, "index_entry", side_effect=captured.append):
            result = store.reindex_knowledge_base(domain="d")

        assert result["errors"] == []
        assert len(captured) == 1
        assert captured[0].quality_gate_status == {}
