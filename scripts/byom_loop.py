#!/usr/bin/env python3
"""BYOM answers loop for ``autoinfo process --engine agent`` (#1329).

The default processing engine is ``agent``: ``autoinfo process`` never calls a
provider, it records unanswered requests in a plan JSONL and exits ``4``
(``pending``).  Something has to turn those plan rows into answers and re-run
the command.  This module is that "something" — a repo-owned, maintainable
version of the E-axis scratch loop.

Per domain:

1. Run ``autoinfo process --domain D --engine agent --plan P --answers A`` in a
   clean environment (no ``*_API_KEY`` / ``*_BASE_URL`` / ``PYTHONPATH``,
   ``HOME``/``USERPROFILE`` pointing at a temp directory).
2. On ``rc == 4``, collect the unanswered ``req_id`` rows from the plan, write
   them into a prompt (with the plan/answers paths) and ask the harness
   (first hop: ``deveco run --auto --format json -m <model> --dir <sandbox>``)
   to append answers.
3. Re-run the process command until ``rc == 0``, or the harness fails, or
   ``--max-rounds`` is exceeded.

Every domain writes one provenance record (harness / model / rounds / answers
sha256 / final rc) to ``.autoinfo/byom/provenance.jsonl`` under the sandbox.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Mapping

EXIT_PENDING = 4
DEFAULT_HARNESS = "deveco"
DEFAULT_MODEL = "deveco/DeepSeek-V4.1-Flash-1214"
DEFAULT_MAX_ROUNDS = 8
DEFAULT_PROCESS_TIMEOUT = 1800
DEFAULT_HARNESS_TIMEOUT = 3600

# Optional PowerShell wrapper used by the Hermes dispatch scripts on Windows.
# When absent, the harness is invoked directly through ``deveco``.
DEVECO_WRAPPER = Path(
    "C:/Users/renan/AppData/Local/hermes/profiles/code/scripts/deveco_dispatch.ps1"
)

PROMPT_TEMPLATE = """你是 AutoInfo 的抽取/撰稿员（BYOM engine=agent 模式）。
这是填答案任务，不是改代码任务。

沙箱目录: {sandbox}
plan 文件: {plan}
answers 文件: {answers}

本轮待答请求（共 {n} 条，req_id 列在下面）:
{req_list}

做法:
1. 读 plan 文件里这些 req_id 对应的行（每行 JSON: req_id / stage / messages / params）。
   messages[0] 是 system 提示（含输出字段 schema 或评分要求），messages[1] 是待处理内容。
2. 严格按 system 提示的要求生成答案。
3. 用追加方式把每条答案写进 answers 文件，一行一个 JSON 对象:
    {{"req_id": "<原样照抄>", "text": "<答案文本>"}}
   - 要 JSON 的请求：text 是那个 JSON 对象的字符串形式（内部换行用 \\n 转义）。
   - 要数字的请求（如相关性 0-100）：text 就是数字字符串，例如 "80"。
4. 不要改 req_id；不要写别的文件；不要修改任何产品代码；不要运行其它命令。

写完就结束，回一句 "wrote N answers"。
"""

ProcessRunner = Callable[..., subprocess.CompletedProcess[str]]
HarnessRunner = Callable[[str, Path, Path, int], int]


def clean_env(
    home: str | Path,
    base: Mapping[str, str] | None = None,
    extra: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Return an env stripped of provider credentials and Python path overrides."""
    source = os.environ if base is None else base
    env: dict[str, str] = {}
    for key, value in source.items():
        upper = key.upper()
        if "API_KEY" in upper or upper.endswith("_BASE_URL"):
            continue
        if upper in ("PYTHONPATH", "PYTHONHOME"):
            continue
        env[key] = value
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["PYTHONIOENCODING"] = "utf-8"
    if extra:
        env.update(extra)
    return env


def autoinfo_cmd(python: str) -> list[str]:
    """Prefer the console script next to *python*; fall back to ``-m autoinfo.cli``."""
    if "/" in python or "\\" in python:
        parent = Path(python).absolute().parent
        names = ("autoinfo.exe", "autoinfo") if os.name == "nt" else ("autoinfo",)
        for name in names:
            candidate = parent / name
            if candidate.is_file():
                return [str(candidate)]
    return [python, "-m", "autoinfo.cli"]


def default_plan(sandbox: Path) -> Path:
    return sandbox / ".autoinfo" / "byom" / "plan.jsonl"


def default_answers(sandbox: Path) -> Path:
    return sandbox / ".autoinfo" / "byom" / "answers.jsonl"


def default_provenance(sandbox: Path) -> Path:
    return sandbox / ".autoinfo" / "byom" / "provenance.jsonl"


def pending_req_ids(plan: Path, answers: Path) -> list[str]:
    """Return plan ``req_id`` values that have no answer yet (in plan order)."""
    answered: set[str] = set()
    if answers.is_file():
        for line in answers.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                req_id = row.get("req_id")
                if isinstance(req_id, str):
                    answered.add(req_id)

    pending: list[str] = []
    seen: set[str] = set()
    if plan.is_file():
        for line in plan.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict):
                continue
            req_id = row.get("req_id")
            if isinstance(req_id, str) and req_id not in answered and req_id not in seen:
                seen.add(req_id)
                pending.append(req_id)
    return pending


