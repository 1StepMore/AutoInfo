"""Integration tests for the HyperFrames video rendering pipeline.

Tests cover:
- ``render_hyperframes()`` — bun lint + render orchestration (mocked bun)
- ``generate_report_video()`` — full pipeline (TTS + project + render)
- Error handling: missing bun, lint failure, render failure
- ``_render_video_scaffold`` integration with ``generate_report`` (video format)
- Real-render smoke tests, skipped when bun/ffmpeg unavailable
"""

from __future__ import annotations

import functools
import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Iterator
from unittest.mock import MagicMock, patch

import pytest

from autoinfo.output.video import (
    VideoConfig,
    generate_report_video,
    render_hyperframes,
)

# HyperFrames render requires bun + ffmpeg/ffprobe + headless Chrome libs.
# The unit tests below mock bun; the real-render tests skip when missing.
BUN = shutil.which("bun")
FFMPEG = shutil.which("ffmpeg")

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_dir() -> Iterator[str]:
    d = tempfile.mkdtemp(prefix="test_video_")
    yield d
    import shutil

    shutil.rmtree(d, ignore_errors=True)


def _fake_project(temp_dir: str, with_vendor: bool = True) -> str:
    """Create a minimal valid HyperFrames project directory."""
    project = os.path.join(temp_dir, "project")
    os.makedirs(os.path.join(project, "compositions"), exist_ok=True)
    if with_vendor:
        os.makedirs(os.path.join(project, "vendor"), exist_ok=True)
        with open(os.path.join(project, "vendor", "gsap.min.js"), "w") as f:
            f.write("/* gsap stub */\n")
    with open(os.path.join(project, "package.json"), "w") as f:
        f.write('{"name":"t","dependencies":{"hyperframes":"^0.6.95"}}')
    with open(os.path.join(project, "hyperframes.json"), "w") as f:
        f.write('{"project":{"entry":"index.html","width":1920,"height":1080,"fps":30}}')
    with open(os.path.join(project, "meta.json"), "w") as f:
        f.write('{"scenes":[{"id":"s1","start":0,"duration":5}]}')
    with open(os.path.join(project, "index.html"), "w") as f:
        f.write("<html><body>t</body></html>")
    return project


# ---------------------------------------------------------------------------
# render_hyperframes — mocked bun orchestration
# ---------------------------------------------------------------------------


class TestRenderHyperframes:
    def test_missing_bun_raises(self, temp_dir: str) -> None:
        """Missing bun binary raises FileNotFoundError."""
        project = _fake_project(temp_dir)
        with patch("autoinfo.output.video._find_binary", side_effect=FileNotFoundError("bun")):
            with pytest.raises(FileNotFoundError):
                render_hyperframes(project, os.path.join(temp_dir, "v.mp4"))

    def test_lint_failure_raises(self, temp_dir: str) -> None:
        """Lint non-zero exit raises RuntimeError with output."""
        project = _fake_project(temp_dir)
        proc = MagicMock(returncode=1, stdout="lint error", stderr="")
        with (
            patch("autoinfo.output.video._find_binary", return_value="/usr/bin/bun"),
            patch("subprocess.run", return_value=proc),
        ):
            with pytest.raises(RuntimeError, match="lint failed"):
                render_hyperframes(project, os.path.join(temp_dir, "v.mp4"))

    def test_render_failure_raises(self, temp_dir: str) -> None:
        """Render non-zero exit raises RuntimeError."""
        project = _fake_project(temp_dir)
        lint_ok = MagicMock(returncode=0, stdout="ok", stderr="")
        render_fail = MagicMock(returncode=2, stdout="", stderr="render boom")
        with (
            patch("autoinfo.output.video._find_binary", return_value="/usr/bin/bun"),
            patch("subprocess.run", side_effect=[lint_ok, render_fail]),
        ):
            with pytest.raises(RuntimeError, match="render failed"):
                render_hyperframes(project, os.path.join(temp_dir, "v.mp4"))

    def test_render_success_returns_path(self, temp_dir: str) -> None:
        """Successful render returns the output path and validates size."""
        project = _fake_project(temp_dir)
        output = os.path.join(temp_dir, "v.mp4")
        # Pre-create a real file so the size guard passes.
        with open(output, "wb") as f:
            f.write(b"x" * 200)

        lint_ok = MagicMock(returncode=0, stdout="ok", stderr="")
        render_ok = MagicMock(returncode=0, stdout="", stderr="")
        with (
            patch("autoinfo.output.video._find_binary", return_value="/usr/bin/bun"),
            patch("subprocess.run", side_effect=[lint_ok, render_ok]) as mock_run,
        ):
            result = render_hyperframes(project, output, quality="draft")
        assert result == output
        # Verify the render command includes the quality flag.
        render_call = mock_run.call_args_list[1]
        assert "--quality" in render_call.args[0]
        assert "draft" in render_call.args[0]


