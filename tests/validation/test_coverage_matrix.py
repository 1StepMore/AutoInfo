# mypy: ignore-errors
"""End-user coverage matrix tests (E8, issue #131).

Exercises the real ``scripts/coverage_matrix.py`` (same importlib pattern as
the sibling E3/E7 tests) so the tests cover the script's own logic:

1. ``classify_cell`` — the four-way cell classification, including the Oracle
   R8 critical rule: a required empty cell of an LLM-gated product is
   ``未配置unconfigured`` when the LLM is unavailable — NEVER ``空gap``.
2. ``scan_evidence`` — outputs/** persisted artifacts + validation_delivery
   ``manifest.json`` (bare and inside zips), with ``quality == FAIL`` entries
   excluded.
3. ``render_report`` — valid markdown with legend + COVERAGE_GAP summary.
4. End-to-end CLI run (exit 0 with gaps, exit 2 on missing spec/evidence).
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "docs" / "dev" / "specs" / "end-user-matrix.yaml"
SCRIPT = ROOT / "scripts" / "coverage_matrix.py"

_SPEC_IMPORT = importlib.util.spec_from_file_location("coverage_matrix", SCRIPT)
assert _SPEC_IMPORT is not None and _SPEC_IMPORT.loader is not None
cm = importlib.util.module_from_spec(_SPEC_IMPORT)
_SPEC_IMPORT.loader.exec_module(cm)


@pytest.fixture(scope="module")
def spec() -> dict:
    return yaml.safe_load(SPEC.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def demo_domain_sources(spec: dict) -> dict[str, set[str]]:
    """Map every domain referenced by ``required_sources`` to its configured
    source names, parsed from the demo domain ``sources.yaml`` files
    (``src/autoinfo/data/domains/<domain>/sources.yaml``)."""
    domains = sorted({r["domain"] for r in spec.get("required_sources", [])})
    return {d: set(_demo_domain_source_names(d)) for d in domains}


EMPTY_PRODUCED: frozenset = frozenset()


# ---------------------------------------------------------------------------
# classify_cell — four-way classification + the Oracle R8 critical rule
# ---------------------------------------------------------------------------


def test_required_produced_is_produced(spec):
    cell = {"domain": "medical-research", "product": "digest", "format": "json"}
    produced = {("medical-research", "digest", "json")}
    assert cm.classify_cell(cell, produced, llm_available=True, spec=spec) == cm.PRODUCED


def test_required_not_produced_llm_available_is_gap(spec):
    cell = {"domain": "medical-research", "product": "digest", "format": "json"}
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=True, spec=spec) == cm.GAP


def test_required_not_produced_no_llm_is_gap_for_non_gated_product(spec):
    """digest is NOT llm_gated — without evidence it is a real 空gap even
    with no LLM key (absence is a product gap, not a config obligation)."""
    cell = {"domain": "medical-research", "product": "digest", "format": "json"}
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=False, spec=spec) == cm.GAP


def test_required_llm_gated_not_produced_no_llm_is_unconfigured(spec):
    """Oracle R8 CRITICAL: required empty cell of an LLM-gated product with
    the LLM unavailable is 未配置unconfigured — NEVER 空gap."""
    cell = {"domain": "medical-research", "product": "tutorial", "format": "markdown"}
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=False, spec=spec) == cm.UNCONFIGURED
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=False, spec=spec) != cm.GAP


def test_required_llm_gated_not_produced_llm_available_is_gap(spec):
    """Same cell flips to 空gap once the LLM IS configured."""
    cell = {"domain": "tech-ai-developer", "product": "presentation", "format": "markdown"}
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=True, spec=spec) == cm.GAP
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=False, spec=spec) == cm.UNCONFIGURED


def test_non_required_produced_is_produced(spec):
    cell = {"domain": "gaming", "product": "magazine-digest", "format": "epub"}
    produced = {("gaming", "magazine-digest", "epub")}
    assert cm.classify_cell(cell, produced, llm_available=False, spec=spec) == cm.PRODUCED


def test_non_required_no_evidence_is_not_applicable(spec):
    cell = {"domain": "retail", "product": "column", "format": "audio"}
    result = cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=True, spec=spec)
    assert result == cm.NOT_APPLICABLE


def test_classify_cell_accepts_tuple_form(spec):
    # not-implemented cell → NOT_APPLICABLE (capability boundary, not a gap)
    assert (
        cm.classify_cell(
            ("medical-research", "tutorial", "html"), EMPTY_PRODUCED, llm_available=True, spec=spec
        )
        == cm.NOT_APPLICABLE
    )


def test_capability_boundary_required_cell_is_not_applicable(spec):
    """A required cell annotated capability: not-implemented is a deliberate
    capability boundary — it must render 不适用not-applicable, NEVER 空gap or
    未配置unconfigured, whether or not the LLM is available."""
    cell = {"domain": "medical-research", "product": "tutorial", "format": "html"}
    assert ("medical-research", "tutorial", "html") in cm.not_implemented_cells_set(spec)
    assert (
        cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=True, spec=spec) == cm.NOT_APPLICABLE
    )
    assert (
        cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=False, spec=spec) == cm.NOT_APPLICABLE
    )
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=True, spec=spec) != cm.GAP
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=False, spec=spec) != cm.UNCONFIGURED


def test_capability_boundary_with_evidence_is_produced(spec):
    """Evidence trumps the capability annotation: a not-implemented cell that
    somehow has produced artifacts still renders 有produced."""
    cell = {"domain": "medical-research", "product": "tutorial", "format": "html"}
    produced = {("medical-research", "tutorial", "html")}
    assert cm.classify_cell(cell, produced, llm_available=True, spec=spec) == cm.PRODUCED


def test_implemented_required_cell_without_evidence_is_still_gap(spec):
    """capability: implemented required cells stay real gaps when empty —
    the annotation must NOT blanket-exempt required cells from gap status."""
    cell = {"domain": "medical-research", "product": "tutorial", "format": "markdown"}
    assert ("medical-research", "tutorial", "markdown") not in cm.not_implemented_cells_set(spec)
    assert cm.classify_cell(cell, EMPTY_PRODUCED, llm_available=True, spec=spec) == cm.GAP


def test_required_cells_set_contains_all_required_cells(spec):
    """required_cells_set (gap-domain) is a superset of the implemented cells
    while not_implemented_cells_set holds only the capability boundaries."""
    required = cm.required_cells_set(spec)
    not_impl = cm.not_implemented_cells_set(spec)
    assert required
    assert not_impl
    assert not_impl <= required
    for c in spec["required_cells"]:
        triple = (c["domain"], c["product"], c["format"])
        if c["capability"] == "implemented":
            assert triple in required and triple not in not_impl
        else:
            assert triple in not_impl


# ---------------------------------------------------------------------------
# Spec file validity
# ---------------------------------------------------------------------------


def test_spec_parses_and_has_required_structure(spec):
    assert spec["version"] == 3
    assert len(spec["products"]) == 8
    assert len(spec["formats"]) == 8
    assert len(spec["domains"]) == 13


def test_spec_full_capability_dimensions_present(spec):
    """Full-capability revision (2026-08-07): source + KB-tier dimensions."""
    assert len(spec["source_platforms"]) == 29
    assert set(spec["kb_tiers"]) == {"01-Raw", "02-Draft", "03-Wiki"}
    assert len(spec["required_sources"]) == 78
    assert len(spec["required_kb_tiers"]) == 39
    # v3 (2026-08-12): C/E dimensions added from the report demand surface.
    assert len(spec["channels"]) == 14
    assert len(spec["capabilities"]) == 15


def test_spec_has_at_least_10_required_cells(spec):
    required = spec["required_cells"]
    assert len(required) >= 10
    for cell in required:
        assert set(cell) == {"domain", "product", "format", "capability"}
        assert cell["capability"] in {"implemented", "not-implemented"}
        assert cell["domain"] in spec["domains"]
        assert cell["product"] in spec["products"]
        assert cell["format"] in spec["formats"]


def test_spec_required_cells_cover_oracle_r8_shape(spec):
    """R8: digest/report json+html + tutorial/presentation markdown across
    medical-research and tech-ai-developer, plus one audio cell."""
    cells = {(c["domain"], c["product"], c["format"]) for c in spec["required_cells"]}
    for domain in ("medical-research", "tech-ai-developer"):
        for product in ("digest", "report"):
            for fmt in ("json", "html"):
                assert (domain, product, fmt) in cells
        for product in ("tutorial", "presentation"):
            assert (domain, product, "markdown") in cells
    assert ("medical-research", "digest", "audio") in cells


def test_spec_llm_gated_products_listed(spec):
    gated = set(spec["llm_gated_products"])
    assert {
        "premium-briefing",
        "column",
        "magazine-digest",
        "enterprise-briefing",
        "tutorial",
        "presentation",
    } <= gated
    assert "digest" not in gated and "report" not in gated


# ---------------------------------------------------------------------------
# Config-layer completeness — required_sources vs demo domain sources.yaml
# (issue #195): every ``required_sources`` entry must exist as a ``name:`` in
# the domain's demo sources.yaml, so a SOURCE_COVERAGE gap can only be a
# data-evidence gap (no live collection ran), never a config gap.
# ---------------------------------------------------------------------------


def _demo_domain_source_names(domain: str) -> list[str]:
    """Return the configured source ``name``s of a demo domain.

    Reads ``src/autoinfo/data/domains/<domain>/sources.yaml`` — the scaffold
    that ``init`` / ``add_domain`` copy into the project config. The file has
    a top-level ``sources:`` list; every item carries a ``name:`` key (some
    names are quoted YAML strings, e.g. the multi-byte-dash Substack entry).
    """
    path = ROOT / "src" / "autoinfo" / "data" / "domains" / domain / "sources.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return [s["name"] for s in raw.get("sources", []) if "name" in s]


def test_required_sources_all_configured_in_demo_domains(spec, demo_domain_sources):
    """Regression guard for issue #195: the config layer is complete.

    Pins the invariant that every ``required_sources`` entry has a matching
    ``name:`` in the domain's demo ``sources.yaml`` — a future config
    regression (renamed/removed source) fails CI here. With the config layer
    complete, the remaining SOURCE_COVERAGE gaps reported by the matrix are
    data-evidence gaps (no live collection ran for those platforms), not
    configuration gaps.
    """
    missing = [
        (r["domain"], r["source"])
        for r in spec.get("required_sources", [])
        if r["source"] not in demo_domain_sources.get(r["domain"], set())
    ]
    assert not missing, "required_sources entries with no demo sources.yaml match: " + ", ".join(
        f"{domain}/{source}" for domain, source in missing
    )


def test_required_kb_tier_domains_have_demo_configs(spec, demo_domain_sources):
    """KB-tier requirements only reference demo domains with configs — the
    KB_TIER_COVERAGE gaps (02-Draft awaiting processing runs) are data-evidence
    gaps, not missing domain configs."""
    for req in spec.get("required_kb_tiers", []):
        assert req["domain"] in demo_domain_sources


# ---------------------------------------------------------------------------
# Evidence scanning — outputs/** + validation_delivery manifests
# ---------------------------------------------------------------------------


def test_parse_persisted_path():
    assert cm.parse_persisted_path("outputs/medical-research/digest-json-20260806-120000.json") == (
        "medical-research",
        "digest",
        "json",
    )
    assert cm.parse_persisted_path(
        "outputs/tech-ai-developer/magazine-digest-markdown-20260806-120000.md"
    ) == ("tech-ai-developer", "magazine-digest", "markdown")
    assert cm.parse_persisted_path(
        "outputs/ai-commercial/digest-markdown-20260810-paygrade.md"
    ) == ("ai-commercial", "digest", "markdown")
    assert cm.parse_persisted_path("outputs/x/audio-20260806-120000.mp3") is None
    assert cm.parse_persisted_path("knowledge/medical-research/01-Raw/x.md") is None
    assert cm.parse_persisted_path("outputs/medical-research/README.md") is None


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        (
            "outputs/ai-demo/digest-audio-20260916.mp3",
            ("ai-demo", "digest", "audio"),
        ),
        (
            "outputs/ai-demo/digest-audiobook-20260916.zip",
            ("ai-demo", "digest", "audiobook"),
        ),
        (
            "outputs/ai-demo/digest-epub-20260916.epub",
            ("ai-demo", "digest", "epub"),
        ),
        (
            "outputs/ai-demo/report-agent-20260916.json",
            ("ai-demo", "report", "agent"),
        ),
        (
            "outputs/ai-demo/report-audiobook-20260916.zip",
            ("ai-demo", "report", "audiobook"),
        ),
        (
            "outputs/ai-demo/report-epub-20260916.epub",
            ("ai-demo", "report", "epub"),
        ),
        (
            "outputs/ai-demo/report-html-20260916.html",
            ("ai-demo", "report", "html"),
        ),
        (
            "outputs/ai-demo/report-json-20260916.json",
            ("ai-demo", "report", "json"),
        ),
        (
            "outputs/ai-demo/report-markdown-20260916.md",
            ("ai-demo", "report", "markdown"),
        ),
        (
            "outputs/ai-demo/report-video-20260916.mp4",
            ("ai-demo", "report", "video"),
        ),
        (
            "outputs/medical-research/digest-audio-20260916.mp3",
            ("medical-research", "digest", "audio"),
        ),
        (
            "outputs/medical-research/digest-audiobook-20260916.zip",
            ("medical-research", "digest", "audiobook"),
        ),
        (
            "outputs/medical-research/digest-epub-20260916.epub",
            ("medical-research", "digest", "epub"),
        ),
        (
            "outputs/medical-research/report-agent-20260916.json",
            ("medical-research", "report", "agent"),
        ),
        (
            "outputs/medical-research/report-audiobook-20260916.zip",
            ("medical-research", "report", "audiobook"),
        ),
        (
            "outputs/medical-research/report-epub-20260916.epub",
            ("medical-research", "report", "epub"),
        ),
        (
            "outputs/medical-research/report-html-20260916.html",
            ("medical-research", "report", "html"),
        ),
        (
            "outputs/medical-research/report-json-20260916.json",
            ("medical-research", "report", "json"),
        ),
        (
            "outputs/medical-research/report-markdown-20260916.md",
            ("medical-research", "report", "markdown"),
        ),
        (
            "outputs/medical-research/report-video-20260916.mp4",
            ("medical-research", "report", "video"),
        ),
    ],
)
def test_parse_persisted_path_accepts_date_only_stamp(path: str, expected: tuple) -> None:
    """Date-only artifacts are real outputs, not malformed names.

    These 20 paths were measured on the tree: the scanner reported 52
    produced cells before the fix and 66 after (14 new distinct cells).
    """
    assert cm.parse_persisted_path(path) == expected


def _write_manifest(path: Path, entries: list[dict]) -> None:
    path.write_text(
        json.dumps({"files": entries, "rejected": []}),
        encoding="utf-8",
    )


def _manifest_entry(source: str, quality: str = "PASS") -> dict:
    return {
        "file": f"02-PROCESSED/{Path(source).name}",
        "kind": "PROCESSED",
        "source": source,
        "size": 10,
        "gates": {"D1": {"passed": quality == "PASS"}},
        "quality": quality,
    }


def test_scan_evidence_outputs_and_manifests(tmp_path):
    out = tmp_path / "outputs"
    (out / "medical-research").mkdir(parents=True)
    (out / "tech-ai-developer").mkdir(parents=True)
    (out / "medical-research" / "digest-json-20260806-120000.json").touch()
    (out / "medical-research" / "magazine-digest-markdown-20260806-120000.md").touch()
    (out / "medical-research" / "README.md").touch()  # not a persisted artifact
    (out / "tech-ai-developer" / "report-html-20260806-120000.html").touch()

    deliveries = tmp_path / "validation-deliveries" / "2026-08-06"
    deliveries.mkdir(parents=True)
    _write_manifest(
        deliveries / "manifest.json",
        [
            _manifest_entry("outputs/medical-research/digest-html-20260806-120000.html"),
            _manifest_entry(
                "outputs/medical-research/column-markdown-20260806-120000.md", quality="FAIL"
            ),  # rejected at delivery gates — excluded
        ],
    )
    with zipfile.ZipFile(deliveries / "validation-delivery-20260806-120000.zip", "w") as zf:
        zf.writestr(
            "manifest.json",
            json.dumps(
                {
                    "files": [
                        _manifest_entry(
                            "outputs/tech-ai-developer/report-json-20260806-120000.json"
                        )
                    ],
                    "rejected": [],
                }
            ),
        )

    produced = cm.scan_evidence(tmp_path)

    assert produced == {
        ("medical-research", "digest", "json"),
        ("medical-research", "magazine-digest", "markdown"),
        ("tech-ai-developer", "report", "html"),
        ("medical-research", "digest", "html"),
        ("tech-ai-developer", "report", "json"),
    }


def test_scan_evidence_missing_dir_returns_empty(tmp_path):
    assert cm.scan_evidence(tmp_path / "does-not-exist") == set()


def test_cells_from_manifest_skips_non_dict():
    """A manifest that is not a dict (e.g. a bare list from outputs/localized/)
    is skipped like an unparseable file — scan_evidence must not crash on it."""
    assert cm._cells_from_manifest([]) == set()
    assert cm._cells_from_manifest({"files": []}) == set()


# ---------------------------------------------------------------------------
# scan_source_evidence — regression coverage for collection-evidence
# semantics (real items vs run-records / failed dumps)
# ---------------------------------------------------------------------------


def _touch(src: Path) -> Path:
    src.parent.mkdir(parents=True, exist_ok=True)
    src.touch()
    return src


def _write_runs_for(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([{"status": "ok", "items_found": 3, "items_new": 3}]),
        encoding="utf-8",
    )


def test_scan_source_evidence_runs_json_is_not_evidence(
    tmp_path: Path,
) -> None:
    def _write_runs(path: Path, status: str = "error", items_found: int = 0) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps([{"status": status, "items_found": items_found, "items_new": 0}]),
            encoding="utf-8",
        )

    coll = tmp_path / "collections"
    _write_runs(coll / "medical-research" / "pubmed" / "_runs.json")
    _write_runs(coll / "general-news" / "wired" / "_runs.json", status="ok", items_found=3)

    assert cm.scan_source_evidence(tmp_path) == set()


def test_scan_source_evidence_nested_date_items_count(tmp_path: Path) -> None:
    coll = tmp_path / "collections"
    _touch(coll / "medical-research" / "pubmed" / "2026-08-08" / "42566234.json")
    _touch(coll / "medical-research" / "pubmed" / "2026-08-11" / "42559456.json")
    _touch(coll / "gaming" / "ign-rss" / "2026-08-13" / "abc123.json")
    _write_runs_for(coll / "gaming" / "ign-rss" / "_runs.json")

    assert cm.scan_source_evidence(tmp_path) == {
        ("medical-research", "pubmed"),
        ("gaming", "ign-rss"),
    }


def test_scan_source_evidence_failed_dir_not_a_source(tmp_path: Path) -> None:
    coll = tmp_path / "collections"
    _touch(coll / "medical-research" / "_failed" / "test-item-g4-retry.json")

    assert cm.scan_source_evidence(tmp_path) == set()


def test_scan_source_evidence_flat_items_still_count(tmp_path: Path) -> None:
    coll = tmp_path / "collections"
    _touch(coll / "b2b" / "producthunt" / "item1.json")
    _touch(coll / "b2b" / "producthunt" / "item2.json")
    _write_runs_for(coll / "b2b" / "producthunt" / "_runs.json")

    assert cm.scan_source_evidence(tmp_path) == {("b2b", "producthunt")}


# ---------------------------------------------------------------------------
# LLM availability detection
# ---------------------------------------------------------------------------


def test_detect_llm_available(tmp_path, monkeypatch):
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    cfg = tmp_path / "config.yaml"
    cfg.write_text("llm:\n  provider: openai\n  api_key: sk-test\n", encoding="utf-8")
    assert cm.detect_llm_available(cfg) is True

    cfg.write_text("llm:\n  provider: openai\n  api_key: ''\n", encoding="utf-8")
    assert cm.detect_llm_available(cfg) is False

    cfg.unlink()
    assert cm.detect_llm_available(cfg) is False


def test_detect_llm_available_env_fallback(tmp_path, monkeypatch):
    # Empty config key + set env var is keyed — same rule as the call path
    # (resolve_primary_api_key), which the detector must not drift from.
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    cfg = tmp_path / "config.yaml"
    cfg.write_text("llm:\n  provider: openai\n  api_key: ''\n", encoding="utf-8")
    assert cm.detect_llm_available(cfg) is False

    monkeypatch.setenv("AUTOINFO_LLM_API_KEY", "sk-test")
    assert cm.detect_llm_available(cfg) is True


def test_detect_llm_available_resolves_env_placeholder(tmp_path, monkeypatch):
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
    cfg = tmp_path / "config.yaml"
    cfg.write_text(
        "llm:\n  provider: openai\n  api_key: ${AUTOINFO_LLM_API_KEY}\n",
        encoding="utf-8",
    )
    assert cm.detect_llm_available(cfg) is False

    monkeypatch.setenv("AUTOINFO_LLM_API_KEY", "sk-test")
    assert cm.detect_llm_available(cfg) is True


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------


def test_render_report_valid_markdown_with_legend(spec):
    produced = {
        ("medical-research", "digest", "json"),
        ("medical-research", "digest", "html"),
    }
    report = cm.render_report(spec, produced, llm_available=False)

    assert report.startswith("# End-User Coverage Matrix (E8, issue #131)")
    assert "## Legend" in report
    for status in (cm.PRODUCED, cm.GAP, cm.NOT_APPLICABLE, cm.UNCONFIGURED):
        assert status in report
    assert "## Matrix (rows = products, columns = domains)" in report
    assert "## COVERAGE_GAP" in report
    assert "| digest | 有produced |" in report
    # required LLM-gated cells surface as 未配置 in the matrix with no LLM
    assert "| tutorial | 未配置unconfigured |" in report
    assert "| presentation | 未配置unconfigured |" in report
    # the empty required digest/report cells land in COVERAGE_GAP, not silence
    assert "| medical-research | digest | html |" not in report  # produced
    assert "| medical-research | report | json |" in report


def test_render_report_gap_summary_present_but_not_silent_when_no_gaps(spec):
    all_required = {(c["domain"], c["product"], c["format"]) for c in spec["required_cells"]}
    report = cm.render_report(spec, all_required, llm_available=True)
    assert "No required-empty gap cells" in report


# ---------------------------------------------------------------------------
# CLI behavior
# ---------------------------------------------------------------------------


def test_cli_exit_2_on_missing_spec():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--spec", "/nonexistent.yaml", "--evidence", str(ROOT)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 2


def test_cli_exit_2_on_missing_evidence(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--spec",
            str(SPEC),
            "--evidence",
            str(tmp_path / "missing-evidence"),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 2


def test_cli_end_to_end_writes_report(tmp_path):
    out = tmp_path / "outputs" / "medical-research"
    out.mkdir(parents=True)
    (out / "digest-json-20260806-120000.json").touch()

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--spec",
            str(SPEC),
            "--evidence",
            str(tmp_path),
            "--no-llm",
            "--output",
            str(tmp_path / "report"),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    report_path = tmp_path / "report" / "matrix-report.md"
    assert report_path.is_file()
    report = report_path.read_text(encoding="utf-8")
    assert "## Legend" in report
    assert "## COVERAGE_GAP" in report
    assert "有produced" in report
    assert "未配置unconfigured" in report
    # with --no-llm the empty tutorial/presentation cells must NOT be gaps
    assert "| tutorial | 空gap |" not in report


# ---------------------------------------------------------------------------
# Single-source 99-item view (T-A-05 / VT-01) — the hand-maintained doc is gone;
# the committed view is generated from the spec's `report_demand` block and a
# hand edit is detected as drift.
# ---------------------------------------------------------------------------

ENDUSER_DOC = ROOT / "docs" / "dev" / "enduser-coverage-matrix.md"


def test_report_demand_dimensions_and_total(spec):
    """The 99-item surface is the spec's authored source: 29+25+14+16+15."""
    stats = cm.report_demand_stats(spec)
    assert [d["items"] for d in stats["dimensions"]] == [29, 25, 14, 16, 15]
    assert stats["total"]["items"] == 99
    for key in ("code", "validation", "two_way", "uncovered"):
        assert stats["total"][key] == sum(d[key] for d in stats["dimensions"])
    # every count is a subset of the item rows (coverage can never exceed 99)
    assert stats["total"]["code"] <= stats["total"]["items"]
    assert stats["total"]["two_way"] <= stats["total"]["code"]


