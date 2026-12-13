"""Tests for the doctor CLI LLM hint (GitHub issue #110) and verdict (#1084)."""

import json
from typing import Any

import pytest
from typer.testing import CliRunner

from autoinfo.cli.doctor import _print_human
from autoinfo.cli.doctor import app as doctor_app

runner = CliRunner()


def _result_with_llm_unconfigured() -> dict[str, Any]:
    return {
        "python": {"status": "ok", "version": "3.11.0"},
        "config": {"status": "ok", "path": ".autoinfo/config.yaml"},
        "llm": {
            "status": "error",
            "provider": "openai",
            "model": "gpt-4",
            "key_configured": False,
        },
        "sources": [],
    }


def test_doctor_llm_hint_points_to_mcp_tool(capsys: pytest.CaptureFixture[str]) -> None:
    """The LLM-not-configured hint must mention the real configure_llm() MCP tool.

    Regression: doctor.py used to print "Agent: call configure_llm(...)" which
    is meaningless for CLI users (no `autoinfo configure_llm` command exists).
    """
    _print_human(_result_with_llm_unconfigured())
    out = capsys.readouterr().out
    assert "MCP tool configure_llm()" in out


def test_doctor_llm_hint_mentions_env_var(capsys: pytest.CaptureFixture[str]) -> None:
    """CLI users must be directed to the AUTOINFO_LLM_API_KEY env var."""
    _print_human(_result_with_llm_unconfigured())
    out = capsys.readouterr().out
    assert "AUTOINFO_LLM_API_KEY" in out


def test_doctor_llm_hint_keeps_docs_reference(capsys: pytest.CaptureFixture[str]) -> None:
    """The required-api-keys docs reference must remain."""
    _print_human(_result_with_llm_unconfigured())
    out = capsys.readouterr().out
    assert "docs/dev/required-api-keys.md" in out


def test_doctor_llm_hint_points_at_no_key_ladder(capsys: pytest.CaptureFixture[str]) -> None:
    """When nothing is configured, point at the machine-verifiable 3-step ladder (#980).

    The hint must name the agent_ready probe so a user with zero keys gets an
    actionable next step instead of only the key-setup instructions.
    """
    _print_human(_result_with_llm_unconfigured())
    out = capsys.readouterr().out
    assert "scripts/agent_ready.py --json" in out
    assert "3-step ladder" in out


# ---------------------------------------------------------------------------
# LLM fallback chain health (issue #290)
# ---------------------------------------------------------------------------


def _result_with_fallback_configured() -> dict[str, Any]:
    return {
        "python": {"status": "ok", "version": "3.11.0"},
        "config": {"status": "ok", "path": ".autoinfo/config.yaml"},
        "llm": {"status": "ok", "provider": "openai", "model": "deepseek-v4-flash"},
        "fallback_health": {
            "configured": True,
            "count": 1,
            "primary": {"provider": "openai", "model": "deepseek-v4-flash"},
            "entries": [
                {
                    "model": "mimo-v2.5",
                    "inherits_provider": True,
                    "inherits_key": True,
                    "key_status": "inherited_same_gateway",
                }
            ],
        },
        "sources": [],
    }


def test_doctor_prints_fallback_chain_count(capsys: pytest.CaptureFixture[str]) -> None:
    """A configured fallback chain must print its count and entries."""
    _print_human(_result_with_fallback_configured())
    out = capsys.readouterr().out
    assert "LLM fallback chain: 1 fallback(s)" in out
    assert "mimo-v2.5" in out


def test_doctor_prints_inheritance_flags(capsys: pytest.CaptureFixture[str]) -> None:
    """A same-gateway keyless fallback inherits provider and key."""
    _print_human(_result_with_fallback_configured())
    out = capsys.readouterr().out
    assert "inherits provider, key" in out