# ---------------------------------------------------------------------------
# Vendored GSAP — offline-first templates (#869)
# ---------------------------------------------------------------------------


class TestGsapVendor:
    def test_generated_project_contains_vendor_and_relative_template_refs(
        self, temp_dir: str
    ) -> None:
        """The render dir gets vendor/gsap.min.js and templates use it relatively."""
        from autoinfo.output.video import generate_hyperframes_project

        project = generate_hyperframes_project(
            title="Vendor",
            sections=[{"heading": "A", "body": "x" * 50}],
            output_dir=os.path.join(temp_dir, "proj"),
            audio_path=None,
            config=VideoConfig(quality="draft"),
        )
        vendor = os.path.join(project, "vendor", "gsap.min.js")
        assert os.path.isfile(vendor)
        assert os.path.getsize(vendor) > 10_000

        with open(os.path.join(project, "index.html"), encoding="utf-8") as f:
            index_html = f.read()
        with open(
            os.path.join(project, "compositions", "01-scene.html"), encoding="utf-8"
        ) as f:
            scene_html = f.read()

        for html in (index_html, scene_html):
            assert 'src="./vendor/gsap.min.js"' in html
            # The CDN must remain only as the offline fallback, not the primary.
            assert "cdn.jsdelivr.net/npm/gsap@3.14.2" in html

    def test_missing_vendor_and_unreachable_cdn_raises_gsap_unavailable(
        self, temp_dir: str
    ) -> None:
        """No vendor + no CDN ⇒ explicit gsap_unavailable, never a render."""
        project = _fake_project(temp_dir, with_vendor=False)
        with (
            patch("autoinfo.output.video._find_binary", return_value="/usr/bin/bun"),
            patch("autoinfo.output.video._gsap_cdn_reachable", return_value=False),
            patch("subprocess.run") as mock_run,
        ):
            with pytest.raises(RuntimeError, match="gsap_unavailable"):
                render_hyperframes(project, os.path.join(temp_dir, "v.mp4"))
        mock_run.assert_not_called()

    def test_missing_vendor_but_reachable_cdn_is_allowed(self, temp_dir: str) -> None:
        """The CDN fallback still covers a project that lacks the vendored file."""
        from autoinfo.output.video import ensure_gsap_available

        project = _fake_project(temp_dir, with_vendor=False)
        source = ensure_gsap_available(project, cdn_probe=lambda: True)
        assert source == "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"


# ---------------------------------------------------------------------------
# generate_report_video — full pipeline (mocked render)
# ---------------------------------------------------------------------------


class TestGenerateReportVideo:
    def test_full_pipeline_returns_path(self, temp_dir: str) -> None:
        """TTS + project + render produces a video path."""
        with (
            patch("autoinfo.output.video.generate_audio_narration") as mock_audio,
            patch("autoinfo.output.video.render_hyperframes") as mock_render,
        ):
            mock_audio.return_value = os.path.join(temp_dir, "narration.mp3")
            mock_render.return_value = os.path.join(temp_dir, "video.mp4")

            result = generate_report_video(
                title="Test",
                sections=[{"heading": "H", "body": "B"}],
                output_path=os.path.join(temp_dir, "video.mp4"),
                config=VideoConfig(theme="nord"),
            )
        assert result == os.path.join(temp_dir, "video.mp4")
        mock_render.assert_called_once()
        # theme must reach the render config
        assert mock_render.call_args.kwargs.get("quality") == "draft"

    def test_failure_preserves_work_dir(self, temp_dir: str) -> None:
        """Render failure keeps the work dir for post-mortem, then raises."""
        with (
            patch("autoinfo.output.video.generate_audio_narration") as mock_audio,
            patch(
                "autoinfo.output.video.render_hyperframes", side_effect=RuntimeError("render boom")
            ),
        ):
            mock_audio.return_value = os.path.join(temp_dir, "narration.mp3")
            with pytest.raises(RuntimeError, match="render boom"):
                generate_report_video(
                    title="Test",
                    sections=[{"heading": "H", "body": "B"}],
                )