def build_prompt(
    sandbox: Path, plan: Path, answers: Path, req_ids: list[str], limit: int = 120
) -> str:
    return PROMPT_TEMPLATE.format(
        sandbox=str(sandbox),
        plan=str(plan),
        answers=str(answers),
        n=len(req_ids),
        req_list="\n".join("- " + rid for rid in req_ids[:limit]),
    )


def answers_sha256(answers: Path) -> str:
    """Hex sha256 of the answers file, or "" when the file does not exist."""
    if not answers.is_file():
        return ""
    return hashlib.sha256(answers.read_bytes()).hexdigest()


def _harness_argv(
    harness: str, prompt: str, prompt_file: Path, sandbox: Path, model: str
) -> list[str]:
    if harness != "deveco":
        raise ValueError(f"unknown harness {harness!r}")
    wrapper = Path(
        os.environ.get("AUTOINFO_BYOM_DEVECO_WRAPPER", str(DEVECO_WRAPPER))
    )
    if os.name == "nt" and wrapper.is_file():
        return [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(wrapper),
            "-RepoWin",
            str(sandbox),
            "-PromptFile",
            str(prompt_file),
            "-Model",
            model,
        ]
    exe = shutil.which("deveco") or "deveco"
    return [
        exe,
        "run",
        "--auto",
        "--format",
        "json",
        "-m",
        model,
        "--dir",
        str(sandbox),
        prompt,
    ]


def run_harness(
    prompt: str,
    sandbox: Path,
    harness: str,
    model: str,
    logdir: Path,
    rnd: int,
    timeout_s: int = DEFAULT_HARNESS_TIMEOUT,
) -> int:
    """Write the prompt to a file and run the harness; return its exit code."""
    logdir.mkdir(parents=True, exist_ok=True)
    prompt_file = logdir / f"prompt-round{rnd}.md"
    prompt_file.write_text(prompt, encoding="utf-8")
    try:
        argv = _harness_argv(harness, prompt, prompt_file, sandbox, model)
    except ValueError:
        return 127
    log = logdir / f"harness-round{rnd}.log"
    try:
        completed = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s if timeout_s > 0 else None,
        )
    except subprocess.TimeoutExpired:
        log.write_text("harness timed out\n", encoding="utf-8")
        return 124
    except OSError as exc:
        log.write_text(f"harness spawn failed: {exc}\n", encoding="utf-8")
        return 127
    log.write_text(
        (completed.stdout or "") + "\n---STDERR---\n" + (completed.stderr or ""),
        encoding="utf-8",
    )
    return completed.returncode