def test_doctor_marks_cross_endpoint_keyless_fallback(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A cross-endpoint keyless fallback must be shown as having no usable key."""
    result = _result_with_fallback_configured()
    result["fallback_health"]["entries"].append(
        {
            "model": "glm-4.7-flash",
            "inherits_provider": True,
            "inherits_key": False,
            "key_status": "cross_endpoint_no_key",
        }
    )
    _print_human(result)
    out = capsys.readouterr().out
    assert "glm-4.7-flash" in out
    assert "no usable key" in out
    assert "endpoint differs from the primary gateway" in out


def test_doctor_marks_same_gateway_without_primary_key(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A same-gateway fallback with no primary key also has no usable key."""
    result = _result_with_fallback_configured()
    result["fallback_health"]["entries"] = [
        {
            "model": "mimo-v2.5",
            "inherits_provider": True,
            "inherits_key": False,
            "key_status": "no_primary_key",
        }
    ]
    _print_human(result)
    out = capsys.readouterr().out
    assert "no usable key" in out
    assert "no primary key is configured" in out


def test_doctor_prints_primary_flags(capsys: pytest.CaptureFixture[str]) -> None:
    """The primary model's reasoning/json-mode flags must render."""
    result = _result_with_fallback_configured()
    result["fallback_health"]["primary"] = {
        "provider": "openai",
        "model": "deepseek-r1",
        "reasoning_model": True,
        "json_mode": False,
    }
    _print_human(result)
    out = capsys.readouterr().out
    assert "openai/deepseek-r1 [reasoning_model]" in out


def test_doctor_prints_fallback_not_configured_warning(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An unconfigured fallback chain must print the setup hint."""
    result = _result_with_llm_unconfigured()
    result["fallback_health"] = {"configured": False, "count": 0}
    _print_human(result)
    out = capsys.readouterr().out
    assert "LLM fallback chain: not configured" in out
    assert "add llm.fallback" in out


# ---------------------------------------------------------------------------
# Overall verdict + exit-code semantics (#1084)
# ---------------------------------------------------------------------------


def _healthy_result() -> dict[str, Any]:
    return {
        "python": {"status": "ok", "version": "3.11.0"},
        "config": {"status": "ok", "path": ".autoinfo/config.yaml", "errors": []},
        "llm": {
            "status": "ok",
            "provider": "openai",
            "model": "gpt-4",
            "key_configured": True,
        },
        "sources": [{"name": "s1", "status": "ok", "latency_ms": 1.0}],
    }


def _patch_run_doctor(monkeypatch: pytest.MonkeyPatch, result: dict[str, Any]) -> None:
    import autoinfo.doctor as doctor_module

    monkeypatch.setattr(doctor_module, "run_doctor", lambda **kwargs: result)


def test_doctor_verdict_ready_exits_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    """All green ⇒ one ready verdict line and rc=0."""
    _patch_run_doctor(monkeypatch, _healthy_result())

    result = runner.invoke(doctor_app, [])

    assert result.exit_code == 0
    assert result.stdout.rstrip().splitlines()[-1] == "doctor: ready"


def test_doctor_verdict_degraded_only_sources_exits_zero(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Failing source probes alone are degraded, not blocked ⇒ rc=0."""
    data = _healthy_result()
    data["sources"] = [
        {"name": "s1", "status": "ok", "latency_ms": 1.0},
        {"name": "s2", "status": "error", "latency_ms": 0.0, "detail": "reset"},
        {"name": "s3", "status": "error", "latency_ms": 0.0, "detail": "timeout"},
    ]
    _patch_run_doctor(monkeypatch, data)

    result = runner.invoke(doctor_app, [])

    assert result.exit_code == 0
    assert "doctor: degraded (2/3 sources unreachable)" in result.stdout


def test_doctor_verdict_degraded_strict_exits_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """--strict turns degraded into a CI failure (rc=1)."""
    data = _healthy_result()
    data["sources"] = [{"name": "s1", "status": "error", "latency_ms": 0.0}]
    _patch_run_doctor(monkeypatch, data)

    result = runner.invoke(doctor_app, ["--strict"])

    assert result.exit_code == 1
    assert "doctor: degraded (1/1 sources unreachable)" in result.stdout


def test_doctor_verdict_blocked_names_missing_config_and_llm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Missing config + key ⇒ blocked, rc=1, and the names are listed."""
    _patch_run_doctor(
        monkeypatch,
        {
            "python": {"status": "ok", "version": "3.11.0"},
            "config": {
                "status": "error",
                "path": None,
                "errors": ["No configuration file found"],
            },
            "llm": {
                "status": "error",
                "provider": "",
                "model": "",
                "key_configured": False,
            },
            "sources": [],
        },
    )

    result = runner.invoke(doctor_app, [])

    assert result.exit_code == 1
    assert "doctor: blocked (config, llm)" in result.stdout


def test_doctor_verdict_blocked_when_llm_probe_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A configured key that fails the live probe is still blocking (#968)."""
    data = _healthy_result()
    data["llm_probe"] = {
        "target": "primary",
        "model": "gpt-4",
        "ok": False,
        "status": "error",
        "error": "authentication failed",
        "latency_ms": 1.0,
    }
    data["fallback_probe"] = []
    _patch_run_doctor(monkeypatch, data)

    result = runner.invoke(doctor_app, ["--probe-llm"])

    assert result.exit_code == 1
    assert "doctor: blocked (llm)" in result.stdout


def test_doctor_json_carries_verdict_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """--json gains verdict/blocking/degraded without dropping existing keys."""
    data = _healthy_result()
    data["sources"] = [
        {"name": "s1", "status": "ok", "latency_ms": 1.0},
        {"name": "s2", "status": "error", "latency_ms": 0.0},
    ]
    _patch_run_doctor(monkeypatch, data)

    result = runner.invoke(doctor_app, ["--json"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["verdict"] == "degraded"
    assert payload["blocking"] == []
    assert payload["degraded"] == ["s2"]
    # Existing keys stay untouched.
    assert payload["python"]["status"] == "ok"
    assert payload["config"]["status"] == "ok"
    assert payload["llm"]["key_configured"] is True
    assert len(payload["sources"]) == 2
