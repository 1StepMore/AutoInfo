"""#1063: render timeouts are classified, never abort the matrix.

Hermetic: no real render, no network.  ``subprocess.run`` and the generator
route are monkeypatched, and every filesystem write lands under ``tmp_path``.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from autoinfo.output.video import VideoRenderTimeout, render_hyperframes

# scripts/ is not a package — load it via sys.path like the script itself does.
_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(_SCRIPTS_DIR))

import capability_matrix as cm  # noqa: E402  (sys.path insert above)

_REAL_SPEC = Path(__file__).resolve().parents[1] / "docs" / "dev" / "specs" / "end-user-matrix.yaml"


# ---------------------------------------------------------------------------
# A) video.py: subprocess timeout becomes a typed, classifiable error
# ---------------------------------------------------------------------------


def test_render_timeout_raises_typed_error_with_budget_and_command(
    tmp_path: Path, monkeypatch: Any
) -> None:
    monkeypatch.setattr("autoinfo.output.video._find_binary", lambda name: "/usr/bin/bun")
    monkeypatch.setattr(
        "autoinfo.output.video.ensure_gsap_available", lambda project_dir: "vendor"
    )

    calls: list[list[str]] = []

    def _run(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        if len(calls) == 1:  # lint succeeds, render exhausts the budget
            return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")
        raise subprocess.TimeoutExpired(cmd, 1200)

    monkeypatch.setattr("autoinfo.output.video.subprocess.run", _run)

    with pytest.raises(VideoRenderTimeout) as excinfo:
        render_hyperframes(
            str(tmp_path), str(tmp_path / "out.mp4"), quality="draft", timeout=1200
        )

    message = str(excinfo.value)
    assert "1200" in message
    assert "hyperframes render" in message
    assert "quality=draft" in message
    assert len(calls) == 2


# ---------------------------------------------------------------------------
# B) capability_matrix.py: one cell's timeout is a conclusion, not a crash
# ---------------------------------------------------------------------------


def test_video_render_timeout_is_classified_as_blocked_render_timeout(
    tmp_path: Path, monkeypatch: Any
) -> None:
    def factory(ctx: Any) -> Any:
        def _boom(**kwargs: Any) -> Any:
            raise VideoRenderTimeout(
                "HyperFrames render timed out after 5s (quality=draft): "
                "bun x hyperframes render --output x.mp4 --quality draft"
            )

        return cm.GenerationCall(_boom, {}, False)

    monkeypatch.setitem(cm.ROUTES, "report", cm.Route(factory, needs_template=False))
    combo = cm.Combination(product="report", format="video", gated=False)

    row = cm.generate_cell(
        combo,
        domain="medical-research",
        topic="",
        artifact_root=tmp_path,
        force=False,
        keyed="keyed",
        llm_available=True,
    )

    assert row["reached"] == "blocked-render-timeout"
    assert "blocked-render-timeout" in cm.HONEST_BLOCKS
    assert "VideoRenderTimeout" in row["detail"]
    assert "timed out after 5" in row["detail"]


# ---------------------------------------------------------------------------
# C) per-cell top-level guard: an unforeseen exception never kills the batch
# ---------------------------------------------------------------------------


def test_unexpected_cell_exception_is_recorded_and_loop_continues(
    tmp_path: Path, monkeypatch: Any
) -> None:
    def _fake_generate(combo: Any, **kwargs: Any) -> dict[str, Any]:
        if combo.key == "report:video":
            raise RuntimeError("boom")
        row = cm._base_row(combo, kwargs["domain"], kwargs["keyed"])
        row.update({"reached": "L3", "l1": True, "l2": True, "l3": True})
        return row

    monkeypatch.setattr(cm, "generate_cell", _fake_generate)

    out_dir = tmp_path / "out"
    # main() returning at all is the contract: no exception escapes the batch.
    cm.main(
        [
            "--out",
            str(out_dir),
            "--spec",
            str(_REAL_SPEC),
            "--domains",
            "medical-research",
            "--only",
            "report:video",
            "--only",
            "digest:markdown",
            "--force",
        ]
    )

    rows = cm.load_matrix(out_dir / "matrix.json")
    assert len(rows) == 2
    by_key = {(row["product"], row["format"]): row for row in rows}
    failed = by_key[("report", "video")]
    assert failed["reached"] == "blocked-generation-error"
    assert "RuntimeError" in failed["detail"]
    assert "boom" in failed["detail"]
    assert by_key[("digest", "markdown")]["reached"] == "L3"


def test_every_cell_timing_out_still_exits_zero_with_a_full_matrix(
    tmp_path: Path, monkeypatch: Any
) -> None:
    def _always_timeout(combo: Any, **kwargs: Any) -> dict[str, Any]:
        raise VideoRenderTimeout(
            "HyperFrames render timed out after 5s (quality=draft): "
            "bun x hyperframes render --output x.mp4 --quality draft"
        )

    monkeypatch.setattr(cm, "generate_cell", _always_timeout)

    out_dir = tmp_path / "out"
    rc = cm.main(
        [
            "--out",
            str(out_dir),
            "--spec",
            str(_REAL_SPEC),
            "--domains",
            "medical-research",
            "--only",
            "report:video",
            "--only",
            "digest:markdown",
            "--force",
        ]
    )

    assert rc == 0
    rows = cm.load_matrix(out_dir / "matrix.json")
    assert len(rows) == 2
    assert {row["reached"] for row in rows} == {"blocked-render-timeout"}
    assert all("timed out after 5" in row["detail"] for row in rows)