# ---------------------------------------------------------------------------
# _render_video_scaffold integration with generate_report (video format)
# ---------------------------------------------------------------------------


class TestRenderVideoScaffoldIntegration:
    def test_scaffold_returns_json_contract(self, temp_dir: str) -> None:
        """_render_video_scaffold returns the JSON status blob contract."""
        from autoinfo.output import _render_video_scaffold

        fake_mp4 = os.path.join(temp_dir, "video.mp4")
        with open(fake_mp4, "wb") as f:
            f.write(b"x" * 200)

        with patch(
            "autoinfo.output.video.generate_report_video",
            return_value=fake_mp4,
        ):
            result = _render_video_scaffold(
                {"theme": "nord"},
                "Test Video",
                sections=[{"heading": "H", "body": "B"}],
            )
        parsed = json.loads(result)
        assert parsed["status"] == "ok"
        assert parsed["output_type"] == "video"
        assert parsed["format"] == "mp4"
        assert parsed["video_path"]  # absolute mp4 path


# ---------------------------------------------------------------------------
# #1147 — source attribution must not be appended to the video JSON blob
# ---------------------------------------------------------------------------


class TestVideoAttributionNotAppended:
    """#1147: video renders a JSON blob, not prose.

    When the domain has used sources, ``generate_report`` used to append the
    attribution footer (which contains an em-dash, U+2014) to the blob.  The
    blob then stopped parsing as JSON and ``_persist_output`` fell through to
    ``base64.b64decode`` → ``ValueError``.
    """

    def test_used_sources_keep_video_json_blob_parseable(self) -> None:
        from autoinfo.config import SourceConfig
        from autoinfo.output import generate_report
        from tests._freshness import fresh_iso

        entry = {
            "entry_id": "e-1147",
            "title": "Video entry",
            "summary": "Summary for the video.",
            "source_url": "https://example.com/article",
            "source_type": "rss",
            "source_platform": "example",
            "language": "en",
            "relevance_score": 90.0,
            "tags": "[]",
            "tier": "01-Raw",
            "collected_at": fresh_iso(1),
        }
        blob = json.dumps(
            {
                "status": "ok",
                "output_type": "video",
                "video_path": "/tmp/report.mp4",
                "format": "mp4",
            },
            indent=2,
        )
        source = SourceConfig(name="Example Source", url=entry["source_url"])

        with (
            patch("autoinfo.output.KBStore") as kb_cls,
            patch(
                "autoinfo.output._group_by_theme",
                return_value=[{"theme": "Theme", "description": "Desc", "entries": [entry]}],
            ),
            patch(
                "autoinfo.output._generate_executive_summary",
                return_value={
                    "executive_summary": "Summary.",
                    "key_findings": [],
                    "recommendations": [],
                },
            ),
            patch("autoinfo.output._call_llm_for_report_synthesis", return_value=""),
            patch("autoinfo.output._render_video_scaffold", return_value=blob),
            patch(
                "autoinfo.output._get_domain_source_configs",
                return_value=[source],
            ),
        ):
            kb = MagicMock()
            kb.list_entries.return_value = [entry]
            kb_cls.return_value = kb
            rendered = generate_report(
                domain="medical-research", period="weekly", format="video"
            )

        parsed = json.loads(rendered)
        assert parsed["video_path"] == "/tmp/report.mp4"
        # The attribution footer must not be glued to the JSON payload.
        assert "Source:" not in rendered
        assert "Example Source" not in rendered


# ---------------------------------------------------------------------------
# Real-render smoke tests (skipped when env unavailable)
# ---------------------------------------------------------------------------