def test_enduser_coverage_doc_is_generated_from_spec(spec):
    """The committed view is byte-identical to the render from the spec."""
    assert ENDUSER_DOC.is_file(), f"missing generated view: {ENDUSER_DOC}"
    committed = ENDUSER_DOC.read_text(encoding="utf-8")
    generated = cm.render_enduser_coverage_view(spec)
    assert committed == generated
    assert committed.startswith("<!-- AUTO-GENERATED by scripts/coverage_matrix.py")


def test_enduser_coverage_view_renders_derived_totals(spec):
    """The totals in the view are the derived ones, never hand-written."""
    stats = cm.report_demand_stats(spec)
    total = stats["total"]
    view = cm.render_enduser_coverage_view(spec)
    assert (
        f"Code {cm._pct(total['code'], total['items'])} ({total['code']}/{total['items']})"
    ) in view
    assert f"| **总计** | **{total['items']}** | **{total['code']}** |" in view


def test_check_enduser_doc_detects_out_of_band_edit(tmp_path, spec):
    """A hand edit (spec unchanged) makes --check-enduser-doc exit non-zero."""
    doc = tmp_path / "enduser-coverage-matrix.md"
    doc.write_text(cm.render_enduser_coverage_view(spec), encoding="utf-8")
    assert cm.main(["--check-enduser-doc", str(doc), "--spec", str(SPEC)]) == 0

    total = cm.report_demand_stats(spec)["total"]
    current = f"Code {cm._pct(total['code'], total['items'])}"
    tampered = "Code 0%" if current != "Code 0%" else "Code 100%"
    doc.write_text(
        doc.read_text(encoding="utf-8").replace(current, tampered),
        encoding="utf-8",
    )
    assert cm.main(["--check-enduser-doc", str(doc), "--spec", str(SPEC)]) == 1


def test_check_enduser_doc_fails_when_spec_drifts(tmp_path, spec):
    """Editing the spec without re-rendering also fails the check."""
    doc = tmp_path / "enduser-coverage-matrix.md"
    doc.write_text(cm.render_enduser_coverage_view(spec), encoding="utf-8")
    drifted = yaml.safe_load(SPEC.read_text(encoding="utf-8"))
    drifted["report_demand"]["dimensions"][0]["items"][0]["cells"][-1] = "❌"
    drifted_spec = tmp_path / "drifted-spec.yaml"
    drifted_spec.write_text(yaml.safe_dump(drifted, allow_unicode=True), encoding="utf-8")
    assert cm.main(["--check-enduser-doc", str(doc), "--spec", str(drifted_spec)]) == 1
