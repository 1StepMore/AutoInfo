"""Agent-native MCP validation toolset.

Provides scenario loading, listing, and execution for validating MCP tool
behavior at runtime.  Each scenario is a YAML file in ``scenarios/`` that
defines a sequence of tool-call steps with expected envelope assertions.

This module is standalone — it does NOT import from ``autoinfo.mcp.server``
to avoid circular dependencies.  Dispatch is injected as a callable.
"""

from __future__ import annotations

import asyncio
import copy
import datetime
import json
import os
import re
import shlex
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Any, Awaitable, Callable, cast

import yaml

from autoinfo.llm import call_with_fallback
from autoinfo.prompts import render_prompt

SCENARIOS_DIR: Path = Path(__file__).resolve().parent / "scenarios"

# Scenario coverage metadata (T-A-01): REQUIRED, enum-validated by
# ``load_scenarios``.  The 18-stage user union is authoritative per
# docs/dev/validation-scenario-contract.md §1.2.

PIPELINE_STAGES: frozenset[str] = frozenset({"A1", "A2", "A3", "A4", "A5", "A6", "A7"})

USER_LEVELS: frozenset[str] = frozenset(
    {
        "B1.1",
        "B1.2",
        "B1.3",
        "B1.4",
        "B1.5",
        "B1.6",
        "B1.7",
        "B2.1",
        "B2.2",
        "B2.3",
        "B2.4",
        "B2.5",
        "B2.6",
        "B3.1",
        "B3.2",
        "B3.3",
        "B3.4",
        "B3.5",
    }
)

# Scenario category taxonomy (T-B-01) — the methodology's fixed 5-value set.
# REQUIRED and enum-validated by ``load_scenarios``; the ad-hoc per-subsystem
# category values migrated to exactly one of these.
SCENARIO_CATEGORIES: frozenset[str] = frozenset(
    {"happy_path", "edge_case", "failure", "agent_interaction", "performance"}
)

# Validation-pyramid layer (T-B-02) — the methodology's 4 layers.
# REQUIRED and enum-validated by ``load_scenarios`` and reported as the
# category×pyramid (5×4) coverage matrix by
# ``scripts/category_pyramid_coverage.py``.
PYRAMID_LAYERS: frozenset[str] = frozenset({"unit", "component", "e2e", "red_team"})

# ---------------------------------------------------------------------------
# Versioned run persistence (fixes #129 P0-3).
# Scenario results are saved under validation-runs/<date>/ and can be diffed
# across runs to expose pass/fail regression trends.
# ---------------------------------------------------------------------------

VALIDATION_RUNS_DIR: Path = Path(__file__).resolve().parents[3] / "validation-runs"


def _runs_dir(runs_dir: Path | None = None) -> Path:
    """Resolve the base runs directory (default: repo-root ``validation-runs``)."""
    return runs_dir or VALIDATION_RUNS_DIR


def _run_stamp(dt: datetime.datetime | None = None) -> str:
    """Run timestamp used for the run directory: ``YYYY-MM-DD_HHMMSS_ffffff``.

    Microsecond resolution guarantees two runs in the same wall-clock second
    (fast local runs, script loops) never collide on the run directory name.
    """
    return (dt or datetime.datetime.now()).strftime("%Y-%m-%d_%H%M%S_%f")