def _run_process(
    cmd: list[str],
    cwd: Path,
    env: Mapping[str, str],
    timeout_s: int,
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            cmd,
            cwd=str(cwd),
            env=dict(env),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s if timeout_s > 0 else None,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = (
            exc.stdout.decode("utf-8", "replace")
            if isinstance(exc.stdout, bytes)
            else (exc.stdout or "")
        )
        stderr = (
            exc.stderr.decode("utf-8", "replace")
            if isinstance(exc.stderr, bytes)
            else (exc.stderr or "")
        )
        return subprocess.CompletedProcess(cmd, 124, stdout, stderr)
    except OSError as exc:
        return subprocess.CompletedProcess(cmd, 127, "", str(exc))


def _append_provenance(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def run_byom_loop(
    domain: str,
    sandbox: str | Path,
    *,
    plan: str | Path | None = None,
    answers: str | Path | None = None,
    extra_args: list[str] | None = None,
    python: str | None = None,
    harness: str = DEFAULT_HARNESS,
    model: str = DEFAULT_MODEL,
    max_rounds: int = DEFAULT_MAX_ROUNDS,
    timeout_s: int = 0,
    logdir: str | Path | None = None,
    provenance_path: str | Path | None = None,
    home: str | Path | None = None,
    process_runner: ProcessRunner | None = None,
    harness_runner: HarnessRunner | None = None,
) -> dict[str, Any]:
    """Run one domain's agent process loop until rc 0 / max rounds / failure.

    Returns a provenance-shaped dict and appends the same record to the
    provenance JSONL (unless ``provenance_path`` is explicitly "").
    """
    root = Path(sandbox).resolve()
    plan_path = Path(plan) if plan is not None else default_plan(root)
    answers_path = Path(answers) if answers is not None else default_answers(root)
    if not plan_path.is_absolute():
        plan_path = root / plan_path
    if not answers_path.is_absolute():
        answers_path = root / answers_path

    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    log_root = (
        Path(logdir)
        if logdir is not None
        else root / ".autoinfo" / "byom" / f"loop-{domain}-{stamp}"
    )
    log_root.mkdir(parents=True, exist_ok=True)

    temp_home: tempfile.TemporaryDirectory[str] | None = None
    if home is None:
        temp_home = tempfile.TemporaryDirectory(prefix="byom-home-")
        home_dir = Path(temp_home.name)
    else:
        home_dir = Path(home)
        home_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        *autoinfo_cmd(python or sys.executable),
        "process",
        "--domain",
        domain,
        "--engine",
        "agent",
        "--plan",
        str(plan_path),
        "--answers",
        str(answers_path),
        *(extra_args or []),
    ]
    proc = process_runner or _run_process

    started = time.monotonic()
    deadline = started + timeout_s if timeout_s and timeout_s > 0 else None
    rc: int | None = None
    rounds: list[dict[str, Any]] = []
    reason = "max_rounds"
    harness_rcs: list[int] = []

    try:
        for rnd in range(1, max(1, max_rounds) + 1):
            remaining = (
                int(deadline - time.monotonic()) if deadline is not None else 0
            )
            if deadline is not None and remaining <= 0:
                reason = "timeout"
                break
            process_timeout = (
                remaining if deadline is not None else DEFAULT_PROCESS_TIMEOUT
            )
            env = clean_env(home_dir)
            completed = proc(cmd, root, env, process_timeout)
            rc = int(completed.returncode)
            entry: dict[str, Any] = {"round": rnd, "rc": rc}
            rounds.append(entry)
            if rc != EXIT_PENDING:
                reason = "rc0" if rc == 0 else "process_failed"
                break

            req_ids = pending_req_ids(plan_path, answers_path)
            if not req_ids:
                reason = "pending_no_ids"
                break
            prompt = build_prompt(root, plan_path, answers_path, req_ids)
            if deadline is not None:
                remaining = int(deadline - time.monotonic())
                if remaining <= 0:
                    reason = "timeout"
                    break
            try:
                if harness_runner is not None:
                    harness_rc = int(harness_runner(prompt, root, log_root, rnd))
                else:
                    harness_rc = int(
                        run_harness(
                            prompt,
                            root,
                            harness,
                            model,
                            log_root,
                            rnd,
                            timeout_s=(
                                remaining
                                if deadline is not None
                                else DEFAULT_HARNESS_TIMEOUT
                            ),
                        )
                    )
            except Exception:  # harness crash is a stop condition, not a loop crash
                harness_rc = 127
            harness_rcs.append(harness_rc)
            entry["harness_rc"] = harness_rc
            entry["req_ids"] = len(req_ids)
            if harness_rc != 0:
                reason = "harness_failed"
                break
            if rnd == max(1, max_rounds):
                reason = "max_rounds"
                break
    finally:
        if temp_home is not None:
            temp_home.cleanup()

    duration_s = round(time.monotonic() - started, 1)
    record: dict[str, Any] = {
        "ts": _dt.datetime.now().isoformat(timespec="seconds"),
        "domain": domain,
        "sandbox": str(root),
        "harness": harness,
        "model": model,
        "rounds": len(rounds),
        "harness_rcs": harness_rcs,
        "answers_sha256": answers_sha256(answers_path),
        "answers_exists": answers_path.is_file(),
        "plan": str(plan_path),
        "answers": str(answers_path),
        "rc": rc if rc is not None else 124,
        "reason": reason,
        "duration_s": duration_s,
    }

    if provenance_path is None:
        prov_path = default_provenance(root)
    elif str(provenance_path) == "":
        prov_path = None
    else:
        prov_path = Path(provenance_path)
    if prov_path is not None:
        try:
            _append_provenance(prov_path, record)
        except OSError:
            pass
    return record


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="byom_loop.py",
        description="Loop autoinfo process --engine agent with a harness answering BYOM plans.",
    )
    ap.add_argument("--domain", required=True)
    ap.add_argument("--sandbox", default=".")
    ap.add_argument("--plan", default="")
    ap.add_argument("--answers", default="")
    ap.add_argument("--provenance", default="")
    ap.add_argument("--batch-size", type=int, default=0)
    ap.add_argument("--since-days", type=int, default=0)
    ap.add_argument("--newest-first", action="store_true")
    ap.add_argument("--harness", default=DEFAULT_HARNESS)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--max-rounds", type=int, default=DEFAULT_MAX_ROUNDS)
    ap.add_argument("--timeout", type=int, default=0)
    args = ap.parse_args(argv)

    extra: list[str] = ["--resume-from", "auto"]
    if args.batch_size > 0:
        extra += ["--batch-size", str(args.batch_size)]
    if args.since_days > 0:
        extra += ["--since-days", str(args.since_days)]
    if args.newest_first:
        extra += ["--newest-first"]

    record = run_byom_loop(
        args.domain,
        args.sandbox,
        plan=args.plan or None,
        answers=args.answers or None,
        provenance_path=args.provenance or None,
        extra_args=extra,
        harness=args.harness,
        model=args.model,
        max_rounds=args.max_rounds,
        timeout_s=args.timeout,
    )
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return 0 if record["rc"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
