"""Tests for the B3 output freeze manifest (issue #1184)."""

from __future__ import annotations

from pathlib import Path

from autoinfo.output.freeze import (
    FROZEN_TEMPLATE_GENERATION,
    KEEP_RENDER_PACKAGING,
    L2_COMPARISON,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = REPO_ROOT / "src" / "autoinfo" / "output"
SPEC_DOC = REPO_ROOT / "docs" / "dev" / "specs" / "output-products.md"

EXPECTED_FROZEN = {
    "__init__.py",
    "report.py",
    "tutorial.py",
    "presentation.py",
    "localize.py",
    "seo.py",
    "grouping.py",
}


def test_frozen_and_kept_are_disjoint() -> None:
    assert set(FROZEN_TEMPLATE_GENERATION).isdisjoint(KEEP_RENDER_PACKAGING)


def test_frozen_manifest_covers_expected_modules() -> None:
    assert set(FROZEN_TEMPLATE_GENERATION) == EXPECTED_FROZEN


def test_every_listed_module_exists() -> None:
    for name in [*FROZEN_TEMPLATE_GENERATION, *KEEP_RENDER_PACKAGING]:
        assert (OUTPUT_DIR / name).is_file(), name


def test_frozen_modules_carry_marker() -> None:
    for name in FROZEN_TEMPLATE_GENERATION:
        if name == "__init__.py":
            continue
        source = (OUTPUT_DIR / name).read_text(encoding="utf-8")
        assert "FROZEN (B3" in source, name


def test_l2_comparison_records_no_go() -> None:
    assert L2_COMPARISON["verdict"] == "NO-GO"
    prompt_arm = L2_COMPARISON["prompt_arm"]
    template_arm = L2_COMPARISON["template_arm"]
    assert isinstance(prompt_arm, dict)
    assert isinstance(template_arm, dict)
    assert prompt_arm["seconds"] == 29.37
    assert prompt_arm["tokens"] == 6887
    assert template_arm["seconds"] == 17.59
    assert template_arm["tokens"] == 4991


def test_spec_doc_records_verdict() -> None:
    assert SPEC_DOC.is_file()
    text = SPEC_DOC.read_text(encoding="utf-8")
    assert "NO-GO" in text
    assert "不删模板" in text or "do not delete templates" in text
