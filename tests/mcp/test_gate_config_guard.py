"""Issue #1020 — set_gate_config hard-gate guard and audit trail.

The MCP tool must not let a single call silently turn a hard gate (G0/G4)
from a blocking action into a non-blocking one.  Downgrades need an explicit
``allow_hard_downgrade`` plus a substantive ``reason``; every attempt — denied
or allowed — is appended to ``.autoinfo/audit/gate_config.jsonl`` and an
unwritable audit log fails closed (the config is not written).
"""

from __future__ import annotations

import builtins
import json
import stat
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
import yaml

from autoinfo.config import load_config
from autoinfo.mcp.server import _handle_set_gate_config

# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------


def _make_config_yaml(project_dir: Path) -> Path:
    """Write a config with a hard G4 (block/retries=3) and a soft G3."""
    config: dict[str, Any] = {
        "project": {"name": "Test Project", "created_at": "2026-07-01"},
        "llm": {
            "provider": "openrouter",
            "model": "deepseek/deepseek-chat",
            "api_key": "test-key",
        },
        "domains": [
            {
                "name": "medical-research",
                "active": True,
                "sources": [
                    {
                        "name": "pubmed",
                        "type": "api",
                        "url": "https://example.com/api",
                        "quality_tier": 1,
                    }
                ],
                "topics": [],
                "quality_gates": {
                    "G3": {"category": "soft", "retries": 2, "action": "archive", "threshold": 30},
                    "G4": {"category": "hard", "retries": 3, "action": "block"},
                },
            }
        ],
    }
    config_dir = project_dir / ".autoinfo"
    config_dir.mkdir(parents=True, exist_ok=True)
    path = config_dir / "config.yaml"
    with open(path, "w", encoding="utf-8") as fh:
        yaml.dump(config, fh, default_flow_style=False)
    return path


@pytest.fixture
def project_dir(tmp_path: Path):
    """Patch ``Path.cwd`` to a temp project containing config.yaml."""
    _make_config_yaml(tmp_path)
    with patch("pathlib.Path.cwd", return_value=tmp_path):
        yield tmp_path


def _read_disk_gate(project_dir: Path, gate: str) -> dict[str, Any]:
    """Read the gate directly from disk, bypassing the MCP handler."""
    with open(project_dir / ".autoinfo" / "config.yaml", encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    return raw["domains"][0]["quality_gates"][gate]


def _audit_lines(project_dir: Path) -> list[dict[str, Any]]:
    path = project_dir / ".autoinfo" / "audit" / "gate_config.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


# ---------------------------------------------------------------------------
# 1. Hard-gate downgrade is denied without explicit approval
# ---------------------------------------------------------------------------


def test_hard_downgrade_without_approval_is_denied(project_dir: Path) -> None:
    result = _handle_set_gate_config(
        domain="medical-research",
        gate="G4",
        config={"action": "flag", "retries": 3},
    )

    assert result["success"] is False
    assert result["error"]["code"] == "ConfirmationRequired"

    # Disk config is untouched.
    gate_on_disk = _read_disk_gate(project_dir, "G4")
    assert gate_on_disk["action"] == "block"
    assert gate_on_disk["retries"] == 3

    # The refusal itself is audited.
    lines = _audit_lines(project_dir)
    assert len(lines) == 1
    assert lines[0]["allowed"] is False
    assert lines[0]["denied_because"]


# ---------------------------------------------------------------------------
# 2. Explicit approval applies the change and records before/after
# ---------------------------------------------------------------------------


def test_hard_downgrade_with_approval_is_applied_and_audited(project_dir: Path) -> None:
    reason = "Emergency maintenance window approved by director"
    result = _handle_set_gate_config(
        domain="medical-research",
        gate="G4",
        config={"action": "flag", "retries": 3},
        allow_hard_downgrade=True,
        reason=reason,
    )

    assert "error" not in result, result
    assert result["updated"] is True
    assert result["config"]["action"] == "flag"

    cfg = load_config(project_dir / ".autoinfo" / "config.yaml")
    assert cfg.domains[0].quality_gates["G4-SummaryFactual"].action == "flag"

    lines = _audit_lines(project_dir)
    assert len(lines) == 1
    record = lines[0]
    assert record["actor"] == "mcp"
    assert record["gate"] == "G4"
    assert record["allowed"] is True
    assert record["reason"] == reason
    assert record["denied_because"] is None
    assert record["before"]["action"] == "block"
    assert record["after"]["action"] == "flag"
    assert record["ts"]

    audit_dir = project_dir / ".autoinfo" / "audit"
    audit_file = audit_dir / "gate_config.jsonl"
    assert stat.S_IMODE(audit_dir.stat().st_mode) == 0o700
    assert stat.S_IMODE(audit_file.stat().st_mode) == 0o600


# ---------------------------------------------------------------------------
# 3. Soft-gate changes need no approval but are still audited
# ---------------------------------------------------------------------------


def test_soft_gate_change_needs_no_approval_but_is_audited(project_dir: Path) -> None:
    result = _handle_set_gate_config(
        domain="medical-research",
        gate="G3",
        config={"action": "flag", "retries": 2, "category": "soft"},
    )

    assert "error" not in result, result
    assert result["config"]["action"] == "flag"

    lines = _audit_lines(project_dir)
    assert len(lines) == 1
    assert lines[0]["allowed"] is True
    assert lines[0]["reason"] is None
    assert lines[0]["before"]["action"] == "archive"
    assert lines[0]["after"]["action"] == "flag"


# ---------------------------------------------------------------------------
# 4. Unwritable audit log fails closed
# ---------------------------------------------------------------------------


def test_audit_write_failure_blocks_the_change(project_dir: Path) -> None:
    real_open = builtins.open

    def _deny_audit_open(file: Any, *args: Any, **kwargs: Any):
        if str(file).endswith("gate_config.jsonl"):
            raise PermissionError("audit directory is read-only")
        return real_open(file, *args, **kwargs)

    with patch("builtins.open", side_effect=_deny_audit_open):
        result = _handle_set_gate_config(
            domain="medical-research",
            gate="G4",
            config={"action": "flag", "retries": 3},
            allow_hard_downgrade=True,
            reason="Emergency maintenance window approved by director",
        )

    assert result["success"] is False
    assert "audit" in result["error"]["message"].lower()

    gate_on_disk = _read_disk_gate(project_dir, "G4")
    assert gate_on_disk["action"] == "block"
    assert gate_on_disk["retries"] == 3
