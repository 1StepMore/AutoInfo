"""Regression tests for issue #1088.

``import-kb --format json`` raised ``TypeError: got multiple values for
keyword argument 'source_type'`` when a record carried ``source_type`` (the
field was passed both explicitly and through ``**extra``).  Rejected entries
were also counted in ``entries_failed`` without a matching ``errors[]``
entry, so callers only saw "1 failed" with no reason.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from autoinfo.importer import import_kb

_DOMAIN = "medical-research"


def _json_import(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    entries: list[dict[str, Any]],
) -> dict[str, Any]:
    monkeypatch.chdir(tmp_path)  # KBStore() writes to ./knowledge
    return import_kb(domain=_DOMAIN, format="json", data=json.dumps(entries))


def test_typed_import_with_source_type_succeeds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result = _json_import(
        tmp_path,
        monkeypatch,
        [
            {
                "title": "Typed import",
                "content": (
                    "Long enough content for the KB minimum-content guard: "
                    "this body is comfortably above fifty characters."
                ),
                "source_url": "https://example.com/typed",
                "source_type": "api",
            }
        ],
    )

    assert result["entries_imported"] == 1, result
    assert result["entries_failed"] == 0, result
    assert result["errors"] == []


def test_short_content_failure_is_reported_in_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result = _json_import(
        tmp_path,
        monkeypatch,
        [
            {
                "title": "Too short",
                "content": "too short",
                "source_url": "https://example.com/short",
            }
        ],
    )

    assert result["entries_failed"] == 1, result
    assert result["errors"], "a failed entry must explain why in errors[]"
    assert any("content too short" in error for error in result["errors"]), result
