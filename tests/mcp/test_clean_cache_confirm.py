"""Issue #1139: ``clean_cache(collections=True)`` is destructive and must
require ``confirm=true``, exactly like ``everything=True``.

The incident: a validation scenario's cleanup called
``clean_cache(collections=True, dry_run=False)`` and the handler rmtree'd the
operator's real ``collections/`` tree.  The scenario now removes only its own
files, and this contract test keeps the MCP surface from silently wiping a
project again.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from autoinfo.mcp.tools.misc import _handle_clean_cache


@pytest.fixture()
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A project cwd with cached collections for two domains."""
    monkeypatch.chdir(tmp_path)
    for domain in ("medical-research", "tech-ai-developer"):
        cache = tmp_path / "collections" / domain / "web" / "2026-01-01"
        cache.mkdir(parents=True)
        (cache / "item.json").write_text("{}", encoding="utf-8")
    return tmp_path


def _cached_files(project: Path) -> list[Path]:
    return sorted((project / "collections").rglob("*.json"))


def test_collections_without_confirm_is_refused(project: Path) -> None:
    result = _handle_clean_cache(collections=True)

    assert result["success"] is False
    assert result["error"]["code"] == "ConfirmationRequired"
    assert result["error"]["actionable"] is True
    assert len(_cached_files(project)) == 2, "refusal must not delete anything"


def test_collections_with_confirm_removes_cache(project: Path) -> None:
    result = _handle_clean_cache(collections=True, confirm=True)

    assert result["items_removed"] == 2
    assert _cached_files(project) == []


def test_collections_dry_run_without_confirm_is_allowed(project: Path) -> None:
    result = _handle_clean_cache(collections=True, dry_run=True)

    assert result["dry_run"] is True
    assert result["items_removed"] == 2
    assert len(_cached_files(project)) == 2, "dry_run must not delete anything"


def test_everything_without_confirm_still_refused(project: Path) -> None:
    result = _handle_clean_cache(everything=True)

    assert result["success"] is False
    assert result["error"]["code"] == "ConfirmationRequired"


def test_outputs_only_does_not_require_confirm(project: Path) -> None:
    outputs = project / "outputs" / "digest"
    outputs.mkdir(parents=True)
    (outputs / "digest.md").write_text("hello", encoding="utf-8")

    result = _handle_clean_cache(outputs=True)

    assert result["items_removed"] == 1
    assert not outputs.exists()
    assert len(_cached_files(project)) == 2, "unrelated collections stay untouched"
