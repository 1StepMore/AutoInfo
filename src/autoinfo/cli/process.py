"""Process CLI — LLM extraction and quality gates pipeline.

Usage::

    autoinfo process --domain medical-research [--model deepseek/deepseek-chat] [--json]

Exit codes (#725): ``0`` all items processed successfully; ``1``
environment/config error (the run aborted — e.g. domain not found, invalid
config; fixing it never means retrying items); ``2`` partial dirty-data
failure (the run completed but some items failed or were blocked by the G0
schema-integrity gate — review the items, don't blindly rerun). Any non-zero
code still means "needs attention": schedulers keyed on ``rc == 0`` are
unaffected.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import typer

from autoinfo.llm import AGENT_ENGINE, BYOM_ANSWERS_ENV, BYOM_PLAN_ENV, LLM_ENGINE_ENV
from autoinfo.process import ProcessResult, credential_preflight_block, run_processing

from ._output import emit_if_global, fail_if_global  # noqa: E402

app = typer.Typer()

# Partial dirty-data failure (#725/#751): the run completed but ``result.errors``
# is non-empty or the G0 hard gate blocked items. Kept non-zero (rc == 0
# schedulers unchanged) while distinct from ``1`` so "review the data" is
# tellable apart from "fix the environment".
EXIT_PARTIAL_FAILURE = 2

# BYOM (#1310): engine=agent round ended with unanswered requests still in
# plan.jsonl — write answers and re-run the same command.
EXIT_PENDING = 4


@contextmanager
def _byom_env(
    engine: str | None,
    plan: str | None,
    answers: str | None,
) -> Iterator[None]:
    """Temporarily export BYOM engine/plan/answers env vars for the run."""
    keys = (LLM_ENGINE_ENV, BYOM_PLAN_ENV, BYOM_ANSWERS_ENV)
    previous = {k: os.environ.get(k) for k in keys}
    try:
        if engine is not None:
            resolved_engine = engine.strip().lower()
            if resolved_engine not in ("llm", "agent"):
                raise ValueError(f"Unknown --engine {engine!r}: expected 'llm' or 'agent'")
            os.environ[LLM_ENGINE_ENV] = resolved_engine
        effective_engine = os.environ.get(LLM_ENGINE_ENV, "").strip().lower() or AGENT_ENGINE
        byom_dir = Path.cwd() / ".autoinfo" / "byom"
        if plan is not None:
            os.environ[BYOM_PLAN_ENV] = plan
        elif effective_engine == "agent" and not os.environ.get(BYOM_PLAN_ENV, "").strip():
            os.environ[BYOM_PLAN_ENV] = str(byom_dir / "plan.jsonl")
        if answers is not None:
            os.environ[BYOM_ANSWERS_ENV] = answers
        elif (
            effective_engine == "agent"
            and not os.environ.get(BYOM_ANSWERS_ENV, "").strip()
        ):
            os.environ[BYOM_ANSWERS_ENV] = str(byom_dir / "answers.jsonl")
        yield
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


@app.callback(invoke_without_command=True)
def process(
    domain: str = typer.Option(..., "--domain", help="Domain to process"),
    topic: str | None = typer.Option(
        None,
        "--topic",
        help=(
            "Topic name whose keywords seed the G3 relevance gate. When "
            "omitted, G3 falls back to the union of all the domain's topic "
            "keywords."
        ),
    ),
    model: str = typer.Option(
        None, "--model", help="LLM model override (e.g. deepseek/deepseek-chat)"
    ),
    batch_size: int = typer.Option(
        0,
        "--batch-size",
        help="Process only N items per run (0 = all). Prevents MCP timeout on large collections.",
    ),
    check_factual: bool = typer.Option(
        False,
        "--check-factual",
        help="Run G4 factual consistency gate (LLM-based check of summary vs source)",
    ),
    check_translation: bool = typer.Option(
        False,
        "--check-translation",
        help="Run G5 translation accuracy gate (LLM-based check of translation vs source)",
    ),
    resume_from: str = typer.Option(
        None,
        "--resume-from",
        help=(
            "Checkpoint/resume mode: 'auto' resumes from the persisted "
            "processing cursor (skips already-processed items); 'start' "
            "clears the cursor and reprocesses from the beginning."
        ),
    ),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
    since_days: int = typer.Option(
        0,
        "--since-days",
        help="Only process items collected within the last N days (0 = no window).",
    ),
    newest_first: bool = typer.Option(
        False,
        "--newest-first",
        help="Process the newest cached items first instead of oldest-first.",
    ),
    engine: str | None = typer.Option(
        None,
        "--engine",
        help=(
            "LLM engine: 'agent' (default, BYOM: answer from --answers, "
            "record misses in --plan; exit 4 = pending) or 'llm' (live provider, "
            "requires the optional extra: pip install autoinfo[llm])."
        ),
    ),
    plan: str | None = typer.Option(
        None,
        "--plan",
        help=(
            "BYOM plan JSONL path for engine=agent "
            "(default: .autoinfo/byom/plan.jsonl)."
        ),
    ),
    answers: str | None = typer.Option(
        None,
        "--answers",
        help=(
            "BYOM answers JSONL path for engine=agent "
            "(default: .autoinfo/byom/answers.jsonl)."
        ),
    ),
) -> None:
    """Process collected items (LLM extraction, quality gates G1-G5, KB storage)."""
    try:
        # Fail-fast credential pre-flight (#1047): with no resolvable key every
        # item would retry the same dead credential.  Checked here, before the
        # pipeline, so run_processing keeps its exact signature for callers
        # that inject their own LLM path.
        with _byom_env(engine, plan, answers):
            blocked = credential_preflight_block(domain)
            result = (
                blocked
                if blocked is not None
                else run_processing(
                    domain=domain,
                    topic=topic,
                    model=model,
                    batch_size=batch_size,
                    check_factual=check_factual,
                    check_translation=check_translation,
                    resume_from=resume_from,
                    since_days=since_days,
                    newest_first=newest_first,
                )
            )
    except FileNotFoundError as exc:
        # Environment/config error (#725): run aborted → 1.
        fail_if_global("NotFound", str(exc))
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1)
    except ValueError as exc:
        # Environment/config error (#725): run aborted → 1.
        fail_if_global("ValidationError", str(exc))
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1)
    except Exception as exc:
        # Environment/config error (#725): run aborted → 1 (e.g. dead LLM
        # chain, missing dependency — retrying individual items cannot help).
        fail_if_global("InternalError", str(exc))
        typer.echo(f"Unexpected error: {exc}", err=True)
        raise typer.Exit(code=1)

    # -- Output -------------------------------------------------------------
    if result.total_items == 0:
        # Noop parity with MCP process_collection (server.py:673-678).
        noop = {
            "status": "noop",
            "total_items": 0,
            "message": (
                f"No cached items found for domain '{result.domain}'. Run collect_sources() first."
            ),
            "domain": result.domain,
        }
        if emit_if_global(noop):
            if result.errors or result.g0_blocked:
                # Partial dirty-data failure (#725/#751) → 2.
                raise typer.Exit(code=EXIT_PARTIAL_FAILURE)
            return
        if json_output:
            typer.echo(json.dumps(noop, ensure_ascii=False, indent=2))
            return
        _print_human(result)
    else:
        full = {
            "domain": result.domain,
            "total_items": result.total_items,
            "processed_count": result.processed_count,
            "remaining_count": result.remaining_count,
            "is_complete": result.is_complete,
            "passed_gates": result.passed_gates,
            "kb_entries_created": result.kb_entries_created,
            "usable_entries": result.usable_entries,
            "placeholders": result.placeholders,
            "degraded": result.degraded,
            "extraction_failed": result.extraction_failed,
            "errors": result.errors,
            "g0_blocked": result.g0_blocked,
            "credential_blocked": result.credential_blocked,
            "blocked_reason": result.blocked_reason,
            "pending": result.pending,
            "prov": result.prov,
            "duration_s": result.duration_s,
            "per_item_logs": result.per_item_logs,
        }
        if emit_if_global(full):
            if result.credential_blocked:
                # #1047: environment error (no usable LLM credential) → 1.
                raise typer.Exit(code=1)
            if result.pending:
                # BYOM (#1310): unanswered requests remain → 4.
                raise typer.Exit(code=EXIT_PENDING)
            if result.errors or result.g0_blocked:
                # Partial dirty-data failure (#725/#751) → 2.
                raise typer.Exit(code=EXIT_PARTIAL_FAILURE)
            return
        if json_output:
            typer.echo(json.dumps(full, ensure_ascii=False, indent=2))
        else:
            _print_human(result)

    if result.credential_blocked:
        # #1047: the run stopped before touching any item; that is an
        # environment error (rc 1), not dirty data (rc 2).
        raise typer.Exit(code=1)

    # BYOM (#1310): one line every engine=agent round; exit 4 = pending.
    if result.pending:
        if json_output:
            typer.echo(f"pending={result.pending}", err=True)
        else:
            typer.echo(f"pending={result.pending}")
        raise typer.Exit(code=EXIT_PENDING)

    # Partial dirty-data failure (#725): the run completed but some items
    # failed → exit 2, still non-zero (rc == 0 schedulers unaffected); the
    # code separates "review the data" from "fix the environment" (1).
    if result.errors or result.g0_blocked:
        raise typer.Exit(code=EXIT_PARTIAL_FAILURE)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _print_human(result: ProcessResult) -> None:
    """Print a human-readable processing summary."""
    if result.total_items == 0:
        typer.echo(f"No cached items found for domain '{result.domain}'.")
        return

    typer.echo(f"Processing domain: {result.domain}")
    typer.echo("")

    # Per-item progress
    for log in result.per_item_logs:
        status_icon = {
            "ok": "✓",
            "duplicate": "⚠",
            "error": "✗",
            "pending": "…",
        }.get(log.get("status", ""), "?")

        title = log.get("title", "?")[:72]
        item_id = log.get("item_id", "?")

        if log.get("status") == "error":
            typer.echo(
                f"  {status_icon} {item_id}: {title}",
                err=True,
            )
            typer.echo(f"      ↳ {log.get('error', 'unknown error')}", err=True)
        elif log.get("status") == "duplicate":
            typer.echo(
                f"  {status_icon} {item_id}: {title} "
                f"(duplicate, matched by {log.get('detail', '?')})"
            )
        else:
            score = log.get("g3_score", 0)
            dur = log.get("duration_s", 0)
            typer.echo(f"  {status_icon} {item_id}: {title} [score={score:.0f}, {dur:.2f}s]")

    # Summary line
    typer.echo("")
    if result.credential_blocked:
        # #1047: name the machine-readable block and what is needed, before
        # the summary numbers — "0 entries created" alone reads like a no-op.
        typer.echo(result.blocked_reason, err=True)
    summary_parts = [
        (
            f"Summary: {result.total_items} items → "
            f"{result.passed_gates} passed G1-G3 → "
            f"{result.usable_entries} usable KB entries + "
            f"{result.placeholders} placeholder(s) "
            f"({result.duration_s:.1f}s)"
        )
        if result.placeholders
        else (
            f"Summary: {result.total_items} items → "
            f"{result.passed_gates} passed G1-G3 → "
            f"{result.kb_entries_created} KB entries created "
            f"({result.duration_s:.1f}s)"
        )
    ]
    if result.degraded:
        summary_parts.append(
            f"\n  ⚠ {result.degraded} item(s) degraded "
            "(G3 fell back to lexical scoring)"
        )
    if result.errors:
        # #1047 part B (option 1, Owner-approved 2026-12-09): failed items are
        # still stored with an empty summary and marked processed, so the
        # headline numbers alone read like success ("69 KB entries created").
        # Keep the storage trade-off, say what the entries actually are.
        failed = len(result.errors)
        if result.placeholders:
            summary_parts.append(
                f"\n  ⚠ {result.placeholders} item(s) have no usable summary "
                "(stored as empty-summary placeholders)"
            )
        elif result.kb_entries_created == 0:
            summary_parts.append(
                f"\n  ⚠ 0 usable entries ({failed} failed; stored as "
                "empty-summary placeholders)"
            )
        else:
            summary_parts.append(
                f"\n  ⚠ {failed} item(s) have no usable summary (stored as "
                "empty-summary placeholders)"
            )
        summary_parts.append(
            "\n    → once the cause is fixed, re-run with: "
            "autoinfo process --resume-from start"
        )
    if not result.is_complete:
        summary_parts.append(
            f"\n  Batch progress: {result.processed_count} processed, "
            f"{result.remaining_count} remaining (incomplete)"
        )
    typer.echo("".join(summary_parts))

    if result.errors:
        summary = f"  {len(result.errors)} item(s) failed processing"
        typer.echo(summary, err=True)
    if result.g0_blocked:
        typer.echo(
            f"  {result.g0_blocked} item(s) blocked by G0 schema integrity",
            err=True,
        )
