"""#1069: ``autoinfo init`` must not overwrite an existing .autoinfo/config.yaml.

The 2026-12-12 nightly run found the config reduced to a 123-byte ``llm:``-only
file (21 domains lost).  ``init`` now refuses to write into an existing config
unless ``--force`` is passed explicitly; a residual config without domains is
still treated as "exists" (no automatic judgement).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from autoinfo.cli import app

# The shape of the residual file from the incident: llm section only, no domains.
RESIDUAL_LLM_ONLY = "llm:\n  provider: openai\n  model: deepseek-v4-flash\n"


def _write_config(tmp_path: Path, text: str) -> Path:
    cfg = tmp_path / ".autoinfo" / "config.yaml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text(text, encoding="utf-8")
    return cfg


def _text(result: object) -> str:
    """stdout + stderr (Click >=8.2 keeps them apart)."""
    return str(getattr(result, "output", "")) + str(getattr(result, "stderr", ""))


def _invoke(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *extra: str,
) -> object:
    monkeypatch.chdir(tmp_path)
    return CliRunner().invoke(
        app,
        ["init", "--demo", "medical-research", "--no-interactive", *extra],
    )


class TestInitConfigGuard:
    """An existing config is never touched without ``--force``."""

    def test_existing_config_is_refused_and_bytes_unchanged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        cfg = _write_config(tmp_path, RESIDUAL_LLM_ONLY)
        before = cfg.read_bytes()

        result = _invoke(tmp_path, monkeypatch)

        assert result.exit_code != 0
        text = _text(result)
        assert "already exists" in text
        assert "--force" in text
        assert cfg.read_bytes() == before, "refused init must not modify the config"

    def test_residual_llm_only_config_is_still_refused(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """No automatic "it looks empty, so overwrite" judgement (#1069)."""
        cfg = _write_config(tmp_path, RESIDUAL_LLM_ONLY)
        before = cfg.read_bytes()

        result = _invoke(tmp_path, monkeypatch)

        assert result.exit_code != 0
        assert "llm settings" in _text(result)
        assert cfg.read_bytes() == before

    def test_force_allows_write_and_keeps_existing_settings(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        cfg = _write_config(tmp_path, RESIDUAL_LLM_ONLY)

        result = _invoke(tmp_path, monkeypatch, "--force")

        assert result.exit_code == 0, _text(result)
        data = yaml.safe_load(cfg.read_text(encoding="utf-8"))
        assert [d["name"] for d in data["domains"]] == ["medical-research"]
        # Merge semantics: existing llm settings survive the forced write.
        assert data["llm"]["provider"] == "openai"
        assert cfg.read_text(encoding="utf-8") != RESIDUAL_LLM_ONLY

    def test_fresh_directory_still_initializes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Regression guard: first-time init must keep working unchanged."""
        result = _invoke(tmp_path, monkeypatch)

        assert result.exit_code == 0, _text(result)
        cfg = tmp_path / ".autoinfo" / "config.yaml"
        assert cfg.is_file()
        data = yaml.safe_load(cfg.read_text(encoding="utf-8"))
        assert [d["name"] for d in data["domains"]] == ["medical-research"]
        assert (tmp_path / "knowledge" / "01-Raw").is_dir()