def save_scenario_results(
    results: list[dict[str, Any]],
    runs_dir: Path | None = None,
    *,
    run_type: str = "single",
    session_id: str | None = None,
) -> Path:
    """Persist scenario results to ``validation-runs/<date>/scenarios.json``.

    Each run gets its own directory keyed by timestamp, so successive runs
    never overwrite each other.  The single-run view (``latest.txt``) is
    refreshed so tooling can find the newest run without globbing.  The
    ``scenarios`` array is the single shape ``scripts/validation_report.py``
    consumes — a per-scenario run stores exactly one envelope, an aggregate
    suite run (``run_type="suite"``) stores the whole live library as one
    ``scenarios[]`` array so the report renders from a single run with no
    external scripting.

    Parameters
    ----------
    results:
        List of scenario result envelopes (as returned by ``run_scenario``).
    runs_dir:
        Base directory; defaults to repo-root ``validation-runs``.
    run_type:
        ``"single"`` (default, one scenario) or ``"suite"`` (the aggregate
        full-library run produced by :func:`run_all_scenarios`).  Persisted
        in the payload so the report can label the run without guessing.
    session_id:
        Optional session/action correlation id shared by every scenario of the
        run (TR-A-01).  Persisted at the payload top level so
        ``get_run_decisions`` can recover the correlation id even from a run
        whose structured report was not separately written.

    Returns
    -------
    Path
        The run directory that was written.
    """
    run_dir = _runs_dir(runs_dir) / _run_stamp()
    run_dir.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "run_id": run_dir.name,
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "run_type": run_type,
        "scenarios": results,
    }
    if session_id:
        payload["session_id"] = session_id
    (run_dir / "scenarios.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # Refresh the pointer to the newest run.
    (run_dir.parent / "latest.txt").write_text(run_dir.name, encoding="utf-8")
    if run_type == "suite":
        # Suite runs accumulate the category x pyramid ledger (TR-B-01/02); a
        # per-scenario ``single`` run records nothing (it would misrepresent a
        # cell's N-run rate).
        record_category_pyramid_history(
            results,
            run_id=run_dir.name,
            timestamp=payload["timestamp"],
            run_type=run_type,
            session_id=session_id,
            runs_dir=runs_dir,
        )
    return run_dir


def list_validation_runs(runs_dir: Path | None = None) -> list[Path]:
    """Return run directories sorted newest-first (``validation-runs/<date>``)."""
    base = _runs_dir(runs_dir)
    if not base.is_dir():
        return []
    return sorted(
        (p for p in base.iterdir() if p.is_dir() and (p / "scenarios.json").exists()),
        key=lambda p: p.name,
        reverse=True,
    )


def load_scenario_results(run_dir: Path) -> dict[str, Any] | None:
    """Load ``scenarios.json`` from a run directory, or ``None`` if absent."""
    payload_path = run_dir / "scenarios.json"
    if not payload_path.exists():
        return None
    try:
        return json.loads(payload_path.read_text(encoding="utf-8"))  # type: ignore[no-any-return]
    except (json.JSONDecodeError, OSError):
        return None


# Category x pyramid result ledger + N-run pass-rate history (TR-B-01/TR-B-02).
# Gate rule "hard 5/5, soft 4/5" per docs/dev/acceptance-framework.md AC9
# backlog item 1: hard = every recorded run passed; soft = rate >= 4/5 (0.8).

CATEGORY_PYRAMID_HISTORY_FILE = "category-pyramid-history.json"

CATEGORY_PYRAMID_CATEGORY_ORDER: tuple[str, ...] = (
    "happy_path",
    "edge_case",
    "failure",
    "agent_interaction",
    "performance",
)
CATEGORY_PYRAMID_LAYER_ORDER: tuple[str, ...] = ("unit", "component", "e2e", "red_team")

#: "hard 5/5, soft 4/5" — every run passed (hard) / >= 80% passed (soft).
HARD_PASS_RATE = 1.0
SOFT_PASS_RATE = 0.8


def _ordered_members(values: frozenset[str], preferred: tuple[str, ...]) -> list[str]:
    """Preferred display order first, then any extra enum members sorted."""
    known = [v for v in preferred if v in values]
    return known + sorted(values - set(known))


def category_pyramid_key(category: str, layer: str) -> str:
    """Stable ledger key for one category x pyramid cell (``cat|layer``)."""
    return f"{category}|{layer}"


def _cell_verdict(statuses: list[str]) -> str:
    """Aggregate per-scenario statuses into a cell verdict (never misleading).

    ``failed`` dominates; an all-unconfigured cell is ``unconfigured``; a
    mixed passed/unconfigured cell is ``partial``; only an all-passed cell is
    ``passed``.
    """
    if any(s == "failed" for s in statuses):
        return "failed"
    unconfigured = sum(1 for s in statuses if s == "unconfigured")
    if unconfigured and unconfigured == len(statuses):
        return "unconfigured"
    if unconfigured:
        return "partial"
    return "passed"


def aggregate_category_pyramid(
    scenarios: list[dict[str, Any]],
) -> dict[str, Any]:
    """Aggregate a run's ``scenarios[]`` into the 5x4 category x pyramid grid.

    A scenario is *classified* when its ``category`` is one of
    :data:`SCENARIO_CATEGORIES` and its ``pyramid_layer`` one of
    :data:`PYRAMID_LAYERS`.  An unclassified scenario lands in
    ``unclassified`` (with the reason) and is never silently dropped or placed
    in a cell — zero unclassified is the invariant the coverage report relies
    on.

    Returns ``{"cells": {key: cell}, "unclassified": [...], "total": N}``
    where ``cell`` is ``{category, pyramid_layer, scenarios, status, passed,
    failed, unconfigured, steps_passed, steps_failed, steps_unconfigured,
    steps_total}``.  ``status`` is derived by :func:`_cell_verdict`.
    """
    cells: dict[str, dict[str, Any]] = {}
    unclassified: list[dict[str, Any]] = []
    for sc in scenarios:
        name = str(sc.get("scenario", "?"))
        category = sc.get("category")
        layer = sc.get("pyramid_layer")
        reasons: list[str] = []
        if not isinstance(category, str) or category not in SCENARIO_CATEGORIES:
            reasons.append(f"invalid/missing category={category!r}")
        if not isinstance(layer, str) or layer not in PYRAMID_LAYERS:
            reasons.append(f"invalid/missing pyramid_layer={layer!r}")
        if reasons:
            unclassified.append({"scenario": name, "reason": "; ".join(reasons)})
            continue
        cell = cells.setdefault(
            # Empty ``reasons`` ⇒ both isinstance() guards above passed, so the
            # runtime values are str — the narrowing is lost through the list.
            category_pyramid_key(cast(str, category), cast(str, layer)),
            {
                "category": category,
                "pyramid_layer": layer,
                "scenarios": 0,
                "statuses": [],
                "steps_passed": 0,
                "steps_failed": 0,
                "steps_unconfigured": 0,
                "steps_total": 0,
            },
        )
        cell["scenarios"] += 1
        cell["statuses"].append(str(sc.get("status", "unknown")))
        summary = sc.get("summary") or {}
        cell["steps_passed"] += int(summary.get("passed", 0) or 0)
        cell["steps_failed"] += int(summary.get("failed", 0) or 0)
        cell["steps_unconfigured"] += int(summary.get("unconfigured", 0) or 0)
        cell["steps_total"] += int(summary.get("total", 0) or 0)

    for cell in cells.values():
        statuses = cell.pop("statuses")
        cell["status"] = _cell_verdict(statuses)
        cell["passed"] = sum(1 for s in statuses if s == "passed")
        cell["failed"] = sum(1 for s in statuses if s == "failed")
        cell["unconfigured"] = sum(1 for s in statuses if s == "unconfigured")
    return {"cells": cells, "unclassified": unclassified, "total": len(scenarios)}


def load_category_pyramid_history(runs_dir: Path | None = None) -> dict[str, Any]:
    """Load the persisted category x pyramid history ledger.

    Returns ``{"version": 1, "runs": [...]}``.  A missing or corrupt ledger
    returns an empty history — a broken ledger must never take down the report
    (and an empty history must never be mistaken for a pass).
    """
    path = _runs_dir(runs_dir) / CATEGORY_PYRAMID_HISTORY_FILE
    if not path.exists():
        return {"version": 1, "runs": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"version": 1, "runs": []}
    if not isinstance(data, dict) or not isinstance(data.get("runs"), list):
        return {"version": 1, "runs": []}
    return data


def record_category_pyramid_history(
    scenarios: list[dict[str, Any]],
    *,
    run_id: str,
    timestamp: str | None = None,
    run_type: str = "suite",
    session_id: str | None = None,
    runs_dir: Path | None = None,
) -> Path:
    """Append one run's category x pyramid aggregate to the history ledger.

    The ledger is an append-only list keyed by ``run_id``: existing runs are
    preserved and only a re-record of the *same* ``run_id`` replaces its own
    entry, so two successive suite runs accumulate (never overwrite) history.

    Returns the ledger path written.
    """
    base = _runs_dir(runs_dir)
    base.mkdir(parents=True, exist_ok=True)
    path = base / CATEGORY_PYRAMID_HISTORY_FILE
    ledger = load_category_pyramid_history(runs_dir)
    aggregate = aggregate_category_pyramid(scenarios)
    record = {
        "run_id": run_id,
        "timestamp": timestamp or datetime.datetime.now().isoformat(timespec="seconds"),
        "run_type": run_type,
        "session_id": session_id,
        "cells": aggregate["cells"],
        "unclassified": aggregate["unclassified"],
    }
    runs = [r for r in ledger.get("runs", []) if isinstance(r, dict) and r.get("run_id") != run_id]
    runs.append(record)
    runs.sort(key=lambda r: str(r.get("run_id", "")))
    path.write_text(
        json.dumps({"version": 1, "runs": runs}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return path


def category_pyramid_history_report(
    runs_dir: Path | None = None,
    window: int | None = None,
) -> dict[str, Any]:
    """Compute per-cell N-run pass rates from the persisted history.

    Returns ``{"total_runs", "window", "runs": [run_id...], "cells": {key:
    {...}}, "unclassified": [...]}``.  Each cell carries ``history`` (a
    chronological oldest→newest list of ``{run_id, status}``), ``runs`` (how
    many recorded suite runs exercised the cell), ``passes`` (runs whose cell
    verdict was ``passed``), ``rate`` (``passes / runs`` or ``None``),
    ``meets_hard`` (every run passed — 5/5) and ``meets_soft`` (rate >= 0.8 —
    4/5).  A cell with zero recorded runs reports ``rate=None`` and both
    ``meets_*`` ``False`` — an unmeasured cell is never presented as a pass.

    Parameters
    ----------
    runs_dir:
        Base runs directory holding the ledger; defaults to repo-root
        ``validation-runs``.
    window:
        When set and positive, restrict the computation to the newest *window*
        recorded runs (the full count is still reported under ``total_runs``).
    """
    ledger = load_category_pyramid_history(runs_dir)
    all_runs = [r for r in ledger.get("runs", []) if isinstance(r, dict)]
    # The ledger only records suite runs by construction; filter defensively so
    # a single-scenario run can never dilute an N-run rate.
    all_runs = [r for r in all_runs if str(r.get("run_type", "suite")) == "suite"]
    total_runs = len(all_runs)
    if window is not None and window > 0:
        all_runs = all_runs[-window:]

    unclassified: list[dict[str, Any]] = []
    for r in all_runs:
        for entry in r.get("unclassified", []) or []:
            if isinstance(entry, dict):
                unclassified.append({**entry, "run_id": r.get("run_id")})

    categories = _ordered_members(SCENARIO_CATEGORIES, CATEGORY_PYRAMID_CATEGORY_ORDER)
    layers = _ordered_members(PYRAMID_LAYERS, CATEGORY_PYRAMID_LAYER_ORDER)
    cells: dict[str, dict[str, Any]] = {}
    for category in categories:
        for layer in layers:
            key = category_pyramid_key(category, layer)
            history: list[dict[str, Any]] = []
            for r in all_runs:
                cell = (r.get("cells") or {}).get(key)
                if not isinstance(cell, dict):
                    continue
                history.append({"run_id": r.get("run_id"), "status": cell.get("status")})
            runs_n = len(history)
            passes = sum(1 for h in history if h.get("status") == "passed")
            rate = (passes / runs_n) if runs_n else None
            cells[key] = {
                "category": category,
                "pyramid_layer": layer,
                "history": history,
                "runs": runs_n,
                "passes": passes,
                "rate": rate,
                "meets_hard": bool(runs_n and passes == runs_n),
                "meets_soft": bool(runs_n and rate is not None and rate >= SOFT_PASS_RATE),
            }
    return {
        "total_runs": total_runs,
        "window": window,
        "runs": [r.get("run_id") for r in all_runs],
        "cells": cells,
        "unclassified": unclassified,
    }


def diff_scenario_runs(
    base: Path,
    head: Path,
) -> dict[str, Any]:
    """Compare the scenario statuses of two runs (base = older, head = newer).

    Returns
    -------
    dict
        ``{"base": run_id, "head": run_id, "new_passes": [...],
        "new_failures": [...], "recovered": [...], "recovered_steps": {...},
        "regressed": [...], "unchanged": N, "head_passed": N,
        "head_failed": N}``.
    """
    base_data = load_scenario_results(base) or {"scenarios": []}
    head_data = load_scenario_results(head) or {"scenarios": []}
    base_status = {r.get("scenario"): r.get("status") for r in base_data["scenarios"]}
    head_status = {r.get("scenario"): r.get("status") for r in head_data["scenarios"]}
    head_by_name = {r.get("scenario"): r for r in head_data["scenarios"]}

    new_passes, new_failures = [], []
    recovered, regressed = [], []
    recovered_steps: dict[str, list[str]] = {}
    unchanged = 0
    for name, head_st in head_status.items():
        base_st = base_status.get(name)
        # Issue #138: a step that was failed in base but passed-with-recovery
        # in head surfaces in the `recovered` bucket (per-scenario step names
        # land in `recovered_steps`).  Such scenarios are reported as
        # recovered, never double-counted in new_passes/new_failures.
        head_rec_steps = [
            s.get("name", "")
            for s in head_by_name.get(name, {}).get("steps", [])
            if s.get("recovered")
        ]
        recovered_case = bool(head_rec_steps) and base_st == "failed"
        if recovered_case:
            recovered.append(name)
            recovered_steps[name] = head_rec_steps
        if head_st == "passed":
            if base_st != "passed" and not recovered_case:
                new_passes.append(name)
        elif head_st == "failed":
            if base_st == "passed":
                regressed.append(name)
            elif base_st != "failed" and not recovered_case:
                new_failures.append(name)
        else:  # unconfigured / skipped / error
            if base_st == "passed":
                regressed.append(name)
            elif (
                base_st in (None, "failed", "unconfigured", "skipped", "error")
                and base_st != head_st
            ):
                unchanged += 1
        if base_st == head_st:
            unchanged += 1

    return {
        "base": base.name,
        "head": head.name,
        "new_passes": new_passes,
        "new_failures": new_failures,
        "recovered": recovered,
        "recovered_steps": recovered_steps,
        "regressed": regressed,
        "unchanged": unchanged,
        "head_passed": sum(1 for s in head_status.values() if s == "passed"),
        "head_failed": sum(1 for s in head_status.values() if s == "failed"),
        "head_total": len(head_status),
    }


def _platform_detach_kwargs() -> dict[str, Any]:
    """Popen kwargs that detach the child into its own session/process group.

    POSIX: ``start_new_session=True`` calls ``setsid()`` in the child, so the
    whole session can be SIGKILLed via ``os.killpg``.  Windows has no
    ``setsid`` — CPython silently ignores ``start_new_session`` there — so use
    the platform equivalent, ``CREATE_NEW_PROCESS_GROUP``, and reap the tree
    with ``taskkill /F /T`` in :func:`_kill_process_group`.
    """
    if os.name == "nt":
        # typeshed marks CREATE_NEW_PROCESS_GROUP Windows-only; resolve it
        # dynamically so POSIX mypy stays clean (the branch never runs there).
        return {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    return {"start_new_session": True}


def _cmd_quote_compat(command: str) -> str:
    """Translate POSIX-style quoting into what cmd.exe can actually run (#774).

    Scenario/CLI commands arrive POSIX-styled: single-quoted arguments
    (including the ``shlex.quote``'d interpreter token) and multi-line
    ``python -c`` bodies.  Three Windows facts must be translated at the
    spawn site: cmd.exe has no single-quote semantics; the C runtime splits
    the child's argv on newlines; and a ``"`` inside a re-emitted span would
    end cmd's argument early.  So ``'...'`` spans become ``"..."`` with
    embedded ``"`` escaped as ``\"``; newlines inside a span collapse —
    inside open brackets to a plain space (soft line continuation), across
    statements to ``"; "`` — and before the first content of a span they
    disappear entirely (a leading space is a Python syntax error).  Bare
    text, double-quoted spans and backslash paths pass through untouched.

    Assumes single-quoted span bodies carry no single quotes (POSIX
    ``'...\\'...'`` escaping) and that bracket characters inside embedded
    string literals stay balanced — true for every scenario/CLI command in
    the repo; a violating command degrades to a child-side error surfaced
    honestly in the step detail.
    """
    out: list[str] = []
    bare, single, double = 0, 1, 2
    state = bare
    seen_content = False  # any non-blank span content seen yet
    since_nl = False  # non-blank span content since the last collapsed newline
    depth = 0  # open-bracket depth within the current span
    escaped = False  # previous char inside a span was a backslash

    for ch in command:
        if state == bare:
            if ch == "'":
                state = single
                seen_content = since_nl = False
                depth = 0
                escaped = False
                out.append('"')
            elif ch == '"':
                state = double
                seen_content = since_nl = False
                depth = 0
                escaped = False
                out.append(ch)
            else:
                out.append(ch)
            continue
        # Inside a span. A closing quote: single spans are re-emitted as
        # double quotes; double spans close on their own quote.
        if not escaped and ((state == single and ch == "'") or (state == double and ch == '"')):
            out.append('"' if state == single else ch)
            state = bare
            continue
        if ch == "\n":
            # Newlines never reach the child argv intact (the C runtime
            # splits on them): a soft continuation inside brackets, a
            # statement separator elsewhere, and nothing at all before the
            # span's first content.  The newline itself is never emitted.
            if seen_content:
                out.append(" " if depth > 0 else ("; " if since_nl else " "))
            since_nl = False
            continue
        out.append(ch)
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == '"' and state == single:
            # cmd must not end the re-emitted span at this quote: replace the
            # bare quote just appended with its cmd escape.
            out[-1] = '\\"'
            seen_content = since_nl = True
            continue
        if not ch.isspace():
            seen_content = since_nl = True
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
    return "".join(out)


def _child_env() -> dict[str, str]:
    """Child environment with explicit UTF-8 I/O (#774).

    Without it a child python writes stderr in the Windows console code page
    (cp936/GBK) while the parent decodes utf-8, and the reader thread dies
    mid-``communicate`` — the step is then misjudged.  Explicit beats
    ambient: setdefault keeps a caller-chosen encoding.
    """
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    env.setdefault("PYTHONUTF8", "1")
    return env


def _kill_process_group(proc: subprocess.Popen[Any]) -> None:
    """Kill the whole process group (POSIX) / process tree (Windows) of *proc*.

    The CLI step runs detached from the harness — its own session on POSIX
    (``start_new_session=True``), its own process group on Windows
    (``CREATE_NEW_PROCESS_GROUP``) — so killing the group/tree is the only
    reliable way to reap orphaned grandchildren (background children spawned
    by the ``shell=True`` wrapper) after a timeout.
    """
    if os.name == "nt":
        # Windows has no process groups: ``taskkill /F /T`` walks the
        # parent-child tree and force-terminates every descendant, which is
        # the platform counterpart of a group-wide ``SIGKILL``.
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                capture_output=True,
                check=False,
            )
        except OSError:
            pass
        return

    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def _close_quietly(client: Any) -> None:
    try:
        client.close()
    except Exception:
        pass


def _abort_http_client(client: Any) -> None:
    """Abortively close an httpx client's in-flight connections (RST, not FIN).

    Graceful ``close()`` only queues a FIN: a dribbling server keeps the
    connection alive and never sees an abort (issue #775).  ``SO_LINGER``(1,0)
    before close forces an RST — what the peer must observe on cancellation.
    Reaches the raw sockets through httpcore's connection pool; anything
    unreachable degrades to a plain close so cancellation never crashes.
    """
    socks: list[Any] = []
    try:
        # httpx.HTTPTransport wraps the httpcore connection pool at `_pool`
        # (older httpx exposed the pool directly as `_transport`).
        transport = getattr(client, "_transport", None)
        pool = getattr(transport, "_pool", transport)
        for conn in getattr(pool, "_connections", None) or []:
            inner = getattr(conn, "_connection", None)
            stream = getattr(inner, "_network_stream", None)
            sock = getattr(stream, "_sock", None)
            if sock is None and stream is not None and hasattr(stream, "get_extra_info"):
                try:
                    sock = stream.get_extra_info("socket")
                except Exception:  # noqa: BLE001 — best-effort socket discovery
                    sock = None
            if sock is not None:
                socks.append(sock)
    except Exception:  # noqa: BLE001 — best-effort socket discovery
        socks = []
    for sock in socks:
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            sock.close()
        except OSError:
            pass
    _close_quietly(client)


class _StepCancelToken:
    """Cooperative cancellation handle for a step running in a worker thread.

    ``asyncio.wait_for`` can cancel a coroutine, but it cannot cancel work
    offloaded through ``asyncio.to_thread`` — the thread keeps running after
    the step's budget expires.  A token closes that gap: the worker registers
    the OS resource it blocks on (a subprocess process group, or an
    ``httpx.Client`` with an in-flight request) and the event loop calls
    :meth:`cancel` when the step times out.  ``cancel`` then releases the
    resource from outside the worker — killing the process group (POSIX) /
    process tree (Windows) / closing the HTTP client — which unblocks the
    thread promptly.

    Registration is race-safe in both directions: a resource registered after
    ``cancel`` has already been requested is released immediately, so a worker
    that starts late can never leak.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cancelled = False
        self._process: subprocess.Popen[Any] | None = None
        self._http_client: Any = None

    def register_process(self, proc: subprocess.Popen[Any]) -> None:
        with self._lock:
            self._process = proc
            cancelled = self._cancelled
        if cancelled:
            _kill_process_group(proc)

    def clear_process(self, proc: subprocess.Popen[Any]) -> None:
        with self._lock:
            if self._process is proc:
                self._process = None

    def register_http_client(self, client: Any) -> None:
        with self._lock:
            self._http_client = client
            cancelled = self._cancelled
        if cancelled:
            _abort_http_client(client)

    def clear_http_client(self, client: Any) -> None:
        with self._lock:
            if self._http_client is client:
                self._http_client = None

    def cancel(self) -> None:
        with self._lock:
            self._cancelled = True
            proc = self._process
            client = self._http_client
        if proc is not None:
            _kill_process_group(proc)
        if client is not None:
            _abort_http_client(client)


_PYTHON_COMMAND_RE = re.compile(r"(^|[;&|(\n])([ \t]*)(python3?(?:\.\d+)?)(?=\s|$)")


_HEREDOC_RE = re.compile(
    r"(?m)^(?P<prefix>[ \t]*[^\n]*?\S[ \t]+)-[ \t]*<<[ \t]*"
    r"'(?P<tag>[A-Za-z_][A-Za-z0-9_]*)'[ \t]*\n"
    r"(?P<body>.*?)"
    r"^[ \t]*(?P=tag)[ \t]*$",
    re.DOTALL,
)

# A ``-c '<body>'`` span whose body carries real newlines — single- or
# double-quoted (both spellings occur in the scenario library).  cmd.exe's
# C runtime splits the child's argv on newlines, so a multi-line python
# body can never survive as an inline ``-c`` argument on Windows.
_DASH_C_MULTILINE_RE = re.compile(
    r"^(?P<prefix>[ \t]*[^\n]*?\S[ \t]+)-c[ \t]*"
    r"(?:'(?P<body1>[^']*)'|\"(?P<body2>[^\"]*)\")[ \t]*\n?[ \t]*$",
    re.DOTALL,
)


def _materialize_python_body(command: str) -> tuple[str, Path | None]:
    """Materialize a multi-line python body into a temp script file (Windows).

    Scenario seeding/verification steps feed python bodies through
    ``python - <<'PY'`` heredocs and ``python -c '<multiline body>'`` spans.
    cmd.exe has no heredoc, and the C runtime splits the child's argv on
    newlines — so on Windows such a step dies at the shell (``PY was
    unexpected``) or at python (``File \"<string>\", line 1``) before doing
    any work.  :func:`_cmd_quote_compat` can only fold FLAT statement
    bodies; indented blocks (``for``/``if``/``class``) fold into invalid
    python.  Writing the body to a temp ``.py`` file and running that
    instead carries every body — quoting, indentation, single quotes — with
    no re-encoding at all.

    Only a command that is exactly ONE heredoc block or ONE multi-line
    ``-c`` span is rewritten; anything else passes through unchanged and
    degrades to the honest child-side error.  The caller deletes the temp
    file once the process exits.  POSIX behaviour is unchanged: the
    translation only runs on the Windows spawn path.
    """
    span: re.Match[str] | None = None
    for pattern in (_HEREDOC_RE, _DASH_C_MULTILINE_RE):
        found = list(pattern.finditer(command))
        if len(found) == 1:
            match = found[0]
            body_groups = [
                g
                for name, g in match.groupdict().items()
                if name.startswith("body") and g is not None
            ]
            if "\n" not in (body_groups[0] if body_groups else ""):
                continue  # single-line bodies stay on the quote-compat path
            start, end = match.span()
            if not command[:start].strip() and not command[end:].strip():
                span = match
                break
    if span is None:
        return command, None
    groups = span.groupdict()
    body = groups.get("body1")
    if body is None:
        body = groups.get("body") or groups.get("body2") or ""
    fd, path_str = tempfile.mkstemp(suffix=".py", prefix="autoinfo-scenario-")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(body)
    prefix = span.group("prefix").rstrip()
    return f"{prefix} {shlex.quote(path_str)}", Path(path_str)


def _resolve_cli_interpreter(command: str) -> str:
    """Rewrite command-position ``python``/``python3`` to ``sys.executable``.

    Scenario YAML must not depend on the caller's PATH (#622): the interpreter
    running the MCP server is the one that imports ``autoinfo``, so a bare
    ``python3`` that happens to be a different installation fails the step for
    reasons unrelated to the product.  Only command-position tokens are
    rewritten, which leaves argument-position text (``echo python3``) and
    path-qualified interpreters (``.venv/bin/python``) untouched.
    """

    def _replace(match: re.Match[str]) -> str:
        return f"{match.group(1)}{match.group(2)}{shlex.quote(sys.executable)}"

    return _PYTHON_COMMAND_RE.sub(_replace, command)


def _run_cli_step(
    command: str,
    timeout: float = 180.0,
    cancel_token: _StepCancelToken | None = None,
) -> dict[str, Any]:
    """Execute a CLI command in a real subprocess and normalize to an envelope.

    Returns ``{"success": exit_code == 0, "data": {exit_code, stdout, stderr}}``.
    Real process execution — never mocked.  Raises on timeout.

    The subprocess is spawned detached from the harness — its own session on
    POSIX (``start_new_session=True``), its own process group on Windows
    (``CREATE_NEW_PROCESS_GROUP``, see :func:`_platform_detach_kwargs`) — so
    that a timeout can kill the entire process group (POSIX) / process tree
    (Windows) — including any background children the shell may have spawned —
    instead of leaving orphaned processes behind.  When *cancel_token* is
    supplied the process is registered with it, so the event loop can reap the
    group the moment the step's wall-clock budget expires (the thread's own
    ``communicate`` timeout is a backstop, not the sole defence).
    """
    command = _resolve_cli_interpreter(command)
    materialized_script: Path | None = None
    if os.name == "nt":
        command, materialized_script = _materialize_python_body(command)
        command = _cmd_quote_compat(command)
    proc = subprocess.Popen(
        command,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
        env=_child_env(),
        **_platform_detach_kwargs(),
    )
    if cancel_token is not None:
        cancel_token.register_process(proc)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        _kill_process_group(proc)
        proc.wait()
        raise
    finally:
        if cancel_token is not None:
            cancel_token.clear_process(proc)
        if materialized_script is not None:
            try:
                materialized_script.unlink(missing_ok=True)
            except OSError:
                pass
    return {
        "success": proc.returncode == 0,
        "data": {
            "exit_code": proc.returncode,
            "stdout": stdout,
            "stderr": stderr,
        },
    }


def _run_http_step(
    method: str,
    url: str,
    timeout: float = 60.0,
    cancel_token: _StepCancelToken | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    """Perform a real HTTP request and normalize to an envelope.

    Returns ``{"success": 2xx/3xx, "data": {status_code, json, text}}``.
    Real network call — never mocked.  Raises on connection error.

    The request runs on a persistent ``httpx.Client`` registered with
    *cancel_token*: httpx's own timeout bounds each read, so a slow-dribbling
    response can outlive it — closing the client from the event loop on step
    timeout is what actually aborts such an in-flight request.
    """
    import httpx  # noqa: PLC0415 — deferred import

    client = httpx.Client(timeout=timeout)
    if cancel_token is not None:
        cancel_token.register_http_client(client)
    try:
        resp = client.request(method.upper(), url, **kwargs)
        try:
            body = resp.json()
        except Exception:
            body = None
        return {
            "success": 200 <= resp.status_code < 400,
            "data": {
                "status_code": resp.status_code,
                "json": body,
                "text": resp.text,
            },
        }
    finally:
        if cancel_token is not None:
            cancel_token.clear_http_client(client)
        _close_quietly(client)


# ---------------------------------------------------------------------------
# LLM semantic judging (llm_assert) — real calls only, never mocked.
# Unconfigured LLM ⇒ step reports ``unconfigured`` (Director User BYOK
# obligation), never silently skipped.
# ---------------------------------------------------------------------------


def _is_llm_configured() -> bool:
    """Return ``True`` when a real LLM API key is available.

    Mirrors ``server._is_llm_configured`` but resolves ``${ENV_VAR}``
    references in ``config.llm.api_key`` so a placeholder value without
    an actual environment variable does not count as configured.
    """
    from autoinfo.config import get_config_path, load_config  # noqa: PLC0415

    try:
        config_path = get_config_path()
        if config_path:
            config = load_config(config_path)
            key = config.llm.api_key
            if key:
                if isinstance(key, str) and key.startswith("${") and key.endswith("}"):
                    return bool(os.environ.get(key[2:-1]))
                return True
    except Exception:
        pass
    return bool(os.environ.get("AUTOINFO_LLM_API_KEY"))


def _configured_domain_names() -> list[str]:
    """Return the names of domains configured in the project config.

    Used by ``run_scenario`` to check ``requires_domain`` preconditions
    (fixes #120). Falls back to an empty list when no config exists or it
    cannot be read.
    """
    from autoinfo.config import Config, get_config_path, load_config  # noqa: PLC0415

    try:
        config_path = get_config_path()
        config = load_config(config_path) if config_path else Config()
        return [d.name for d in config.domains]
    except Exception:
        return []


def _http_reachable(url: str, timeout: float = 2.0) -> bool:
    """Return ``True`` when *url* answers with any server status code.

    Any 2xx-4xx HTTP response counts as reachable (the service is up).
    Connection-level failures (refused, timeout, DNS) return ``False``.
    """
    import httpx  # noqa: PLC0415 — deferred import

    try:
        resp = httpx.get(url, timeout=timeout)
    except Exception:
        return False
    return 200 <= resp.status_code < 500


def _classify_step_exception(exc: Exception) -> str | None:
    """Return an ``unconfigured`` reason for known environment-prereq gaps.

    Exceptions that mean the environment is not set up — missing Reddit
    OAuth credentials, an unreachable TTS service, connection failures,
    an unreachable network (fixes #157) — map to a reason string.  Genuine
    code defects (everything else) return ``None`` so the caller keeps the
    historic ``failed`` classification.
    """
    import httpx  # noqa: PLC0415 — deferred import

    if isinstance(exc, ValueError) and "requires client_id and client_secret" in str(exc):
        return (
            "Reddit OAuth credentials missing (client_id/client_secret). "
            "Director User must configure them before running this scenario."
        )
    if isinstance(exc, RuntimeError) and str(exc).startswith("OpenAI TTS network error"):
        return (
            "OpenAI TTS network error — the TTS service is unreachable. "
            "Check network access and re-run."
        )
    if isinstance(exc, (httpx.ConnectError, httpx.ConnectTimeout, httpx.ReadTimeout)):
        return (
            f"connection failure: {exc}. The required service is not "
            "reachable; start it and re-run."
        )
    if isinstance(exc, OSError) and "network is unreachable" in str(exc).lower():
        return f"network unreachable: {exc}. Check network access and re-run."
    return None


def _resolve_llm_config() -> dict[str, Any]:
    """Resolve the LLM call config from the project config.

    Returns ``{"model", "api_key", "api_base"}``.  ``model`` keeps its
    configured form (already prefixed with provider when configured that
    way); ``api_key`` comes from the config (with ``${ENV}`` references
    resolved by the config loader) or the ``AUTOINFO_LLM_API_KEY`` env var.
    """
    from autoinfo.config import (  # noqa: PLC0415
        Config,
        get_config_path,
        load_config,
        resolve_llm_model,
    )

    try:
        config_path = get_config_path()
        config = load_config(config_path) if config_path else Config()
    except Exception:
        config = Config()

    # Issue #195: resolve_llm_model raises when unconfigured (never a
    # hardcoded vendor default); validation surfaces the raise as an
    # llm-unavailable step (unconfigured, never silently pass).
    model = resolve_llm_model(config.llm)
    # Resolve api_key consistently (fixes #119): resolve ${ENV} placeholders,
    # fall back to AUTOINFO_LLM_API_KEY env var when config key is empty.
    api_key = config.llm.api_key or ""
    if isinstance(api_key, str) and api_key.startswith("${") and api_key.endswith("}"):
        api_key = os.environ.get(api_key[2:-1], "")
    if not api_key:
        api_key = os.environ.get("AUTOINFO_LLM_API_KEY", "")
    return {
        "model": model,
        "api_key": api_key,
        "api_base": config.llm.base_url or None,
    }


def _resolve_llm_model() -> str:
    """Resolve the LLM model string from config, falling back to defaults.

    Same pattern as ``quality._resolve_llm_model``.
    """
    return _resolve_llm_config()["model"]  # type: ignore[no-any-return]


def _parse_llm_verdict(content: str | None) -> dict[str, Any]:
    """Parse the judge LLM response into ``{"verdict", "reason"}``.

    Tolerates bare JSON and ```json fenced blocks.  Raises ValueError on
    unexpected content so a broken judge response surfaces as FAIL.
    """
    if not content:
        raise ValueError("LLM judge returned empty content")
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError(f"LLM judge returned non-JSON: {content[:200]!r}")
    data = json.loads(text[start : end + 1])
    verdict = str(data.get("verdict", "")).strip().upper()
    if verdict not in ("PASS", "FAIL"):
        raise ValueError(f"Unexpected LLM verdict: {verdict!r}")
    return {"verdict": verdict, "reason": str(data.get("reason", ""))}


def _llm_judge(assertion: str, tool_output: Any) -> dict[str, Any]:
    """Judge tool output against a natural-language assertion using a real
    LLM call (LiteLLM completion — the same path G4/G5 use).

    Returns ``{"verdict": "PASS"|"FAIL", "reason": str, "model": str,
    "tokens": {"prompt_tokens": int|None, "total_tokens": int|None} | None,
    "duration": float}``.  ``model`` is the resolved LLM model that served
    the call; ``tokens`` carries the usage counters from the response when
    the provider reports them (``None`` otherwise); ``duration`` is the
    wall-clock seconds of the completion call itself (``time.monotonic``).

    Raises
    ------
    RuntimeError
        If litellm is unavailable or every configured model fails.
    ValueError
        If the judge response cannot be parsed.
    """
    llm_cfg = _resolve_llm_config()
    prompt = render_prompt(
        "validation_judge",
        assertion=assertion,
        tool_output_json=json.dumps(tool_output, ensure_ascii=False)[:8000],
    )
    start = time.monotonic()
    response = call_with_fallback(
        messages=[{"role": "user", "content": prompt}],
        model=llm_cfg["model"],
        max_tokens=1500,
        temperature=0.0,
        base_url=llm_cfg["api_base"],
        api_key=llm_cfg["api_key"] or None,
        disable_thinking=False,
    )
    duration = time.monotonic() - start
    content = response.choices[0].message.content
    parsed = _parse_llm_verdict(content)
    usage = getattr(response, "usage", None)
    tokens: dict[str, Any] | None = None
    if usage is not None:
        tokens = {
            "prompt_tokens": getattr(usage, "prompt_tokens", None),
            "total_tokens": getattr(usage, "total_tokens", None),
        }
    return {
        "verdict": parsed["verdict"],
        "reason": parsed["reason"],
        "model": llm_cfg["model"],
        "tokens": tokens,
        "duration": duration,
    }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _normalize_envelope(env: dict[str, Any]) -> dict[str, Any]:
    """Normalize a potential flat response into the standard envelope shape.

    Some tools (notably ``health_check``) return a flat dict without a
    ``success`` key because they bypass the standard ``call_tool`` wrapping.
    This helper transparently wraps flat responses so that assertion logic
    always operates on a uniform ``{success, data|error}`` envelope.
    """
    if "success" in env:
        return env  # already canonical envelope

    # Health-like flat responses have a "status" key (e.g. health_check)
    # but no "success" key.  Treat these as implicit success.
    return {"success": True, "data": env}


def _step_assert(
    step_name: str,
    tool: str,
    env: dict[str, Any],
    expect: dict[str, Any],
) -> dict[str, Any]:
    """Run assertions on a single tool-call envelope and return a step result.

    Supports the canonical envelope fields (``success`` / ``data_has`` /
    ``error_code`` / ``error_actionable``) plus surface-specific fields:

    - CLI (``kind: cli``): ``exit_code``, ``stdout_has``, ``stderr_has``
    - HTTP (``kind: http``): ``status_code``, ``json_has``
    """
    expected_success = expect.get("success", True)

    if env.get("success") != expected_success:
        return {
            "name": step_name,
            "tool": tool,
            "status": "failed",
            "detail": (
                f"expected success={expected_success}, got success={env.get('success')}: {env}"
            ),
        }

    if expected_success:
        data = env.get("data")

        data_has = expect.get("data_has")
        if data_has is not None:
            if not isinstance(data, dict):
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (
                        f"expected data_has={data_has} but data is not a dict: "
                        f"got {type(data).__name__}"
                    ),
                }
            missing = [k for k in data_has if k not in data]
            if missing:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (
                        f"data_has keys missing: {missing}. Available keys: {list(data.keys())}"
                    ),
                }

        exit_code = expect.get("exit_code")
        if exit_code is not None and isinstance(data, dict):
            actual = data.get("exit_code")
            if actual != exit_code:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (
                        f"expected exit_code={exit_code}, got {actual}. "
                        f"stderr: {data.get('stderr', '')[:500]}"
                    ),
                }

        stdout_has = expect.get("stdout_has")
        if stdout_has is not None and isinstance(data, dict):
            stdout = data.get("stdout", "")
            missing = [s for s in stdout_has if s not in stdout]
            if missing:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (f"stdout missing substrings: {missing}. stdout: {stdout[:500]}"),
                }

        stderr_has = expect.get("stderr_has")
        if stderr_has is not None and isinstance(data, dict):
            stderr = data.get("stderr", "")
            missing = [s for s in stderr_has if s not in stderr]
            if missing:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (f"stderr missing substrings: {missing}. stderr: {stderr[:500]}"),
                }

        status_code = expect.get("status_code")
        if status_code is not None and isinstance(data, dict):
            actual = data.get("status_code")
            if actual != status_code:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (
                        f"expected status_code={status_code}, got {actual}. "
                        f"body: {data.get('text', '')[:500]}"
                    ),
                }

        json_has = expect.get("json_has")
        if json_has is not None and isinstance(data, dict):
            body = data.get("json")
            if not isinstance(body, dict):
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (
                        f"expected json_has={json_has} but body is not a dict: "
                        f"got {type(body).__name__}: {data.get('text', '')[:300]}"
                    ),
                }
            missing = [k for k in json_has if k not in body]
            if missing:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (
                        f"json_has keys missing: {missing}. Available keys: {list(body.keys())}"
                    ),
                }
    else:
        # expected_success == False — check error_code if specified
        error_code = expect.get("error_code")
        if error_code is not None:
            error = env.get("error", {})
            actual = error.get("code") if isinstance(error, dict) else None
            if actual != error_code:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (f"expected error_code={error_code}, got {actual}: {env}"),
                }

        # error_actionable (issue #141) — verify the actionable boolean
        # hint agents use to remediate is present on the error envelope.
        expected_actionable = expect.get("error_actionable")
        if expected_actionable is not None:
            error = env.get("error", {})
            actual_actionable = error.get("actionable") if isinstance(error, dict) else None
            if actual_actionable != expected_actionable:
                return {
                    "name": step_name,
                    "tool": tool,
                    "status": "failed",
                    "detail": (
                        f"expected error_actionable={expected_actionable}, "
                        f"got {actual_actionable}: {env}"
                    ),
                }

    return {
        "name": step_name,
        "tool": tool,
        "status": "passed",
        "detail": env,
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def _validate_artifact_patterns(value: Any, file_name: str, where: str) -> None:
    """Reject a malformed ``collect_artifacts`` value (R-S-02).

    ``collect_artifacts`` is a list of non-empty glob strings.  A scalar or a
    list with non-string / empty entries would otherwise be iterated at
    collection time and silently produce nothing, so the loader rejects it
    loudly instead.
    """
    if not isinstance(value, list) or not all(
        isinstance(pattern, str) and pattern.strip() for pattern in value
    ):
        raise ValueError(
            f"Scenario file {file_name}, {where}: 'collect_artifacts' must be "
            f"a list of non-empty glob strings, got {value!r}"
        )


_CAPTURE_EXPR_PREFIXES = ("re", "json")


def _validate_capture_spec(capture: Any, file_name: str, where: str) -> None:
    """Validate a step's optional ``capture`` mapping (#1126).

    ``capture`` maps a variable name to an expression ``re:<pattern>`` (search
    the step's text output) or ``json:<dotted.path>`` (read a value out of an
    mcp step's structured return).  Rejecting malformed specs at load time
    keeps a typo from becoming a silent no-op at run time.
    """
    if not isinstance(capture, dict) or not capture:
        raise ValueError(
            f"Scenario file {file_name}, {where}: 'capture' must be a non-empty "
            f"mapping of variable name to 're:<pattern>' / 'json:<path>', got {capture!r}"
        )
    for var_name, expr in capture.items():
        if not isinstance(var_name, str) or not var_name:
            raise ValueError(
                f"Scenario file {file_name}, {where}: capture variable names must "
                f"be non-empty strings, got {var_name!r}"
            )
        if not isinstance(expr, str) or ":" not in expr:
            raise ValueError(
                f"Scenario file {file_name}, {where}: capture '{var_name}' must be "
                f"'re:<pattern>' or 'json:<dotted.path>', got {expr!r}"
            )
        prefix, _, payload = expr.partition(":")
        if prefix not in _CAPTURE_EXPR_PREFIXES or not payload:
            raise ValueError(
                f"Scenario file {file_name}, {where}: capture '{var_name}' must be "
                f"'re:<pattern>' or 'json:<dotted.path>', got {expr!r}"
            )
        if prefix == "re":
            try:
                re.compile(payload)
            except re.error as exc:
                raise ValueError(
                    f"Scenario file {file_name}, {where}: capture '{var_name}' has "
                    f"an invalid regex {payload!r}: {exc}"
                ) from exc


def _validate_steps(
    steps: list[Any],
    file_name: str,
    field: str,
    require_non_empty: bool = True,
    step_label: str = "step",
    collect_artifacts_allowed: bool = True,
) -> None:
    """Validate a list of step mappings (shared by ``steps`` / ``cleanup_steps``).

    Every step must be a mapping with ``name`` plus the dispatch target for
    its kind (``tool`` for mcp, ``command`` for cli, ``method``/``url`` for
    http).  Defaults for ``arguments`` and ``expect`` are set in place.

    Parameters
    ----------
    steps:
        The step list from a scenario YAML file.
    file_name:
        Scenario file name, used in error messages.
    field:
        The YAML key the steps came from (``steps`` or ``cleanup_steps``).
    require_non_empty:
        When ``True`` (default) an empty list raises.  ``cleanup_steps``
        is allowed to be empty (treated as no cleanup).
    collect_artifacts_allowed:
        When ``False`` a step-level ``collect_artifacts`` is rejected: the
        step runs *after* the artifact snapshot (``cleanup_steps``), so the
        declaration could never be honored.  Defaults to ``True``
        (primary/recovery steps).

    Raises
    ------
    ValueError
        If any step violates the schema.
    """
    if not isinstance(steps, list):
        raise ValueError(f"Scenario file {file_name}: '{field}' must be a list")
    if require_non_empty and len(steps) == 0:
        raise ValueError(f"Scenario file {file_name}: '{field}' must be a non-empty list")
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            raise ValueError(
                f"Scenario file {file_name}, {step_label}[{i}]: "
                f"must be a mapping, got {type(step).__name__}"
            )
        if "name" not in step:
            raise ValueError(
                f"Scenario file {file_name}, {step_label}[{i}]: missing required field 'name'"
            )
        kind = step.get("kind", "mcp")
        if kind == "cli":
            if "command" not in step:
                raise ValueError(
                    f"Scenario file {file_name}, {step_label}[{i}] (kind=cli): "
                    f"missing required field 'command'"
                )
        elif kind == "http":
            for req in ("method", "url"):
                if req not in step:
                    raise ValueError(
                        f"Scenario file {file_name}, {step_label}[{i}] "
                        f"(kind=http): missing required field '{req}'"
                    )
        else:
            if "tool" not in step:
                raise ValueError(
                    f"Scenario file {file_name}, {step_label}[{i}] (kind=mcp): "
                    f"missing required field 'tool'"
                )

        step.setdefault("arguments", {})
        step.setdefault("expect", {})

        # R-S-01: per-step wall-clock budget.  Must be a positive number;
        # ``load_scenarios`` never coerces, so a typo cannot become a silent
        # no-op.  The runtime falls back to the scenario-level ``timeout``,
        # then the MCP/global default (see ``_effective_step_timeout``).
        if "timeout_seconds" in step:
            declared_timeout = step["timeout_seconds"]
            if (
                isinstance(declared_timeout, bool)
                or not isinstance(declared_timeout, (int, float))
                or declared_timeout <= 0
            ):
                raise ValueError(
                    f"Scenario file {file_name}, {step_label}[{i}]: "
                    f"'timeout_seconds' must be a positive number, got "
                    f"{declared_timeout!r}"
                )

        # R-S-02: step-level ``collect_artifacts`` is honored on primary and
        # recovery steps.  A cleanup-step declaration can never be honored
        # (the artifact snapshot runs before cleanup), so it is rejected
        # loudly rather than silently dropped — the historic bug.
        if "collect_artifacts" in step:
            if not collect_artifacts_allowed:
                raise ValueError(
                    f"Scenario file {file_name}, {step_label}[{i}]: "
                    "'collect_artifacts' is not supported on cleanup_steps — "
                    "artifacts are snapshotted before cleanup runs. Declare it "
                    "at scenario level or on a primary/recovery step."
                )
            _validate_artifact_patterns(step["collect_artifacts"], file_name, f"{step_label}[{i}]")

        # Unknown placement: ``collect_artifacts`` nested inside the step's
        # ``expect`` / ``http_options`` mapping is never read by the engine.
        # Reject it explicitly instead of ignoring the author's intent.
        for container_name in ("expect", "http_options"):
            container = step.get(container_name)
            if isinstance(container, dict) and "collect_artifacts" in container:
                raise ValueError(
                    f"Scenario file {file_name}, {step_label}[{i}]: "
                    f"'collect_artifacts' under '{container_name}' is an "
                    "unknown placement — declare it directly on the step."
                )

        # Issue #1126: optional step-level ``capture`` (step output -> variable
        # for later steps).  Shape is validated here; semantics live in
        # ``_execute_scenario`` / ``_apply_captures``.
        if "capture" in step:
            _validate_capture_spec(step["capture"], file_name, f"{step_label}[{i}]")

        # Issue #138: per-step recovery steps.  Same shape as ``steps`` —
        # executed only when the primary step fails (assertion mismatch,
        # dispatch exception, or timeout).  Empty lists are allowed (treated
        # as no recovery); defaults for nested steps are set in place.
        recovery_steps = step.get("recovery_steps")
        if recovery_steps is not None:
            if not isinstance(recovery_steps, list):
                raise ValueError(
                    f"Scenario file {file_name}, {step_label}[{i}]: 'recovery_steps' must be a list"
                )
            _validate_steps(
                recovery_steps,
                file_name,
                "recovery_steps",
                require_non_empty=False,
                step_label=f"{step_label}[{i}].recovery_steps",
            )


def load_scenarios(scenarios_dir: Path | None = None) -> list[dict[str, Any]]:
    """Load all ``*.yaml`` scenario files, sorted by filename.

    Parameters
    ----------
    scenarios_dir:
        Directory containing scenario YAML files.  Defaults to the built-in
        ``scenarios/`` directory next to this module.

    Returns
    -------
    list[dict]
        Each dict has ``name``, ``description``, ``steps``,
        ``pipeline_stage``, ``user_level``, ``category``,
        ``pyramid_layer``, and optionally ``requires_env``.

    Raises
    ------
    ValueError
        If a YAML file cannot be parsed, or if a scenario is missing the
        required ``name``, ``description``, ``steps``, ``pipeline_stage``,
        ``user_level``, ``category`` or ``pyramid_layer`` fields, if any of
        those enum fields carries a value outside its allowed set, or if any
        step is missing ``name`` or ``tool``.  Also raises when two scenarios
        share a ``name``, when a scenario sets both ``min_passing`` and
        ``pass_ratio``, or when ``regression: true`` omits ``regression_issue``.
    """
    sd = scenarios_dir or SCENARIOS_DIR
    scenarios: list[dict[str, Any]] = []
    # TR-S-04: scenario names are the dispatch key (``run_scenario`` selects
    # ``next(sc for sc in scs if sc["name"] == name)``).  A duplicate name
    # silently shadows the later file, so the loader rejects it loudly.
    seen_names: dict[str, str] = {}

    if not sd.is_dir():
        return scenarios

    for yaml_path in sorted(sd.rglob("*.yaml")):
        try:
            with open(yaml_path, "r", encoding="utf-8") as fh:
                data = yaml.safe_load(fh)
        except yaml.YAMLError as exc:
            raise ValueError(f"Failed to parse {yaml_path.name}: {exc}") from exc

        if not isinstance(data, dict):
            raise ValueError(
                f"Scenario file {yaml_path.name} must contain a YAML mapping "
                f"(got {type(data).__name__})"
            )

        # Validate required top-level fields
        for field in ("name", "description", "steps"):
            if field not in data:
                raise ValueError(
                    f"Scenario file {yaml_path.name} is missing required field: '{field}'"
                )

        scenario_name = data["name"]
        if scenario_name in seen_names:
            raise ValueError(
                f"Scenario file {yaml_path.name}: duplicate scenario name "
                f"{scenario_name!r} — already defined in "
                f"{seen_names[scenario_name]}"
            )
        seen_names[scenario_name] = yaml_path.name

        _validate_steps(data["steps"], yaml_path.name, "steps")

        # R-S-02: the scenario-level ``collect_artifacts`` baseline is a list of
        # glob strings too; validate it before any step runs.
        if "collect_artifacts" in data:
            _validate_artifact_patterns(data["collect_artifacts"], yaml_path.name, "scenario")

        cleanup_steps = data.get("cleanup_steps")
        if cleanup_steps is not None:
            if not isinstance(cleanup_steps, list):
                raise ValueError(f"Scenario file {yaml_path.name}: 'cleanup_steps' must be a list")
            _validate_steps(
                cleanup_steps,
                yaml_path.name,
                "cleanup_steps",
                require_non_empty=False,
                step_label="cleanup_step",
                collect_artifacts_allowed=False,
            )
        else:
            data["cleanup_steps"] = []

        # Set defaults for optional fields
        data.setdefault("requires_env", [])
        data.setdefault("requires_domain", [])
        data.setdefault("requires_http", [])

        # Issue #280: domain-matrix parameterization.  When present,
        # matrix_domains must be a non-empty list of non-empty strings
        # (demo-domain-ish identifiers); when absent it defaults to [] so
        # scenarios without the key keep single-execution behaviour.
        # Scenarios without the key are NEVER rejected.
        matrix_domains = data.get("matrix_domains")
        if matrix_domains is not None:
            if (
                not isinstance(matrix_domains, list)
                or not matrix_domains
                or not all(isinstance(d, str) and d for d in matrix_domains)
            ):
                raise ValueError(
                    f"Scenario file {yaml_path.name}: 'matrix_domains' must be "
                    f"a non-empty list of non-empty strings, got "
                    f"{matrix_domains!r}"
                )
        else:
            data["matrix_domains"] = []

        # Issue #138: partial-pass policy validation.  Both keys are optional;
        # when absent the scenario keeps ALL-or-nothing semantics.
        min_passing = data.get("min_passing")
        if min_passing is not None and (not isinstance(min_passing, int) or min_passing <= 0):
            raise ValueError(
                f"Scenario file {yaml_path.name}: 'min_passing' must be a "
                f"positive integer, got {min_passing!r}"
            )
        pass_ratio = data.get("pass_ratio")
        if pass_ratio is not None and (
            not isinstance(pass_ratio, float) or not (0 < pass_ratio <= 1)
        ):
            raise ValueError(
                f"Scenario file {yaml_path.name}: 'pass_ratio' must be a "
                f"float in (0, 1], got {pass_ratio!r}"
            )

        # The two partial-pass policies express the same intent in different
        # units, so setting both is ambiguous — the runtime could only honour
        # one.  The loader rejects the ambiguity rather than silently letting
        # one win.
        if min_passing is not None and pass_ratio is not None:
            raise ValueError(
                f"Scenario file {yaml_path.name}: 'min_passing' and "
                "'pass_ratio' are mutually exclusive — set at most one "
                "partial-pass policy"
            )

        # TR-S-05: a regression scenario must name the issue it guards, so
        # the bug→scenario link is machine-auditable.
        if data.get("regression") and not str(data.get("regression_issue") or "").strip():
            raise ValueError(
                f"Scenario file {yaml_path.name}: 'regression: true' requires "
                "a non-empty 'regression_issue' (the tracked issue ID)"
            )

        for field, allowed in (
            ("pipeline_stage", PIPELINE_STAGES),
            ("user_level", USER_LEVELS),
            ("category", SCENARIO_CATEGORIES),
            ("pyramid_layer", PYRAMID_LAYERS),
        ):
            if field not in data:
                raise ValueError(
                    f"Scenario file {yaml_path.name} is missing required field: '{field}'"
                )
            value = data[field]
            if not isinstance(value, str) or value not in allowed:
                raise ValueError(
                    f"Scenario file {yaml_path.name}: '{field}' must be one "
                    f"of {sorted(allowed)}, got {value!r}"
                )

        scenarios.append(data)

    return scenarios


def list_scenarios(scenarios_dir: Path | None = None) -> dict[str, Any]:
    """Return a summary of all available validation scenarios.

    Returns
    -------
    dict
        ``{"scenarios": [{name, description, category, pyramid_layer,
        pipeline_stage, user_level, step_count, requires_env, requires_http,
        matrix_domains, regression, regression_issue}, ...], "count": N}``.
        ``regression_issue`` is the tracked issue ID for regression scenarios
        and ``None`` for functional ones (TR-S-06).
    """
    scs = load_scenarios(scenarios_dir)
    return {
        "scenarios": [
            {
                "name": sc["name"],
                "description": sc["description"],
                "category": sc["category"],
                "pyramid_layer": sc["pyramid_layer"],
                "pipeline_stage": sc["pipeline_stage"],
                "user_level": sc["user_level"],
                "step_count": len(sc["steps"]),
                "requires_env": sc.get("requires_env", []),
                "requires_http": sc.get("requires_http", []),
                "matrix_domains": sc.get("matrix_domains", []),
                "regression": bool(sc.get("regression", False)),
                "regression_issue": sc.get("regression_issue"),
            }
            for sc in scs
        ],
        "count": len(scs),
    }


def _decorate_step_result(
    sr: dict[str, Any],
    step_def: dict[str, Any],
    step_index: int,
    trace_id: str,
    duration: float,
    step_id: str | None = None,
) -> dict[str, Any]:
    """Attach the per-step execution trace fields to a step result.

    Adds ``step_index`` (a run-unique integer — 1-based position for a main
    step, continuing after the main steps for recovery/cleanup steps),
    ``step_id`` (a stable string identity unique across the run: ``"3"`` for
    a main step, ``"3.recovery.1"`` for its recovery step, ``"cleanup.1"``
    for a cleanup step; TR-S-03), ``duration`` (wall-clock seconds of the
    execution, including any recovery steps, measured with
    ``time.monotonic``), ``arguments`` (the step's own arguments dict as
    invoked), and ``trace_id`` (the scenario-run UUID shared by every step
    of that run).  All pre-existing keys on *sr* (``name`` / ``tool`` /
    ``status`` / ``detail`` / ``llm_reason`` / ``recovery`` / ...) are
    preserved unchanged.
    """
    decorated = dict(sr)
    decorated["step_index"] = step_index
    decorated["step_id"] = step_id if step_id is not None else str(step_index)
    decorated["duration"] = duration
    decorated["arguments"] = step_def.get("arguments", {})
    decorated["trace_id"] = trace_id
    return decorated


class _StepIdentityAllocator:
    """Allocate run-unique integer ``step_index`` values (TR-S-03).

    A main step keeps its 1-based position (1..N) as ``step_index``.  Every
    recovery and cleanup step draws the next integer from this allocator
    (starting at ``N + 1``) so no two steps in one scenario execution share a
    ``step_index`` — previously a recovery step inherited its primary's index
    and cleanup restarted at 1, producing duplicate identities in the trace.
    The stable string identity (``step_id``) is derived by the caller, so a
    recovery step still reads as ``"<primary>.recovery.<k>"``.
    """

    def __init__(self, main_step_count: int) -> None:
        self._next = main_step_count + 1

    def next_index(self) -> int:
        """Return the next unused integer identity and advance the counter."""
        idx = self._next
        self._next += 1
        return idx


async def _execute_step(
    step_def: dict[str, Any],
    dispatch: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]] | None,
    step_index: int,
    trace_id: str,
    timeout: float = 180.0,
    cancel_token: _StepCancelToken | None = None,
    step_id: str | None = None,
) -> dict[str, Any]:
    """Execute a single scenario step (kind: mcp|cli|http) and return its result.

    The returned result carries the per-step execution trace fields
    ``step_index`` (a run-unique integer), ``step_id`` (a stable unique
    string), ``duration`` (wall-clock seconds as a float), ``arguments``
    (the step's own arguments dict as invoked) and ``trace_id`` (the
    scenario-run UUID) alongside the pre-existing
    ``name`` / ``tool`` / ``status`` / ``detail`` keys.  On the
    ``llm_assert`` path the judge observability is embedded as an
    ``llm_meta`` sub-dict (``model`` / ``tokens`` / ``duration``) while the
    top-level ``llm_reason`` key is preserved.

    Runs the same real-execution path used by the main loop (never mocked),
    including ``llm_assert`` judging when configured.  The caller derives
    pass/fail/unconfigured counts and overall status from the result.

    *timeout* (seconds) is forwarded to the subprocess runners so a
    scenario-level timeout override (#203) also applies to ``kind: cli``
    and ``kind: http`` steps — previously those defaulted to 180s/60s
    regardless of the scenario declaration.
    """
    start = time.monotonic()
    expect = step_def.get("expect", {})
    kind = step_def.get("kind", "mcp")
    tool_ref = step_def.get("tool") or step_def.get("command") or step_def.get("url", kind)

    try:
        if kind == "cli":
            env = await asyncio.to_thread(_run_cli_step, step_def["command"], timeout, cancel_token)
        elif kind == "http":
            env = await asyncio.to_thread(
                _run_http_step,
                step_def.get("method", "GET"),
                step_def["url"],
                timeout=timeout,
                cancel_token=cancel_token,
                **step_def.get("http_options", {}),
            )
        else:
            if dispatch is None:
                raise RuntimeError(f"mcp step '{step_def['name']}' requires a dispatch callable")
            env = await dispatch(step_def["tool"], step_def.get("arguments", {}))
            if isinstance(env, dict):
                env = _normalize_envelope(env)
    except Exception as exc:
        reason = _classify_step_exception(exc)
        status = "unconfigured" if reason is not None else "failed"
        detail = reason if reason is not None else f"dispatch exception: {exc}"
        return _decorate_step_result(
            {
                "name": step_def["name"],
                "tool": tool_ref,
                "status": status,
                "detail": detail,
            },
            step_def,
            step_index,
            trace_id,
            time.monotonic() - start,
            step_id=step_id,
        )

    sr = _step_assert(
        step_def["name"],
        tool_ref,
        env,
        expect,
    )

    llm_assert = expect.get("llm_assert")
    if sr["status"] == "passed" and llm_assert:
        if not _is_llm_configured():
            return _decorate_step_result(
                {
                    "name": step_def["name"],
                    "tool": tool_ref,
                    "status": "unconfigured",
                    "detail": (
                        "llm_assert requires a real LLM API key, but none is "
                        "configured. Director User must run configure_llm() / "
                        "set AUTOINFO_LLM_API_KEY during onboarding (BYOK)."
                    ),
                },
                step_def,
                step_index,
                trace_id,
                time.monotonic() - start,
            )
        try:
            verdict = await asyncio.to_thread(_llm_judge, llm_assert, env.get("data"))
            llm_meta = {
                "model": verdict.get("model"),
                "tokens": verdict.get("tokens"),
                "duration": verdict.get("duration"),
            }
            if verdict["verdict"] == "PASS":
                return _decorate_step_result(
                    {
                        "name": step_def["name"],
                        "tool": tool_ref,
                        "status": "passed",
                        "detail": env,
                        "llm_reason": verdict["reason"],
                        "llm_meta": llm_meta,
                    },
                    step_def,
                    step_index,
                    trace_id,
                    time.monotonic() - start,
                )
            return _decorate_step_result(
                {
                    "name": step_def["name"],
                    "tool": tool_ref,
                    "status": "failed",
                    "detail": (
                        f"llm_assert FAILED: {verdict['reason']}. "
                        f"Tool output: {json.dumps(env, ensure_ascii=False)[:2000]}"
                    ),
                    "llm_reason": verdict["reason"],
                    "llm_meta": llm_meta,
                },
                step_def,
                step_index,
                trace_id,
                time.monotonic() - start,
            )
        except Exception as exc:
            return _decorate_step_result(
                {
                    "name": step_def["name"],
                    "tool": tool_ref,
                    "status": "failed",
                    "detail": f"llm_assert error: {exc}",
                },
                step_def,
                step_index,
                trace_id,
                time.monotonic() - start,
            )

    return _decorate_step_result(
        sr,
        step_def,
        step_index,
        trace_id,
        time.monotonic() - start,
    )


def _effective_step_timeout(step_def: dict[str, Any], fallback: float) -> float:
    """Resolve a step's wall-clock budget (R-S-01).

    Precedence: step-level ``timeout_seconds`` → *fallback*, which
    ``run_scenario`` already resolved as scenario-level ``timeout`` → the
    MCP/global default.  ``load_scenarios`` guarantees a positive number when
    ``timeout_seconds`` is declared, so no coercion surprises here.
    """
    declared = step_def.get("timeout_seconds")
    if declared is None:
        return fallback
    return float(declared)


async def _execute_step_timed(
    step_def: dict[str, Any],
    dispatch: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]] | None,
    timeout: float,
    step_index: int,
    trace_id: str,
    step_id: str | None = None,
) -> dict[str, Any]:
    """Execute a step under its effective per-step timeout (issues #134, R-S-01).

    The budget is resolved per step by :func:`_effective_step_timeout`, so a
    step-level ``timeout_seconds`` overrides the scenario/MCP fallback and a
    recovery step may declare its own budget.  On ``asyncio.TimeoutError`` the
    step is reported as failed with the same result shape ``_execute_step``
    uses (including the per-step trace fields), so callers' status derivation
    (fail if any step failed) applies unchanged.

    ``asyncio.wait_for`` cancels the coroutine but not a worker thread started
    by ``asyncio.to_thread``; the step's :class:`_StepCancelToken` is cancelled
    on timeout so CLI/HTTP resources are released instead of outliving the
    step (R-S-04).
    """
    effective_timeout = _effective_step_timeout(step_def, timeout)
    cancel_token = _StepCancelToken()
    start = time.monotonic()
    try:
        result = await asyncio.wait_for(
            _execute_step(
                step_def,
                dispatch,
                step_index,
                trace_id,
                timeout=effective_timeout,
                cancel_token=cancel_token,
                step_id=step_id,
            ),
            timeout=effective_timeout,
        )
        if step_id is not None:
            result["step_id"] = step_id
        return result
    except asyncio.TimeoutError:
        cancel_token.cancel()
        kind = step_def.get("kind", "mcp")
        tool_ref = step_def.get("tool") or step_def.get("command") or step_def.get("url", kind)
        return _decorate_step_result(
            {
                "name": step_def["name"],
                "tool": tool_ref,
                "status": "failed",
                "detail": f"timed out after {effective_timeout}s",
            },
            step_def,
            step_index,
            trace_id,
            time.monotonic() - start,
            step_id=step_id,
        )


def _count_step_result(sr: dict[str, Any], counts: dict[str, int]) -> None:
    """Increment the matching pass/fail/unconfigured counter for a step result.

    A step whose primary failed but whose recovery_steps succeeded is counted
    as ``recovered`` — never as a plain failure (issue #138).
    """
    status = sr.get("status")
    if status == "passed":
        counts["passed"] += 1
    elif status == "unconfigured":
        counts["unconfigured"] += 1
    elif sr.get("recovered"):
        counts["recovered"] += 1
    else:
        counts["failed"] += 1


def _cleanup_failure_summary(cleanup_results: list[dict[str, Any]]) -> dict[str, Any]:
    """Expose failed cleanup steps so a silent fixture leak cannot hide (#622)."""
    failed = [sr for sr in cleanup_results if sr.get("status") == "failed"]
    if not failed:
        return {}
    return {
        "cleanup_failed": True,
        "failed_steps": [
            {
                "step_id": sr.get("step_id"),
                "name": sr.get("name"),
                "detail": sr.get("detail"),
            }
            for sr in failed
        ],
    }


async def _execute_step_with_recovery(
    step_def: dict[str, Any],
    dispatch: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]] | None,
    timeout: float,
    step_index: int,
    trace_id: str,
    step_id: str | None = None,
    identity: _StepIdentityAllocator | None = None,
    captured: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Execute a step and, on failure, its ``recovery_steps`` (issue #138).

    When the primary step fails — assertion mismatch, dispatch exception, or
    per-step timeout — every declared recovery step runs in order, each with
    the same per-step timeout and its own ``expect`` assertions.  The primary
    result keeps its ``failed`` status (its own assertion did fail) and gains:

    - ``recovery``: the list of recovery step results (with statuses),
    - ``recovery_status``: ``"passed"`` if any recovery step passed,
    - ``recovered``: ``True`` iff ``recovery_status == "passed"``.

    The primary result's ``duration`` covers the whole wall-clock execution
    including the recovery steps; recovery results carry the run's
    ``trace_id`` and their **own** unique identity (TR-S-03): each recovery
    step draws the next integer ``step_index`` from *identity* and a stable
    ``step_id`` of ``"<primary step_id>.recovery.<k>"``, so the per-step trace
    has no duplicate ``step_index``.

    Non-failed primary steps (``passed``/``unconfigured``) never trigger
    recovery and return unchanged.
    """
    start = time.monotonic()
    variables: dict[str, str] = captured if captured is not None else {}
    sr = await _execute_capturing_step(
        step_def,
        dispatch,
        timeout,
        step_index,
        trace_id,
        step_id=step_id,
        variables=variables,
    )
    if sr["status"] != "failed":
        return sr
    recovery_defs = step_def.get("recovery_steps")
    if not recovery_defs:
        return sr
    base_id = step_id if step_id is not None else str(step_index)
    recovery_results = []
    for k, rdef in enumerate(recovery_defs, start=1):
        rec_index = identity.next_index() if identity is not None else step_index
        rec_id = f"{base_id}.recovery.{k}"
        recovery_results.append(
            await _execute_capturing_step(
                rdef,
                dispatch,
                timeout,
                rec_index,
                trace_id,
                step_id=rec_id,
                variables=variables,
            )
        )
    recovered = any(r["status"] == "passed" for r in recovery_results)
    sr = dict(sr)
    sr["recovery"] = recovery_results
    sr["recovery_status"] = "passed" if recovered else "failed"
    sr["recovered"] = recovered
    sr["duration"] = time.monotonic() - start
    return sr


class LeakScanError(RuntimeError):
    """The scenario leak guard could not inspect the KB store (R-S-07)."""


def _scan_autoinfo_test_leaks() -> list[str]:
    """Return entry_ids of 01-Raw KB entries whose source_url hostname ends
    with the reserved scenario-test domain ``.autoinfo.test``.

    Scenarios write their fixtures under ``https://<scenario>.autoinfo.test/...``
    so this marker can never collide with real content.  Any such entry still
    indexed after a scenario run means the scenario's cleanup failed (B-03
    guard): the entry is reported, never auto-deleted.

    Raises :class:`LeakScanError` when the KB store cannot be opened or queried
    (R-S-07): a broken store must never be silently reported as leak-free.
    """
    try:
        from autoinfo.kb import KBStore

        store = KBStore()
    except Exception as exc:
        raise LeakScanError(f"scenario leak guard could not open the KB store: {exc!r}") from exc
    try:
        with store.index._connect() as conn:
            rows = conn.execute(
                "SELECT entry_id FROM entries "
                "WHERE tier = '01-Raw' AND source_url LIKE '%autoinfo.test%' "
                "ORDER BY entry_id"
            ).fetchall()
    except Exception as exc:
        raise LeakScanError(f"scenario leak guard could not query the KB store: {exc!r}") from exc
    return [str(r["entry_id"]) for r in rows]


def _unconfigured_scenario_result(
    scenario: dict[str, Any],
    trace_id: str,
    reason: str,
    session_id: str | None = None,
) -> dict[str, Any]:
    """Build the whole-scenario ``unconfigured`` early-return result.

    Every step is marked ``unconfigured`` with the same *reason* and no
    step runs; the summary counts all steps as unconfigured.  Shared by
    the ``requires_env`` / ``requires_domain`` / ``requires_http``
    precondition blocks so they produce byte-identical result shapes
    (fixes #157).
    """
    unconfigured_steps = [
        _decorate_step_result(
            {
                "name": s["name"],
                "tool": s.get("tool") or s.get("command") or s.get("url", ""),
                "status": "unconfigured",
                "detail": reason,
            },
            s,
            idx,
            trace_id,
            0.0,
        )
        for idx, s in enumerate(scenario["steps"], start=1)
    ]
    session_id = session_id or trace_id
    for step in unconfigured_steps:
        step["session_id"] = session_id
    result: dict[str, Any] = {
        "scenario": scenario["name"],
        "description": scenario["description"],
        "category": scenario["category"],
        "pipeline_stage": scenario.get("pipeline_stage"),
        "user_level": scenario.get("user_level"),
        "pyramid_layer": scenario.get("pyramid_layer"),
        "status": "unconfigured",
        "unconfigured_reason": reason,
        "summary": {
            "passed": 0,
            "failed": 0,
            "unconfigured": len(unconfigured_steps),
            "recovered": 0,
            "total": len(unconfigured_steps),
        },
        "steps": unconfigured_steps,
        "trace_id": trace_id,
        "session_id": session_id,
    }
    for _key in ("regression", "regression_issue"):
        if _key in scenario:
            result[_key] = scenario[_key]

    return result


# ---------------------------------------------------------------------------
# Suite-level aggregate run (R-S-05).
#
# ``run_scenario`` runs exactly one scenario and ``_handle_run_validation_scenario``
# persists one run directory per scenario, so ``latest.txt`` pointed at a
# single-scenario ``scenarios[]`` and the report could only ever render one
# row.  ``run_all_scenarios`` closes that gap: it runs the full live library
# once (names from ``load_scenarios``, never a hard-coded count) and persists
# ONE aggregate run whose ``scenarios[]`` carries every per-scenario result —
# the exact shape ``scripts/validation_report.py`` consumes.
# ---------------------------------------------------------------------------


def _suite_status(summary: dict[str, int]) -> str:
    """Aggregate verdict for a suite run — never a misleading success.

    ``failed`` dominates; an all-unconfigured suite is ``unconfigured``; a
    mix of passed and unconfigured is ``partial``; only a run with zero
    failures and zero unconfigured scenarios is ``passed``.
    """
    if summary["failed"]:
        return "failed"
    if summary["unconfigured"]:
        if summary["unconfigured"] == summary["total"]:
            return "unconfigured"
        return "partial"
    return "passed"


async def run_all_scenarios(
    dispatch: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]],
    scenarios_dir: Path | None = None,
    timeout: float = 180.0,
    runs_dir: Path | None = None,
    save: bool = True,
) -> dict[str, Any]:
    """Run the full live scenario library and persist ONE aggregate run.

    The scenario set is the caller's live ``load_scenarios`` result (baseline
    143 at the time this tool was added; it grows with new scenario waves) —
    the count is dynamic, never hard-coded here.  Scenarios run once each in
    deterministic name order; every per-scenario envelope (as returned by
    ``run_scenario``) is collected and, when *save* is true, persisted through
    :func:`save_scenario_results` as a single ``run_type="suite"`` run whose
    ``scenarios[]`` array is the whole library — so ``latest.txt`` points at a
    report-ready run and no external aggregation script is required.

    Parameters
    ----------
    dispatch:
        Async callable ``(tool_name, arguments) -> envelope dict`` (same
        contract as :func:`run_scenario`).
    scenarios_dir:
        Directory to load scenarios from; defaults to the packaged library.
    timeout:
        Fallback per-step timeout in seconds (forwarded to each run).
    runs_dir:
        Base directory for persisted runs; defaults to repo-root
        ``validation-runs``.
    save:
        When true (default) persist the aggregate run and set ``saved_run``;
        also persists the structured B2.6 run report under
        ``validation-runs/sessions/<session_id>.json`` and sets
        ``report_path``.

    Returns
    -------
    dict
        ``{"suite": True, "count": N, "session_id": <uuid>,
        "status": "passed"|"failed"|"unconfigured"|"partial", "summary":
        {passed, failed, unconfigured, recovered, total}, "scenarios":
        [{scenario, status, summary, regression}, ...], ("saved_run"),
        ("report_path")}``.  ``status`` is the aggregate verdict — it is
        ``failed`` whenever any scenario failed, so a suite invocation can
        never report a misleading success.

        ``session_id`` (TR-A-01) is one correlation id generated for the
        whole suite and threaded into every scenario and step, so one id
        reconstructs the full action sequence across the live library; it is
        the key ``get_run_decisions`` queries.
    """
    scenarios = load_scenarios(scenarios_dir)
    names = sorted(sc["name"] for sc in scenarios)
    session_id = str(uuid.uuid4())
    started_at = datetime.datetime.now().isoformat(timespec="seconds")

    results: list[dict[str, Any]] = []
    for name in names:
        results.append(
            await run_scenario(
                name,
                dispatch=dispatch,
                scenarios_dir=scenarios_dir,
                timeout=timeout,
                session_id=session_id,
            )
        )

    summary = {"passed": 0, "failed": 0, "unconfigured": 0, "recovered": 0}
    for res in results:
        status = res.get("status")
        if status in summary:
            summary[status] += 1
        step_summary = res.get("summary") or {}
        summary["recovered"] += int(step_summary.get("recovered", 0) or 0)
    summary["total"] = len(results)
    cleanup_failures = [
        {
            "scenario": res.get("scenario"),
            "failed_steps": (res.get("cleanup") or {}).get("failed_steps", []),
            "residuals": (res.get("cleanup") or {}).get("residuals", []),
        }
        for res in results
        if res.get("cleanup_failed")
    ]
    summary["cleanup_failed"] = len(cleanup_failures)

    aggregate: dict[str, Any] = {
        "suite": True,
        "count": len(results),
        "session_id": session_id,
        "status": _suite_status(summary),
        "summary": summary,
        "cleanup_failures": cleanup_failures,
        "scenarios": [
            {
                "scenario": res.get("scenario"),
                "status": res.get("status"),
                "summary": res.get("summary", {}),
                "regression": bool(res.get("regression", False)),
            }
            for res in results
        ],
    }
    if save:
        # Lazy import keeps validation.py standalone at import time (no heavy output package).
        from autoinfo.output.run_report import build_run_report, persist_run_report

        run_dir = save_scenario_results(
            results,
            runs_dir=runs_dir,
            run_type="suite",
            session_id=session_id,
        )
        aggregate["saved_run"] = str(run_dir)
        report = build_run_report(
            session_id,
            results,
            kind="suite",
            started_at=started_at,
            source_run=str(run_dir),
        )
        aggregate["report_path"] = str(persist_run_report(report, runs_dir=runs_dir))
    return aggregate


def is_excluded_artifact(relpath: str) -> bool:
    """True when a relative artifact path is a non-deliverable file (#192).

    Rejects rejected KB promotion drafts under a ``_failed/`` directory
    segment (``knowledge/_failed/<domain>/**``) and internal coverage-matrix
    reports under a ``coverage-matrix`` directory segment
    (``outputs/coverage-matrix/**``) so end-user validation packages never
    contain them.
    """
    segments = Path(relpath).as_posix().split("/")
    return "_failed" in segments or "coverage-matrix" in segments


def _substitute_domain(value: Any, domain: str) -> Any:
    """Deep-substitute the ``{{domain}}`` placeholder with *domain*.

    Walks nested dicts and lists, replacing the exact ``{{domain}}`` token
    inside every string value (``str.replace`` semantics — sibling text
    around the token is preserved untouched).  Non-string leaves are
    returned unchanged.
    """
    if isinstance(value, str):
        return value.replace("{{domain}}", domain)
    if isinstance(value, dict):
        return {k: _substitute_domain(v, domain) for k, v in value.items()}
    if isinstance(value, list):
        return [_substitute_domain(v, domain) for v in value]
    return value


# ---------------------------------------------------------------------------
# Step-output capture (#1126 family A)
# ---------------------------------------------------------------------------

_CAPTURE_REF_RE = re.compile(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}")


class _UndefinedCaptureVariableError(ValueError):
    """A step references a ``{{var}}`` that no earlier step captured."""

    def __init__(self, name: str, step_name: str | None = None) -> None:
        self.variable = name
        where = f" in step '{step_name}'" if step_name else ""
        super().__init__(f"undefined capture variable '{name}' referenced{where}")


class _CaptureError(ValueError):
    """A ``capture`` expression did not match the step's output."""


def _substitute_captured(
    value: Any,
    variables: dict[str, str],
    step_name: str | None = None,
) -> Any:
    """Deep-substitute captured ``{{var}}`` references with their values.

    ``{{domain}}`` is reserved for the matrix expansion (``_substitute_domain``)
    and is deliberately left untouched here so non-matrix scenarios keep their
    historic behaviour.  Any other unknown reference raises
    :class:`_UndefinedCaptureVariableError` naming the variable instead of being
    silently left in place.
    """

    def _replace(match: re.Match[str]) -> str:
        name = match.group(1)
        if name == "domain":
            return match.group(0)
        if name not in variables:
            raise _UndefinedCaptureVariableError(name, step_name)
        return variables[name]

    if isinstance(value, str):
        return _CAPTURE_REF_RE.sub(_replace, value)
    if isinstance(value, dict):
        return {
            k: _substitute_captured(v, variables, step_name=step_name) for k, v in value.items()
        }
    if isinstance(value, list):
        return [_substitute_captured(v, variables, step_name=step_name) for v in value]
    return value


def _resolve_step_capture_refs(
    step_def: dict[str, Any],
    variables: dict[str, str],
) -> dict[str, Any]:
    """Return a copy of *step_def* with captured refs resolved.

    Substitution covers mcp ``arguments`` (every string in the nested
    dict/list) and cli ``command``.  A recovery step is resolved when it is
    actually executed (``_execute_capturing_step``), not eagerly here — an
    unexecuted recovery step must not turn a passing primary step into a
    failure just because it references a variable a later step will capture.
    """
    resolved = copy.deepcopy(step_def)
    name = resolved.get("name")
    kind = resolved.get("kind", "mcp")
    if kind == "mcp" and "arguments" in resolved:
        resolved["arguments"] = _substitute_captured(
            resolved["arguments"], variables, step_name=name
        )
    elif kind == "cli" and "command" in resolved:
        resolved["command"] = _substitute_captured(resolved["command"], variables, step_name=name)
    return resolved


def _capture_text(step_def: dict[str, Any], sr: dict[str, Any]) -> str:
    """The text a ``re:`` capture searches: cli merged output or serialized mcp return."""
    env = sr.get("detail")
    if step_def.get("kind", "mcp") == "cli" and isinstance(env, dict):
        data = env.get("data")
        if isinstance(data, dict):
            return f"{data.get('stdout') or ''}\n{data.get('stderr') or ''}"
    return json.dumps(env, ensure_ascii=False, default=str)


def _json_path_value(root: Any, dotted: str) -> Any:
    """Walk *dotted* (``data.entry_id``) through dicts / list indices."""
    current = root
    for part in dotted.split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            raise KeyError(dotted)
    return current


def _apply_captures(
    capture: dict[str, str],
    step_def: dict[str, Any],
    sr: dict[str, Any],
    variables: dict[str, str],
) -> None:
    """Evaluate *capture* against a passed step and store the values.

    All expressions are evaluated into a temporary mapping first: a later
    expression failing must not leave earlier variables half-captured.
    """
    step_name = sr.get("name") or step_def.get("name")
    pending: dict[str, str] = {}
    text = _capture_text(step_def, sr)
    for var_name, expr in capture.items():
        prefix, _, payload = expr.partition(":")
        if prefix == "re":
            match = re.search(payload, text)
            if match is None:
                raise _CaptureError(
                    f"capture '{var_name}' pattern not found (step '{step_name}')"
                )
            value = match.group(1) if match.groups() else match.group(0)
        elif prefix == "json":
            try:
                value = _json_path_value(sr.get("detail"), payload)
            except KeyError:
                raise _CaptureError(
                    f"capture '{var_name}' json path '{payload}' not found "
                    f"(step '{step_name}')"
                ) from None
        else:  # pragma: no cover - load-time validation rejects this
            raise _CaptureError(
                f"capture '{var_name}' has unknown expression prefix '{prefix}'"
            )
        pending[var_name] = str(value)
    variables.update(pending)


async def _execute_capturing_step(
    step_def: dict[str, Any],
    dispatch: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]] | None,
    timeout: float,
    step_index: int,
    trace_id: str,
    step_id: str | None,
    variables: dict[str, str],
) -> dict[str, Any]:
    """Execute one step, resolving captured refs and applying its ``capture``.

    An undefined ``{{var}}`` reference fails the step before execution; a
    ``capture`` expression that does not match the (passed) step's output
    turns the step into a failure carrying the capture error.
    """
    try:
        resolved = _resolve_step_capture_refs(step_def, variables)
    except _UndefinedCaptureVariableError as exc:
        return _decorate_step_result(
            {
                "name": step_def["name"],
                "tool": step_def.get("tool")
                or step_def.get("command")
                or step_def.get("url", step_def.get("kind", "mcp")),
                "status": "failed",
                "detail": str(exc),
            },
            step_def,
            step_index,
            trace_id,
            0.0,
            step_id=step_id,
        )
    sr = await _execute_step_timed(
        resolved,
        dispatch,
        timeout,
        step_index,
        trace_id,
        step_id=step_id,
    )
    capture = step_def.get("capture")
    if capture and sr.get("status") == "passed":
        try:
            _apply_captures(capture, step_def, sr, variables)
        except _CaptureError as exc:
            sr = dict(sr)
            sr["status"] = "failed"
            sr["detail"] = str(exc)
    return sr


def _scenario_for_domain(scenario: dict[str, Any], domain: str) -> dict[str, Any]:
    """Deep-copy *scenario* with ``{{domain}}`` substituted in mcp step args.

    Substitution applies to ``kind: mcp`` steps only — ``kind: cli`` and
    ``kind: http`` steps ignore it (their ``command`` / ``url`` fields are
    never rewritten).  ``capture`` expressions are substituted for every kind
    (a capture pattern may name the matrix domain, #1126).  Covers the main
    ``steps`` plus ``cleanup_steps`` and per-step ``recovery_steps``.
    ``expect`` blocks are left untouched: assertions assert on behaviour,
    not on the substituted value.
    """
    scenario_d = copy.deepcopy(scenario)
    steps = [*scenario_d.get("steps", []), *scenario_d.get("cleanup_steps", [])]
    for step in steps:
        if "capture" in step:
            step["capture"] = _substitute_domain(step["capture"], domain)
        if step.get("kind", "mcp") == "mcp" and "arguments" in step:
            step["arguments"] = _substitute_domain(step["arguments"], domain)
        for rdef in step.get("recovery_steps", []) or []:
            if "capture" in rdef:
                rdef["capture"] = _substitute_domain(rdef["capture"], domain)
            if rdef.get("kind", "mcp") == "mcp" and "arguments" in rdef:
                rdef["arguments"] = _substitute_domain(rdef["arguments"], domain)
    return scenario_d


def _prefix_step_ids(step: dict[str, Any], prefix: str) -> None:
    """Scope a step's ``step_id`` (and nested recovery ids) to a matrix domain.

    TR-S-03: a matrix run concatenates one sub-run per domain, so identical
    per-domain ``step_id`` values would collide in the aggregate trace.
    Prefixing keeps every step identity unique across the whole run.
    """
    current = step.get("step_id")
    if current:
        step["step_id"] = f"{prefix}:{current}"
    for rec in step.get("recovery", []):
        _prefix_step_ids(rec, prefix)


def _attach_session_id(result: dict[str, Any], session_id: str) -> dict[str, Any]:
    """Stamp *session_id* on a scenario envelope and every one of its steps.

    TR-A-01: the session/action correlation id must reach every action, not
    just the envelope, so that querying the id reconstructs the full step
    sequence.  Covers the main steps, their nested recovery steps, cleanup
    steps and (for matrix runs) each per-domain sub-run.
    """
    result["session_id"] = session_id
    step_groups: list[list[dict[str, Any]]] = [result.get("steps", []) or []]
    cleanup = result.get("cleanup")
    if isinstance(cleanup, dict):
        step_groups.append(cleanup.get("steps", []) or [])
    matrix = result.get("matrix")
    if isinstance(matrix, dict):
        for sub in (matrix.get("per_domain") or {}).values():
            if isinstance(sub, dict):
                step_groups.append(sub.get("steps", []) or [])
    for steps in step_groups:
        for step in steps:
            step["session_id"] = session_id
            for rec in step.get("recovery", []) or []:
                rec["session_id"] = session_id
    return result


async def run_scenario(
    name: str,
    dispatch: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]],
    steps: list[int] | None = None,
    scenarios_dir: Path | None = None,
    timeout: float = 180.0,
    session_id: str | None = None,
) -> dict[str, Any]:
    """Execute a named validation scenario against the given dispatch function.

    Parameters
    ----------
    name:
        Scenario name (must match the ``name`` field of exactly one scenario file).
    dispatch:
        Async callable ``(tool_name, arguments) -> envelope dict``.
        The returned dict is expected to be a parsed JSON envelope
        ``{success, data}`` or ``{success, error}``.  Flat responses
        (e.g. from ``health_check``) are transparently normalised.
    steps:
        Optional list of 1-based step indices to run.  When provided, only
        those steps are executed; summary counts reflect only the executed
        steps.
    scenarios_dir:
        Directory to load scenarios from.  Defaults to the built-in
        ``scenarios/`` directory.
    timeout:
        Fallback per-step timeout in seconds (default 180).  The effective
        budget of each step is resolved step-level ``timeout_seconds`` →
        scenario-level ``timeout`` → this fallback; each step — including
        each cleanup step — may then run for at most its budget before it is
        reported as failed with a ``timed out after <budget>s`` detail.
        Applied per step, not as a whole-scenario budget: a scenario with
        N steps can run up to ~N×timeout.
    session_id:
        Optional session/action correlation id (TR-A-01).  When supplied (a
        suite run passes one id to every scenario), every step and the
        top-level envelope carry it, so one id reconstructs the full action
        sequence.  When omitted it defaults to this run's ``trace_id`` — a
        standalone run is itself a one-scenario session.

    Returns
    -------
    dict
        ``{"scenario", "description", "category", "pipeline_stage",
        "user_level", "pyramid_layer", "status", "summary", "steps",
        "trace_id", "session_id", ("cleanup"), ("unconfigured_reason")}``.
        When
        the scenario declares ``cleanup_steps``, they run after the main
        steps regardless of outcome (best-effort) and are reported under
        ``cleanup`` — they never influence ``status``.

        Issue #280 — domain-matrix scenarios (``matrix_domains`` non-empty)
        additionally return a ``matrix`` key ``{"domains": [...],
        "per_domain": {domain: sub-run envelope}}``; the top-level ``steps``
        are the concatenation of every sub-run's steps, each labelled with
        its ``domain``, and ``summary`` aggregates across sub-runs.  Status
        is ALL-or-nothing across sub-runs: any ``failed`` sub-run fails the
        scenario, otherwise any ``unconfigured`` sub-run makes it
        unconfigured.  Scenarios without the key are executed exactly once
        with no substitution and no ``matrix`` key — byte-identical to the
        pre-matrix harness.

        Every step result carries the per-step execution trace fields
        ``step_index`` (a run-unique integer), ``step_id`` (a stable unique
        string: ``"1"``, ``"1.recovery.1"``, ``"cleanup.1"`` — TR-S-03),
        ``duration`` (wall-clock seconds as a
        float, including recovery execution), ``arguments`` (the step's own
        arguments dict as invoked), and ``trace_id`` — one UUID per
        scenario run, shared by all steps of that run and surfaced on the
        top-level result under ``trace_id``.  ``llm_assert`` steps embed the
        judge observability (``model`` / ``tokens`` / ``duration``) in an
        ``llm_meta`` sub-dict while keeping the top-level ``llm_reason``.

        Steps that declare ``recovery_steps`` (issue #138) run them after
        a primary failure; the step keeps its ``failed`` status (its own
        assertion is not re-evaluated) and gains ``recovery`` /
        ``recovery_status`` / ``recovered``.  ``summary`` reports
        ``recovered`` (failed primaries that a recovery step fixed)
        separately from ``failed``.  Status stays ALL-or-nothing unless
        the scenario declares ``min_passing`` (int) or ``pass_ratio``
        (float), in which case it passes as soon as that many primary
        steps succeeded (passed or recovered); a met threshold passes even
        when another step is ``unconfigured`` (R-S-06), which remains
        counted in ``summary.unconfigured`` and is never a pass.  A broken
        scenario-leak guard surfaces a ``LEAK_SCAN_ERROR`` warning instead
        of being silently reported leak-free (R-S-07).

    Raises
    ------
    ValueError
        If *name* does not match any loaded scenario, or if a *steps* index
        is out of range.
    """
    trace_id = str(uuid.uuid4())
    session_id = session_id or trace_id
    scs = load_scenarios(scenarios_dir)
    scenario = next((sc for sc in scs if sc["name"] == name), None)

    if scenario is None:
        available = ", ".join(sorted(sc["name"] for sc in scs))
        raise ValueError(f"Unknown validation scenario: {name}. Available: {available}")

    # Scenario-level per-step timeout override (#203): long-running steps
    # such as enterprise-briefing generation exceed the 180s default.
    # Scenarios may declare a top-level ``timeout`` (seconds) to raise the
    # cap for every step in that scenario.
    timeout = float(scenario.get("timeout", timeout))

    requires_env: list[str] = scenario.get("requires_env", [])
    missing_env = [v for v in requires_env if not os.environ.get(v)]
    if missing_env:
        return _unconfigured_scenario_result(
            scenario,
            trace_id,
            (
                f"missing required env var(s): {', '.join(missing_env)}. "
                "Director User must configure these during onboarding "
                "(BYOK — see docs/dev/required-api-keys.md)."
            ),
            session_id=session_id,
        )

    # Precondition check: scenarios may declare required domains (fixes #120).
    # If the project config does not have one of the required domains, the
    # scenario reports unconfigured with the missing domain names instead of
    # failing every step with DomainNotFound.
    #
    # Issue #280: for matrix scenarios the effective required-domain set is
    # the union of the declared requires_domain and the matrix members — a
    # member domain that is not configured would fail every sub-run step with
    # DOMAIN_NOT_FOUND, so it gates as unconfigured up front, exactly like
    # requires_domain.
    requires_domain: list[str] = scenario.get("requires_domain", [])
    matrix_domains: list[str] = scenario.get("matrix_domains", [])
    if matrix_domains:
        requires_domain = list(dict.fromkeys(requires_domain + matrix_domains))
    if requires_domain:
        configured_domains = _configured_domain_names()
        missing_domains = [d for d in requires_domain if d not in configured_domains]
        if missing_domains:
            return _unconfigured_scenario_result(
                scenario,
                trace_id,
                (
                    f"missing required domain(s): {', '.join(missing_domains)}. "
                    "Run `autoinfo init --demo <domain>` or add_domain() to "
                    "configure them before running this scenario."
                ),
                session_id=session_id,
            )

    # Precondition check (fixes #157): scenarios may declare required HTTP
    # endpoints (e.g. the REST API server).  An unreachable endpoint means
    # the environment is not set up — report unconfigured, not failed.
    requires_http: list[str] = scenario.get("requires_http", [])
    unreachable = [u for u in requires_http if not _http_reachable(u)]
    if unreachable:
        return _unconfigured_scenario_result(
            scenario,
            trace_id,
            (
                f"required HTTP endpoint not reachable: {', '.join(unreachable)}. "
                "Start the service (e.g. uvicorn on port 8741) and re-run."
            ),
            session_id=session_id,
        )

    # Issue #280: domain-matrix parameterization.  When the scenario declares
    # matrix_domains, run one execution per member domain (deep-substituting
    # {{domain}} in mcp step arguments) and aggregate ALL-or-nothing.  Without
    # the key this is exactly one execution with zero substitution — the
    # pre-matrix behaviour.
    if not matrix_domains:
        result = await _execute_scenario(scenario, dispatch, steps, timeout, trace_id)
        return _attach_session_id(result, session_id)

    per_domain: dict[str, dict[str, Any]] = {}
    matrix_steps: list[dict[str, Any]] = []
    combined_counts = {"passed": 0, "failed": 0, "unconfigured": 0, "recovered": 0}
    artifacts: list[dict[str, Any]] | None = None
    warnings: list[str] = []
    cleanup: dict[str, Any] | None = None
    for domain in matrix_domains:
        sub = await _execute_scenario(
            _scenario_for_domain(scenario, domain),
            dispatch,
            steps,
            timeout,
            trace_id,
        )
        per_domain[domain] = sub
        for sr in sub["steps"]:
            labeled = copy.deepcopy(sr)
            labeled["domain"] = domain
            _prefix_step_ids(labeled, domain)
            matrix_steps.append(labeled)
        for key in combined_counts:
            combined_counts[key] += sub["summary"].get(key, 0)
        if sub.get("artifacts"):
            if artifacts is None:
                artifacts = []
            artifacts.extend(sub["artifacts"])
        if sub.get("warnings"):
            warnings.extend(sub["warnings"])
        if sub.get("cleanup"):
            if cleanup is None:
                cleanup = {
                    "summary": {
                        "passed": 0,
                        "failed": 0,
                        "unconfigured": 0,
                        "recovered": 0,
                        "total": 0,
                    },
                    "steps": [],
                }
            cleanup["steps"].extend(sub["cleanup"]["steps"])
            for key in cleanup["summary"]:
                cleanup["summary"][key] += sub["cleanup"]["summary"].get(key, 0)

    if any(sub["status"] == "failed" for sub in per_domain.values()):
        status = "failed"
    elif any(sub["status"] == "unconfigured" for sub in per_domain.values()):
        status = "unconfigured"
    else:
        status = "passed"

    matrix_result: dict[str, Any] = {
        "scenario": name,
        "description": scenario["description"],
        "category": scenario["category"],
        "pipeline_stage": scenario.get("pipeline_stage"),
        "user_level": scenario.get("user_level"),
        "pyramid_layer": scenario.get("pyramid_layer"),
        "status": status,
        "summary": {**combined_counts, "total": len(matrix_steps)},
        "steps": matrix_steps,
        "trace_id": trace_id,
        "matrix": {"domains": matrix_domains, "per_domain": per_domain},
    }
    if cleanup is not None:
        matrix_result["cleanup"] = cleanup
    if artifacts is not None:
        matrix_result["artifacts"] = artifacts
    if warnings:
        matrix_result["warnings"] = warnings
    for _key in ("regression", "regression_issue"):
        if _key in scenario:
            matrix_result[_key] = scenario[_key]

    return _attach_session_id(matrix_result, session_id)


async def _execute_scenario(
    scenario: dict[str, Any],
    dispatch: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]],
    steps: list[int] | None,
    timeout: float,
    trace_id: str,
) -> dict[str, Any]:
    """Run a single scenario dict against *dispatch* and build its envelope.

    Encapsulates step selection, execution, status derivation (including the
    ``min_passing`` / ``pass_ratio`` partial-pass policy), artifact
    collection, cleanup steps, the leak scan and the regression keys — the
    historic body of ``run_scenario``.  ``run_scenario`` calls this once for
    scenarios without ``matrix_domains`` (byte-identical envelope) and once
    per member domain for matrix scenarios; the matrix expansion itself lives
    in ``run_scenario``.
    """
    # Determine which steps to run
    if steps is not None:
        if not steps:
            raise ValueError("steps list must not be empty when provided")
        max_idx = len(scenario["steps"])
        for idx in steps:
            if idx < 1 or idx > max_idx:
                raise ValueError(
                    f"Step index {idx} out of range (1-{max_idx}) for scenario '{scenario['name']}'"
                )
        selected = [(idx, scenario["steps"][idx - 1]) for idx in steps]
    else:
        selected = [(i + 1, s) for i, s in enumerate(scenario["steps"])]

    step_results: list[dict[str, Any]] = []
    counts = {"passed": 0, "failed": 0, "unconfigured": 0, "recovered": 0}
    artifact_step_defs: list[dict[str, Any]] = []
    # TR-S-03: run-unique identity.  Main steps keep their 1-based position;
    # recovery/cleanup steps draw from this allocator so no two steps of the
    # run share a ``step_index``.
    identity = _StepIdentityAllocator(len(scenario["steps"]))
    # #1126: capture variables are scoped to this scenario execution.  A
    # matrix run calls ``_execute_scenario`` once per domain, so each sub-run
    # gets an isolated namespace (no cross-domain bleed).
    captured: dict[str, str] = {}

    for step_idx, step_def in selected:
        sr = await _execute_step_with_recovery(
            step_def,
            dispatch,
            timeout,
            step_idx,
            trace_id,
            step_id=str(step_idx),
            identity=identity,
            captured=captured,
        )
        _count_step_result(sr, counts)
        step_results.append(sr)
        # R-S-02: a primary step's ``collect_artifacts`` contributes patterns,
        # and so do any recovery steps that actually ran (the ``recovery`` key
        # is present iff the primary failed and recovery executed).
        artifact_step_defs.append(step_def)
        if sr.get("recovery"):
            artifact_step_defs.extend(step_def.get("recovery_steps") or [])

    # Status derivation (issue #138, R-S-06):
    # - Default (no threshold): ALL-or-nothing — any unrecovered step failure
    #   fails the scenario.  Steps that failed then recovered are counted as
    #   ``recovered``, not ``failed``, so a fully-recovered scenario passes.
    #   Existing scenarios declare no recovery_steps, so this branch is
    #   byte-for-byte the historic behavior for them.
    # - Partial policy: when ``min_passing`` (int) or ``pass_ratio`` (float)
    #   is declared, the scenario passes as soon as enough primary steps
    #   *succeeded* (passed or recovered) — e.g. 3/7 sources OK is a partial
    #   pass, not an overall failure.
    #   R-S-06 decision: a met threshold wins even when a step is
    #   ``unconfigured``.  The partial-pass policy exists for a legitimately
    #   environment-dependent subset; ``min_passing``/``pass_ratio`` are the
    #   author's explicit bar.  An ``unconfigured`` step is still never a pass
    #   — it stays counted in ``summary.unconfigured`` and in the per-step
    #   trace — but it no longer overrides a threshold the author declared
    #   sufficient (it merely cannot contribute toward the threshold).  When
    #   the threshold is *not* met, ``unconfigured`` still outranks ``failed``
    #   for the scenario verdict, matching the historic partial branch.
    status: str
    min_passing = scenario.get("min_passing")
    pass_ratio = scenario.get("pass_ratio")
    if min_passing is None and pass_ratio is None:
        if counts["failed"] > 0:
            status = "failed"
        elif counts["unconfigured"] > 0:
            status = "unconfigured"
        else:
            status = "passed"
    else:
        succeeded = counts["passed"] + counts["recovered"]
        total = counts["passed"] + counts["failed"] + counts["recovered"] + counts["unconfigured"]
        threshold_met = min_passing is not None and succeeded >= min_passing
        if not threshold_met and pass_ratio is not None:
            threshold_met = total > 0 and (succeeded / total) >= pass_ratio
        if threshold_met:
            status = "passed"
        elif counts["unconfigured"] > 0:
            status = "unconfigured"
        else:
            status = "failed"

    # --- collect_artifacts: gather real data files produced by the scenario ---
    # (fixes #123, #125). Scenarios may declare glob patterns; matching files
    # are collected BEFORE cleanup so they still exist on disk (self-cleaning
    # scenarios delete their own state, which would empty artifact globs).
    # Artifacts give the delivery layer real RAW/PROCESSED/KB data to package
    # for end-user quality review.
    artifacts: list[dict[str, Any]] | None = None
    collect_patterns: list[str] = []
    for source_def in [scenario, *artifact_step_defs]:
        for pattern in source_def.get("collect_artifacts", []) or []:
            if pattern not in collect_patterns:
                collect_patterns.append(pattern)
    if collect_patterns:
        artifacts = []
        for pattern in collect_patterns:
            for path in sorted(Path.cwd().glob(pattern)):
                # #192: never collect non-deliverable artifacts (rejected
                # KB promotion drafts under _failed/, coverage-matrix reports).
                if path.is_file() and not is_excluded_artifact(str(path)):
                    artifacts.append(
                        {
                            "pattern": pattern,
                            "path": str(path),
                            "size": path.stat().st_size,
                            "name": path.name,
                        }
                    )

    # --- cleanup_steps: always run after the main steps (best-effort) ----
    # Cleanup is executed regardless of the main steps' outcome so that
    # state-mutating scenarios can remove what they created even when a
    # middle step failed.  Cleanup results are reported separately and do
    # NOT influence the scenario status.  The unconfigured early-return
    # above skips cleanup because no step ran and no state was created.
    cleanup: dict[str, Any] | None = None
    cleanup_defs = scenario.get("cleanup_steps", [])
    if cleanup_defs:
        cleanup_results: list[dict[str, Any]] = []
        cleanup_counts = {"passed": 0, "failed": 0, "unconfigured": 0, "recovered": 0}
        for cleanup_no, step_def in enumerate(cleanup_defs, start=1):
            sr = await _execute_step_with_recovery(
                step_def,
                dispatch,
                timeout,
                identity.next_index(),
                trace_id,
                step_id=f"cleanup.{cleanup_no}",
                identity=identity,
                captured=captured,
            )
            _count_step_result(sr, cleanup_counts)
            cleanup_results.append(sr)
        cleanup = {
            "summary": {
                "passed": cleanup_counts["passed"],
                "failed": cleanup_counts["failed"],
                "unconfigured": cleanup_counts["unconfigured"],
                "recovered": cleanup_counts["recovered"],
                "total": len(cleanup_results),
            },
            "steps": cleanup_results,
        }
        cleanup.update(_cleanup_failure_summary(cleanup_results))

    result: dict[str, Any] = {
        "scenario": scenario["name"],
        "description": scenario["description"],
        "category": scenario["category"],
        "pipeline_stage": scenario.get("pipeline_stage"),
        "user_level": scenario.get("user_level"),
        "pyramid_layer": scenario.get("pyramid_layer"),
        "status": status,
        "summary": {
            "passed": counts["passed"],
            "failed": counts["failed"],
            "unconfigured": counts["unconfigured"],
            "recovered": counts["recovered"],
            "total": len(step_results),
        },
        "steps": step_results,
        "trace_id": trace_id,
    }
    if cleanup is not None:
        result["cleanup"] = cleanup
    if artifacts is not None:
        result["artifacts"] = artifacts
    # --- SCENARIO_LEAK guard (B-03): detect validation fixtures left in the
    # real KB.  Scenarios write entries under the reserved ``*.autoinfo.test``
    # hostname; any 01-Raw entry still carrying that hostname after cleanup
    # means a scenario leaked a fixture into the user's knowledge base.
    # Reported as a warning (never auto-deleted, never changes status).
    # R-S-07: a broken guard is NOT reported as "no leaks" — the swallowed
    # error is surfaced so the run is never silently mislabelled clean.
    warnings: list[str] = []
    if cleanup is not None and cleanup.get("cleanup_failed"):
        result["cleanup_failed"] = True
        failed_ids = ", ".join(str(s.get("step_id")) for s in cleanup["failed_steps"])
        warnings.append(
            f"CLEANUP_FAILED: {len(cleanup['failed_steps'])} cleanup step(s) failed "
            f"({failed_ids}); fixture state may remain on disk (#622)"
        )
    try:
        leaks = _scan_autoinfo_test_leaks()
    except LeakScanError as exc:
        warnings.append(
            f"LEAK_SCAN_ERROR: scenario leak guard could not inspect the KB "
            f"store ({exc}). Leak status is UNKNOWN (not clean); fix the KB "
            "store and re-run."
        )
    else:
        if leaks:
            warnings.append(
                "SCENARIO_LEAK: %d scenario fixture(s) left in 01-Raw: %s"
                % (len(leaks), ", ".join(leaks))
            )
            if cleanup is not None and cleanup.get("cleanup_failed"):
                cleanup["residuals"] = leaks
    if warnings:
        result["warnings"] = warnings
    for _key in ("regression", "regression_issue"):
        if _key in scenario:
            result[_key] = scenario[_key]

    return result
