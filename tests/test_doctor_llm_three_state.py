"""Doctor LLM three-state verdict (issue #1008).

``llm.status`` used to be binary: ``ok`` (a key exists) or ``error`` (no key).
A key that exists but points at an unreachable endpoint looked exactly like a
missing key.  With ``--probe-llm`` a connection failure now reports the third
state ``unreachable`` while the no-key output stays byte-for-byte the same.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from autoinfo import config as config_module
from autoinfo import doctor as doctor_module
from autoinfo.cli.doctor import _print_human
from autoinfo.config import Config, LLMConfig
from autoinfo.doctor import doctor_verdict, run_doctor


def _patch_doctor(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    cfg: Config,
) -> None:
    cfg_path = tmp_path / "config.yaml"
    cfg_path.write_text("# synthetic test config\n", encoding="utf-8")
    monkeypatch.setattr(doctor_module, "get_config_path", lambda: cfg_path)
    monkeypatch.setattr(doctor_module, "load_config", lambda path: cfg)
    monkeypatch.setattr(doctor_module, "validate_config", lambda config: [])
    monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)


def _config(api_key: str = "secret-key") -> Config:
    return Config(
        llm=LLMConfig(
            provider="openai",
            model="deepseek-v4-flash",
            api_key=api_key,
            base_url="https://primary.example/v1",
        )
    )


# ---------------------------------------------------------------------------
# run_doctor states
# ---------------------------------------------------------------------------


def test_no_key_keeps_legacy_error_state(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _patch_doctor(monkeypatch, tmp_path, _config(api_key=""))

    result = run_doctor(probe_llm=False, probe_sources=False)

    assert result["llm"]["status"] == "error"
    assert result["llm"]["key_configured"] is False
    assert "probe_error" not in result["llm"]


def test_no_key_with_probe_is_not_reported_unreachable(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _patch_doctor(monkeypatch, tmp_path, _config(api_key=""))

    result = run_doctor(probe_llm=True, probe_sources=False)

    assert result["llm"]["status"] == "error"
    assert result["llm_probe"]["ok"] is False
    assert "no usable API key" in result["llm_probe"]["error"]


def test_key_present_but_connection_error_is_unreachable(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _patch_doctor(monkeypatch, tmp_path, _config())

    def fake_completion(**kwargs: Any) -> object:
        raise RuntimeError("Connection error")

    monkeypatch.setattr(config_module, "_probe_completion", fake_completion)

    result = run_doctor(probe_llm=True, probe_sources=False)

    assert result["llm"]["key_configured"] is True
    assert result["llm"]["status"] == "unreachable"
    assert result["llm_probe"]["ok"] is False
    assert "network error" in result["llm_probe"]["error"]
    assert result["llm"]["probe_error"] == result["llm_probe"]["error"]


def test_key_present_but_auth_failure_keeps_existing_state(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Only unreachable is the new state; a 401 stays the legacy ``ok`` +
    failed probe (the verdict already blocks on the probe)."""
    _patch_doctor(monkeypatch, tmp_path, _config())

    def fake_completion(**kwargs: Any) -> object:
        raise RuntimeError("Error code: 401 - invalid api key")

    monkeypatch.setattr(config_module, "_probe_completion", fake_completion)

    result = run_doctor(probe_llm=True, probe_sources=False)

    assert result["llm"]["status"] == "ok"
    assert result["llm_probe"]["ok"] is False
    assert "authentication failed" in result["llm_probe"]["error"]


# ---------------------------------------------------------------------------
# CLI rendering + verdict
# ---------------------------------------------------------------------------


def test_cli_renders_unreachable_without_no_key_hint(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _print_human(
        {
            "python": {"status": "ok", "version": "3.11.0"},
            "config": {"status": "ok", "path": ".autoinfo/config.yaml"},
            "llm": {
                "status": "unreachable",
                "provider": "openai",
                "model": "deepseek-v4-flash",
                "key_configured": True,
                "probe_error": "network error — could not reach the endpoint",
            },
            "sources": [],
        }
    )

    out = capsys.readouterr().out
    assert "endpoint unreachable" in out
    assert "AUTOINFO_FAKE_LLM=1" in out
    assert "no API key configured" not in out


def test_verdict_blocks_unreachable() -> None:
    verdict = doctor_verdict(
        {
            "python": {"status": "ok"},
            "config": {"status": "ok"},
            "llm": {"status": "unreachable"},
            "sources": [],
        }
    )

    assert verdict["verdict"] == "blocked"
    assert verdict["blocking"] == ["llm"]
