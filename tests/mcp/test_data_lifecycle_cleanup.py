"""Issue #1139: ``data-lifecycle-e2e`` cleanup must delete only the
collection files that scenario itself created.

The cleanup command is executed exactly as the scenario engine would run it
(a ``python3 -c`` CLI step in the project cwd), against a temp project with two
scenario domains plus an unrelated domain.  Pre-existing files, the unrelated
domain, and the pre-existing ``_runs.json`` log must survive byte-for-byte.
"""

from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path

from autoinfo.mcp.validation import load_scenarios

SCENARIO_NAME = "data-lifecycle-e2e"


def _scenario_command(part: str) -> str:
    scenario = next(s for s in load_scenarios() if s["name"] == SCENARIO_NAME)
    if part == "snapshot":
        step = next(s for s in scenario["steps"] if "snapshot" in s["name"])
    else:
        step = next(s for s in scenario["cleanup_steps"] if part in s["name"])
    return step["command"]


def _python_code(command: str) -> str:
    parts = shlex.split(command, posix=True)
    assert parts[0] in {"python3", "python"}, parts
    assert parts[1] == "-c", parts
    return parts[2]


def _run(command: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-c", _python_code(command)],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
    )


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _project(tmp_path: Path) -> dict[str, Path]:
    """Two scenario domains + one unrelated domain, each with cached data."""
    paths = {
        "med": _write(tmp_path / "collections/medical-research/web/2026-01-01/keep-med.json", "med"),
        "tech": _write(
            tmp_path / "collections/tech-ai-developer/web/2026-01-01/keep-tech.json", "tech"
        ),
        "other": _write(tmp_path / "collections/other-domain/web/2026-01-01/keep-other.json", "other"),
        "runs": _write(
            tmp_path / "collections/medical-research/web/_runs.json",
            json.dumps([{"collection_id": "pre-existing"}]),
        ),
    }
    return paths


def test_cleanup_removes_only_files_created_after_snapshot(tmp_path: Path) -> None:
    paths = _project(tmp_path)

    snap = _run(_scenario_command("snapshot"), tmp_path)
    assert snap.returncode == 0, snap.stderr
    assert "SNAPSHOT" in snap.stdout

    # Simulate what the scenario's collection / processing steps write.
    new_med = _write(tmp_path / "collections/medical-research/web/2026-12-18/new-med.json", "{}")
    new_tech = _write(
        tmp_path / "collections/tech-ai-developer/arxiv/2026-12-18/new-tech.json", "{}"
    )
    new_failed = _write(tmp_path / "collections/medical-research/_failed/new-failed.json", "{}")
    new_other = _write(
        tmp_path / "collections/other-domain/web/2026-12-18/new-other.json", "{}"
    )
    with open(paths["runs"], "a", encoding="utf-8") as fh:
        fh.write("appended-by-scenario")

    result = _run(_scenario_command("remove"), tmp_path)

    assert result.returncode == 0, result.stderr
    assert "CLEANED" in result.stdout
    assert not new_med.exists()
    assert not new_tech.exists()
    assert not new_failed.exists()
    assert not (tmp_path / "collections/medical-research/_failed").exists()
    assert not (tmp_path / "collections/medical-research/web/2026-12-18").exists()
    # Pre-existing data is untouched.
    for key in ("med", "tech", "other"):
        assert paths[key].read_text(encoding="utf-8") == key
    # An unrelated domain written after the snapshot is never considered.
    assert new_other.exists()
    # The pre-existing run log is restored, not deleted or left appended.
    assert json.loads(paths["runs"].read_text(encoding="utf-8")) == [
        {"collection_id": "pre-existing"}
    ]
    assert not (tmp_path / "validation-runs/data-lifecycle-e2e-collections-before.json").exists()


def test_cleanup_without_snapshot_refuses_to_delete(tmp_path: Path) -> None:
    keep = _write(tmp_path / "collections/medical-research/web/2026-01-01/keep.json", "keep")

    result = _run(_scenario_command("remove"), tmp_path)

    assert result.returncode == 0, result.stderr
    assert "NO_SNAPSHOT" in result.stdout
    assert keep.read_text(encoding="utf-8") == "keep"