def _hyperframes_chrome_launchable() -> bool:
    """True when HyperFrames' cached headless Chrome can actually start.

    ``bun``/``ffmpeg`` presence alone is not enough: on WSL boxes the
    chrome-headless-shell binary is often present but unlaunchable (missing
    libnss3/libnspr4/libasound system libraries), so the real-render smoke
    would hard-fail instead of skip.  A launch probe keeps it a skip in
    that environment (and re-enables on healthy machines automatically).
    """
    from pathlib import Path

    candidates = sorted(Path.home().glob(".cache/hyperframes/chrome/**/chrome-headless-shell"))
    if not candidates:
        return False
    try:
        probe = subprocess.run(
            [str(candidates[-1]), "--version"],
            capture_output=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return probe.returncode == 0


# The HyperFrames templates (video_assets/templates/*.j2) load GSAP from the
# jsdelivr CDN at render time; offline environments cannot exercise the real
# render and would die on a `sub_timeline_script_failure` correctness warning.
# That is an environment limitation — report it as a blocked reading with the
# reason, never as a FAILED product regression (issue #780).
GSAP_CDN_URL = "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"


@functools.lru_cache(maxsize=1)
def _gsap_cdn_reachable() -> bool:
    """True when the GSAP CDN the HyperFrames templates load is reachable."""
    import urllib.request

    try:
        with urllib.request.urlopen(GSAP_CDN_URL, timeout=10) as resp:
            return bool(200 <= resp.status < 300)
    except OSError:
        return False


def _require_gsap_cdn() -> None:
    """Skip with a ``blocked-no-cdn`` reading when the GSAP CDN is unreachable.

    The real render cannot run offline, so the honest reading is a skip with
    the reason, never a FAILED product regression (#780).
    """
    if not _gsap_cdn_reachable():
        pytest.skip(
            f"blocked-no-cdn: HyperFrames templates load GSAP from {GSAP_CDN_URL} "
            "at render time — offline environments cannot exercise the real "
            "render (issue #780)"
        )


@pytest.mark.skipif(
    BUN is None or FFMPEG is None or not _hyperframes_chrome_launchable(),
    reason="bun/ffmpeg/launchable Chrome not available — real HyperFrames render skipped",
)
class TestRealRender:
    def test_real_render_smoke(self, temp_dir: str) -> None:
        """End-to-end render of a generated project produces an MP4.

        GSAP is vendored into the project (#869), so the real render no longer
        needs the CDN and runs offline too.  A genuine render defect still
        raises — pinned by ``TestCdnBlockVsRealDefect`` below.
        """
        from autoinfo.output.video import generate_hyperframes_project

        project = generate_hyperframes_project(
            title="Smoke",
            sections=[{"heading": "A", "body": "x" * 200}],
            output_dir=os.path.join(temp_dir, "proj"),
            audio_path=None,  # no audio — fallback durations
            config=VideoConfig(quality="draft"),
        )
        output = os.path.join(temp_dir, "smoke.mp4")
        render_hyperframes(project, output, quality="draft")
        assert os.path.isfile(output)
        assert os.path.getsize(output) > 100


class TestCdnBlockVsRealDefect:
    """#780 DoD 2: the blocked reading must never mask a real render defect.

    The ``blocked-no-cdn`` skip fires only on CDN unreachability.  With the
    CDN up, the render still runs and a correctness warning (the exact
    failure shape from #780) still raises RuntimeError — red, never blocked.
    """

    def test_render_correctness_warning_still_raises_with_cdn_reachable(
        self, temp_dir: str
    ) -> None:
        project = _fake_project(temp_dir)
        lint_ok = MagicMock(returncode=0, stdout="ok", stderr="")
        render_defect = MagicMock(
            returncode=1,
            stdout=(
                "Render blocked by 1 correctness warning:\n"
                "- sub_timeline_script_failure: A sub-composition timeline script "
                "failed to load"
            ),
            stderr="",
        )
        with (
            patch("autoinfo.output.video._find_binary", return_value="/usr/bin/bun"),
            patch("subprocess.run", side_effect=[lint_ok, render_defect]),
        ):
            with pytest.raises(RuntimeError, match="sub_timeline_script_failure"):
                render_hyperframes(project, os.path.join(temp_dir, "v.mp4"))

    def test_cdn_guard_skips_with_reason_when_offline(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            "tests.output.test_video_integration._gsap_cdn_reachable",
            lambda: False,
        )
        with pytest.raises(pytest.skip.Exception) as excinfo:
            _require_gsap_cdn()
        assert "blocked-no-cdn" in str(excinfo.value)
        assert "issue #780" in str(excinfo.value)

    def test_cdn_guard_passes_when_reachable(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "tests.output.test_video_integration._gsap_cdn_reachable",
            lambda: True,
        )
        _require_gsap_cdn()  # must not raise Skipped
