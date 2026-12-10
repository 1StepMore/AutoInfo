"""Tests for ``autoinfo validate-restore`` (AutoInfo#1060).

Every test builds a throwaway project + SQLite database under ``tmp_path``;
the real KB is never touched.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

# Importing the output stack pulls in LiteLLM; keep its model-cost lookup local.
os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")

from autoinfo.cli import app  # noqa: E402
from autoinfo.cli import validate_restore as validate_restore_module  # noqa: E402
from autoinfo.kb import KBStore  # noqa: E402


def _write_config(root: Path) -> None:
    config_dir = root / ".autoinfo"
    config_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / "config.yaml").write_text(
        """
project:
  name: Validate Restore Test
  created_at: "2026-01-01"
llm:
  provider: openrouter
  model: deepseek/deepseek-chat
  api_key: test-key
domains:
  - name: medical-research
    active: true
    sources:
      - name: example
        type: rss
        url: https://example.test/feed
        quality_tier: 1
    topics: []
""".strip()
        + "\n",
        encoding="utf-8",
    )


def _make_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, KBStore]:
    _write_config(tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path, KBStore(base_path=tmp_path / "knowledge")


def _insert_entry(
    store: KBStore,
    entry_id: str,
    tier: str,
    *,
    custom_fields: str = "{}",
) -> None:
    with store.index._connect() as conn:
        conn.execute(
            "INSERT INTO entries "
            "(entry_id, title, domain, tier, source_url, source_type, "
            " source_platform, collected_at, summary, custom_fields) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                entry_id,
                f"Entry {entry_id}",
                "medical-research",
                tier,
                f"https://example.test/{entry_id}",
                "web",
                "web",
                "2026-01-01T00:00:00Z",
                f"Summary for {entry_id}",
                custom_fields,
            ),
        )


def _invoke(tmp_path: Path, *extra: str) -> Any:
    runner = CliRunner()
    return runner.invoke(
        app,
        [
            "validate-restore",
            "--db",
            str(tmp_path / "autoinfo.db"),
            "--domain",
            "medical-research",
            "--json",
            *extra,
        ],
    )


def _payload(result: Any) -> dict[str, Any]:
    return json.loads(result.stdout)


def test_healthy_database_all_five_steps_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, _ = _make_project(tmp_path, monkeypatch)

    result = _invoke(project)

    assert result.exit_code == 0, result.stdout
    payload = _payload(result)
    assert payload["status"] == "pass"
    assert [step["step"] for step in payload["steps"]] == [1, 2, 3, 4, 5]
    assert all(step["status"] == "pass" for step in payload["steps"])


def test_orphan_draft_fails_step_three_and_other_steps_still_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, store = _make_project(tmp_path, monkeypatch)
    _insert_entry(store, "raw-1", "01-Raw")
    _insert_entry(
        store,
        "draft-orphan",
        "02-Draft",
        custom_fields=json.dumps({"source_raw_ids": "missing-raw"}),
    )

    result = _invoke(project)

    assert result.exit_code == 2, result.stdout
    payload = _payload(result)
    assert payload["status"] == "fail"
    assert len(payload["steps"]) == 5
    by_number = {step["step"]: step for step in payload["steps"]}
    assert by_number[3]["status"] == "fail"
    assert "orphan" in by_number[3]["detail"].lower()
    # The remaining steps were still executed after the failure.
    assert by_number[4]["status"] in {"pass", "fail"}
    assert by_number[5]["status"] in {"pass", "fail"}


def test_json_shape_has_all_required_fields(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, _ = _make_project(tmp_path, monkeypatch)

    payload = _payload(_invoke(project))

    assert set(payload) == {"status", "steps"}
    assert len(payload["steps"]) == 5
    for step in payload["steps"]:
        assert set(step) == {"step", "name", "status", "detail"}
        assert isinstance(step["step"], int)
        assert isinstance(step["name"], str)
        assert step["status"] in {"pass", "fail", "skip"}
        assert isinstance(step["detail"], str)


def test_step_exception_is_contained_and_later_steps_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, _ = _make_project(tmp_path, monkeypatch)

    def _boom(*args: Any, **kwargs: Any) -> tuple[str, str]:
        raise RuntimeError("synthetic step failure")

    monkeypatch.setattr(validate_restore_module, "_step_kb_counts", _boom)

    result = _invoke(project)

    assert result.exit_code == 2, result.stdout
    payload = _payload(result)
    assert len(payload["steps"]) == 5
    by_number = {step["step"]: step for step in payload["steps"]}
    assert by_number[2]["status"] == "fail"
    assert "synthetic step failure" in by_number[2]["detail"]
    # Later steps still produced results (the runner never aborted).
    assert by_number[3]["status"] in {"pass", "fail"}
    assert by_number[4]["status"] in {"pass", "fail"}
    assert by_number[5]["status"] in {"pass", "fail"}
