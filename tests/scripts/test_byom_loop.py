"""Tests for the BYOM agent answers loop (#1329), mocked harness only."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import byom_loop as bl  # noqa: E402


def _write_plan(path: Path, req_ids: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps({"req_id": rid, "stage": "extract"}) for rid in req_ids]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_answer(path: Path, req_id: str, text: str = "ok") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"req_id": req_id, "text": text}) + "\n")


def test_clean_env_strips_keys_base_urls_and_pythonpath() -> None:
    base = {
        "PATH": "/usr/bin",
        "OPENAI_API_KEY": "secret",
        "AUTOINFO_LLM_BASE_URL": "https://example.invalid",
        "PYTHONPATH": "/somewhere",
        "KEEP_ME": "1",
    }
    env = bl.clean_env("/tmp/home", base=base)
    assert "OPENAI_API_KEY" not in env
    assert "AUTOINFO_LLM_BASE_URL" not in env
    assert "PYTHONPATH" not in env
    assert env["KEEP_ME"] == "1"
    assert env["HOME"] == "/tmp/home"
    assert env["USERPROFILE"] == "/tmp/home"


def test_rc4_answer_rerun_rc0_records_provenance(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEMO_API_KEY", "secret")
    monkeypatch.setenv("DEMO_BASE_URL", "https://example.invalid")
    monkeypatch.setenv("PYTHONPATH", "/somewhere")

    sandbox = tmp_path / "sandbox"
    sandbox.mkdir()
    plan = sandbox / ".autoinfo" / "byom" / "alpha-plan.jsonl"
    answers = sandbox / ".autoinfo" / "byom" / "alpha-answers.jsonl"
    _write_plan(plan, ["req-1", "req-2"])

    seen_env: list[dict[str, str]] = []
    prompts: list[str] = []
    process_calls = 0

    def fake_process(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
        nonlocal process_calls
        process_calls += 1
        seen_env.append(dict(env))
        assert "--engine" in cmd and cmd[cmd.index("--engine") + 1] == "agent"
        if bl.pending_req_ids(plan, answers):
            return subprocess.CompletedProcess(cmd, 4, "pending=2\n", "")
        return subprocess.CompletedProcess(cmd, 0, "done\n", "")

    def fake_harness(prompt: str, sbx: Path, logdir: Path, rnd: int) -> int:
        prompts.append(prompt)
        assert str(plan) in prompt and str(answers) in prompt
        assert "req-1" in prompt and "req-2" in prompt
        _write_answer(answers, "req-1")
        _write_answer(answers, "req-2")
        return 0

    record = bl.run_byom_loop(
        "alpha",
        sandbox,
        plan=plan,
        answers=answers,
        max_rounds=4,
        process_runner=fake_process,
        harness_runner=fake_harness,
    )

    assert record["rc"] == 0
    assert record["rounds"] == 2
    assert record["harness_rcs"] == [0]
    assert record["reason"] == "rc0"
    assert process_calls == 2
    assert len(prompts) == 1
    expected_sha = hashlib.sha256(answers.read_bytes()).hexdigest()
    assert record["answers_sha256"] == expected_sha
    assert all("DEMO_API_KEY" not in env and "DEMO_BASE_URL" not in env for env in seen_env)
    assert all("PYTHONPATH" not in env for env in seen_env)
    assert all(env["HOME"] == env["USERPROFILE"] for env in seen_env)

    prov = sandbox / ".autoinfo" / "byom" / "provenance.jsonl"
    lines = [json.loads(line) for line in prov.read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 1
    assert lines[0]["domain"] == "alpha"
    assert lines[0]["harness"] == bl.DEFAULT_HARNESS
    assert lines[0]["rounds"] == 2
    assert lines[0]["answers_sha256"] == expected_sha
    assert lines[0]["rc"] == 0


def test_max_rounds_stops(tmp_path: Path) -> None:
    sandbox = tmp_path / "box"
    sandbox.mkdir()
    plan = sandbox / "plan.jsonl"
    answers = sandbox / "answers.jsonl"
    _write_plan(plan, ["req-1"])

    def fake_process(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 4, "pending=1\n", "")

    harness_calls = 0

    def fake_harness(prompt: str, sbx: Path, logdir: Path, rnd: int) -> int:
        nonlocal harness_calls
        harness_calls += 1
        return 0

    record = bl.run_byom_loop(
        "alpha",
        sandbox,
        plan=plan,
        answers=answers,
        max_rounds=3,
        process_runner=fake_process,
        harness_runner=fake_harness,
    )

    assert record["rc"] == 4
    assert record["rounds"] == 3
    assert harness_calls == 3
    assert record["reason"] == "max_rounds"


def test_harness_failure_stops(tmp_path: Path) -> None:
    sandbox = tmp_path / "box"
    sandbox.mkdir()
    plan = sandbox / "plan.jsonl"
    answers = sandbox / "answers.jsonl"
    _write_plan(plan, ["req-1"])

    def fake_process(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 4, "pending=1\n", "")

    harness_calls = 0

    def fake_harness(prompt: str, sbx: Path, logdir: Path, rnd: int) -> int:
        nonlocal harness_calls
        harness_calls += 1
        return 1

    record = bl.run_byom_loop(
        "alpha",
        sandbox,
        plan=plan,
        answers=answers,
        max_rounds=8,
        process_runner=fake_process,
        harness_runner=fake_harness,
    )

    assert record["rc"] == 4
    assert record["rounds"] == 1
    assert harness_calls == 1
    assert record["harness_rcs"] == [1]
    assert record["reason"] == "harness_failed"


def test_missing_answers_and_plan_does_not_crash(tmp_path: Path) -> None:
    sandbox = tmp_path / "box"
    sandbox.mkdir()
    plan = sandbox / "missing-plan.jsonl"
    answers = sandbox / "missing-answers.jsonl"

    def fake_process(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 4, "pending=1\n", "")

    def fake_harness(prompt: str, sbx: Path, logdir: Path, rnd: int) -> int:
        raise AssertionError("harness must not be called when no pending ids exist")

    record = bl.run_byom_loop(
        "alpha",
        sandbox,
        plan=plan,
        answers=answers,
        process_runner=fake_process,
        harness_runner=fake_harness,
    )

    assert record["rc"] == 4
    assert record["rounds"] == 1
    assert record["reason"] == "pending_no_ids"
    assert record["answers_exists"] is False
    assert record["answers_sha256"] == ""


def test_non_pending_failure_stops_without_harness(tmp_path: Path) -> None:
    sandbox = tmp_path / "box"
    sandbox.mkdir()

    def fake_process(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 1, "", "boom")

    def fake_harness(prompt: str, sbx: Path, logdir: Path, rnd: int) -> int:
        raise AssertionError("harness must not be called on process failure")

    record = bl.run_byom_loop(
        "alpha",
        sandbox,
        process_runner=fake_process,
        harness_runner=fake_harness,
    )

    assert record["rc"] == 1
    assert record["rounds"] == 1
    assert record["reason"] == "process_failed"


def test_harness_exception_is_harness_failure(tmp_path: Path) -> None:
    sandbox = tmp_path / "box"
    sandbox.mkdir()
    plan = sandbox / "plan.jsonl"
    answers = sandbox / "answers.jsonl"
    _write_plan(plan, ["req-1"])

    def fake_process(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 4, "pending=1\n", "")

    def fake_harness(prompt: str, sbx: Path, logdir: Path, rnd: int) -> int:
        raise RuntimeError("spawn exploded")

    record = bl.run_byom_loop(
        "alpha",
        sandbox,
        plan=plan,
        answers=answers,
        process_runner=fake_process,
        harness_runner=fake_harness,
    )

    assert record["rc"] == 4
    assert record["reason"] == "harness_failed"
    assert record["harness_rcs"] == [127]
