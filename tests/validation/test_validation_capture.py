"""Step-output capture tests (#1126 family A).

Covers the ``capture`` step field: regex capture from text output, JSON-path
capture from an mcp envelope, undefined-``{{var}}`` failure, ``{{domain}}`` +
``{{var}}`` coexistence in matrix runs, and the "only subsequent steps see the
value" invariant.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from autoinfo.mcp import validation as v


def _write(tmp_path: Path, name: str, scenario: dict[str, Any]) -> Path:
    p = tmp_path / f"{name}.yaml"
    p.write_text(yaml.safe_dump(scenario, sort_keys=False), encoding="utf-8")
    return p


def _base(name: str, steps: list[dict[str, Any]], **extra: Any) -> dict[str, Any]:
    s: dict[str, Any] = {
        "name": name,
        "description": "capture test",
        "category": "happy_path",
        "pyramid_layer": "component",
        "pipeline_stage": "A3",
        "user_level": "B2.4",
        "requires_env": [],
        "steps": steps,
    }
    s.update(extra)
    return s


@pytest.mark.asyncio
async def test_capture_re_success_from_cli_stdout(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "cap-re",
        _base(
            "cap-re",
            [
                {
                    "name": "seed",
                    "kind": "cli",
                    "command": "python3 -c \"print('SEED_RAW medical-research-2026-12-16-abcd1234 01-Raw')\"",
                    "capture": {"raw_id": r"re:SEED_RAW (\S+)"},
                    "expect": {"success": True, "exit_code": 0},
                },
                {
                    "name": "use",
                    "kind": "cli",
                    "command": "python3 -c \"print('GOT {{raw_id}}')\"",
                    "expect": {"success": True, "stdout_has": ["GOT medical-research-2026-12-16-abcd1234"]},
                },
            ],
        ),
    )
    result = await v.run_scenario("cap-re", dispatch=None, scenarios_dir=tmp_path)
    assert result["status"] == "passed", result


@pytest.mark.asyncio
async def test_capture_re_failure_reports_step_and_var(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "cap-re-fail",
        _base(
            "cap-re-fail",
            [
                {
                    "name": "seed",
                    "kind": "cli",
                    "command": "python3 -c \"print('NO_MATCH_HERE')\"",
                    "capture": {"raw_id": r"re:SEED_RAW (\S+)"},
                    "expect": {"success": True, "exit_code": 0},
                }
            ],
        ),
    )
    result = await v.run_scenario("cap-re-fail", dispatch=None, scenarios_dir=tmp_path)
    assert result["status"] == "failed"
    detail = result["steps"][0]["detail"]
    assert "capture 'raw_id' pattern not found" in detail
    assert "seed" in detail


@pytest.mark.asyncio
async def test_capture_json_success_from_mcp_envelope(tmp_path: Path) -> None:
    async def dispatch(name: str, args: dict[str, Any]) -> dict[str, Any]:
        assert name == "create_kb_draft"
        return {"success": True, "data": {"entry_id": "medical-research-draft-2026-12-16-deadbeef", "tier": "02-Draft"}}

    _write(
        tmp_path,
        "cap-json",
        _base(
            "cap-json",
            [
                {
                    "name": "create draft",
                    "tool": "create_kb_draft",
                    "arguments": {"raw_ids": ["medical-research-2026-12-16-aaa"], "title": "T"},
                    "capture": {"draft_id": "json:data.entry_id"},
                    "expect": {"success": True},
                },
                {
                    "name": "use draft id",
                    "kind": "cli",
                    "command": "python3 -c \"print('GOT {{draft_id}}')\"",
                    "expect": {"success": True, "stdout_has": ["medical-research-draft-2026-12-16-deadbeef"]},
                },
            ],
        ),
    )
    result = await v.run_scenario("cap-json", dispatch=dispatch, scenarios_dir=tmp_path)
    assert result["status"] == "passed", result


@pytest.mark.asyncio
async def test_capture_json_failure_reports_path(tmp_path: Path) -> None:
    async def dispatch(name: str, args: dict[str, Any]) -> dict[str, Any]:
        return {"success": True, "data": {"tier": "02-Draft"}}

    _write(
        tmp_path,
        "cap-json-fail",
        _base(
            "cap-json-fail",
            [
                {
                    "name": "create draft",
                    "tool": "create_kb_draft",
                    "arguments": {"raw_ids": ["x"], "title": "T"},
                    "capture": {"draft_id": "json:data.entry_id"},
                    "expect": {"success": True},
                }
            ],
        ),
    )
    result = await v.run_scenario("cap-json-fail", dispatch=dispatch, scenarios_dir=tmp_path)
    assert result["status"] == "failed"
    detail = result["steps"][0]["detail"]
    assert "capture 'draft_id' json path 'data.entry_id' not found" in detail


@pytest.mark.asyncio
async def test_undefined_capture_var_fails_step_and_names_var(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "cap-undef",
        _base(
            "cap-undef",
            [
                {
                    "name": "use missing",
                    "kind": "cli",
                    "command": "python3 -c \"print('{{missing_id}}')\"",
                    "expect": {"success": True},
                }
            ],
        ),
    )
    result = await v.run_scenario("cap-undef", dispatch=None, scenarios_dir=tmp_path)
    assert result["status"] == "failed"
    detail = result["steps"][0]["detail"]
    assert "undefined capture variable 'missing_id' referenced" in detail
    assert "use missing" in detail


@pytest.mark.asyncio
async def test_capture_only_affects_subsequent_steps(tmp_path: Path) -> None:
    # The step that captures a var must NOT see its own capture as a substitution
    # target (it has no {{var}} refs); the next step sees it; a later step can
    # still use a different captured var. Also proves capture happens after pass.
    _write(
        tmp_path,
        "cap-order",
        _base(
            "cap-order",
            [
                {
                    "name": "first",
                    "kind": "cli",
                    "command": "python3 -c \"print('ID_ONE one-111')\"",
                    "capture": {"one": r"re:ID_ONE (\S+)"},
                    "expect": {"success": True, "exit_code": 0},
                },
                {
                    "name": "second",
                    "kind": "cli",
                    "command": "python3 -c \"print('ID_TWO two-222 {{one}}')\"",
                    "capture": {"two": r"re:ID_TWO (\S+)"},
                    "expect": {"success": True, "stdout_has": ["one-111"]},
                },
                {
                    "name": "third",
                    "kind": "cli",
                    "command": "python3 -c \"print('GOT {{one}} {{two}}')\"",
                    "expect": {"success": True, "stdout_has": ["GOT one-111 two-222"]},
                },
            ],
        ),
    )
    result = await v.run_scenario("cap-order", dispatch=None, scenarios_dir=tmp_path)
    assert result["status"] == "passed", result


@pytest.mark.asyncio
async def test_domain_and_capture_mix_in_matrix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The matrix gate requires the domains to exist in the project config;
    # pin them so the test does not depend on a configured checkout.
    monkeypatch.setattr(
        v, "_configured_domain_names", lambda: ["medical-research", "gaming"]
    )
    # {{domain}} is substituted at matrix-expansion time; {{raw_id}} is
    # substituted at execution time from the step output. Both must coexist in
    # the same string (mcp arguments are domain-substituted by the matrix and
    # capture-substituted at execution time).
    seen: list[dict[str, Any]] = []

    async def dispatch(name: str, args: dict[str, Any]) -> dict[str, Any]:
        seen.append({"name": name, "args": dict(args)})
        if name == "create_kb_draft":
            dom = args["domain"]
            return {"success": True, "data": {"entry_id": f"{dom}-draft-2026-12-16-deadbeef", "domain": dom}}
        if name == "promote_kb_draft":
            return {"success": True, "data": {"draft_id": args["entry_id"], "domain": args["domain"]}}
        return {"success": False, "error": {"code": "unexpected", "message": name}}

    _write(
        tmp_path,
        "cap-matrix",
        _base(
            "cap-matrix",
            [
                {
                    "name": "create draft for {{domain}}",
                    "tool": "create_kb_draft",
                    "arguments": {"domain": "{{domain}}", "title": "T"},
                    "capture": {"draft_id": "json:data.entry_id"},
                    "expect": {"success": True},
                },
                {
                    "name": "promote {{domain}}",
                    "tool": "promote_kb_draft",
                    "arguments": {"entry_id": "{{draft_id}}", "domain": "{{domain}}"},
                    "expect": {"success": True},
                },
            ],
            matrix_domains=["medical-research", "gaming"],
        ),
    )
    result = await v.run_scenario("cap-matrix", dispatch=dispatch, scenarios_dir=tmp_path)
    assert result["status"] == "passed", result
    per_domain = result["matrix"]["per_domain"]
    assert list(per_domain) == ["medical-research", "gaming"]
    assert [r["status"] for r in per_domain.values()] == ["passed", "passed"]
    # Each domain run saw domain-substituted args and the captured draft_id.
    promotes = [c for c in seen if c["name"] == "promote_kb_draft"]
    assert promotes == [
        {"name": "promote_kb_draft", "args": {"entry_id": "medical-research-draft-2026-12-16-deadbeef", "domain": "medical-research"}},
        {"name": "promote_kb_draft", "args": {"entry_id": "gaming-draft-2026-12-16-deadbeef", "domain": "gaming"}},
    ]


@pytest.mark.asyncio
async def test_capture_re_without_group_uses_whole_match(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "cap-re-whole",
        _base(
            "cap-re-whole",
            [
                {
                    "name": "seed",
                    "kind": "cli",
                    "command": "python3 -c \"print('ID=abc-123')\"",
                    "capture": {"token": r"re:abc-\d+"},
                    "expect": {"success": True, "exit_code": 0},
                },
                {
                    "name": "use",
                    "kind": "cli",
                    "command": "python3 -c \"print('GOT {{token}}')\"",
                    "expect": {"success": True, "stdout_has": ["GOT abc-123"]},
                },
            ],
        ),
    )
    result = await v.run_scenario("cap-re-whole", dispatch=None, scenarios_dir=tmp_path)
    assert result["status"] == "passed", result

