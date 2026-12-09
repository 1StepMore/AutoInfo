from __future__ import annotations

"""Collect CLI — runs collection pipeline.

Usage::

    autoinfo collect --domain medical-research [--topic "IVF"] [--source pubmed] \\
        [--limit 20] [--dry-run] [--auto-process] [--json]
"""


import json  # noqa: E402
from typing import Any, Callable  # noqa: E402

import typer  # noqa: E402

from ._output import emit_if_global, fail_if_global, global_json  # noqa: E402

app = typer.Typer()


@app.callback(invoke_without_command=True)
def collect(
    domain: str = typer.Option(
        None,
        "--domain",
        help="Domain to collect for (mutually exclusive with --all)",
    ),
    all_domains: bool = typer.Option(
        False,
        "--all",
        "-A",
        help="Collect for all active domains",
    ),
    topic: str = typer.Option("", "--topic", help="Topic / search query filter"),
    source: list[str] | None = typer.Option(
        None,
        "--source",
        help="Source name filter (repeatable: --source pubmed --source rss)",
    ),
    limit: int = typer.Option(20, "--limit", min=1, help="Max items to collect per source"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Preview without storing"),
    auto_process: bool = typer.Option(
        False,
        "--auto-process",
        help="Run processing immediately after collection",
    ),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
    force_full: bool = typer.Option(
        False,
        "--force-full",
        "-f",
        help="Skip dedup/incremental logic — collect all items fresh",
    ),
    resume_from: str = typer.Option(
        None,
        "--resume-from",
        help=(
            "Checkpoint/resume mode for a long run: 'auto' skips sources "
            "already completed in the checkpoint; 'start' checkpoints a fresh "
            "run; or a source name to start at that source."
        ),
    ),
    force_enable: list[str] | None = typer.Option(
        None,
        "--force-enable",
        help=(
            "Collect a source even though its consecutive-failure history "
            "auto-disabled it (#665). Repeatable: --force-enable uspto "
            "--force-enable arXiv; comma lists are split."
        ),
    ),
) -> None:
    """Collect items from configured sources."""
    # -- Validate mutually exclusive flags ---------------------------------
    if all_domains and domain:
        fail_if_global(
            "ValidationError",
            "Cannot use --all with --domain. Use either --all to collect for all "
            "active domains or --domain to collect for a specific domain.",
        )
        typer.echo(
            "Error: Cannot use --all with --domain. Use either --all to collect "
            "for all active domains or --domain to collect for a specific domain.",
            err=True,
        )
        raise typer.Exit(code=1)

    if not all_domains and not domain:
        # #1051: missing required argument is a usage error (rc=2), not an environment error.
        fail_if_global(
            "ValidationError", "Either --domain or --all must be provided.", exit_code=2
        )
        typer.echo(
            "Error: Either --domain or --all must be provided.",
            err=True,
        )
        raise typer.Exit(code=2)

    # -- Parse source filter -----------------------------------------------
    # `--source` is a repeatable option (list[str]); each flag accumulates.
    # Comma-separated values inside a single flag are still split for
    # backward compatibility with the pre-#296 single-string behaviour.
    sources = None
    if source:
        sources = [s.strip() for entry in source for s in entry.split(",") if s.strip()]

    # `--force-enable` follows the same repeatable/comma convention (#665).
    force_enabled = None
    if force_enable:
        force_enabled = [s.strip() for entry in force_enable for s in entry.split(",") if s.strip()]

    try:
        from autoinfo.collect import run_collection

        # Live per-source progress lines (human-facing only). Skipped for
        # --json so the output stays pure JSON.
        progress_cb = None if (json_output or global_json()) else _make_progress_printer()

        if all_domains:
            # -- Multi-domain collection -----------------------------------
            from autoinfo.config import get_config_path, load_config

            config_path = get_config_path()
            if config_path is None:
                fail_if_global(
                    "ConfigNotFound",
                    "No configuration found. Run 'autoinfo init' first. "
                    "See docs/dev/required-api-keys.md for API key setup.",
                )
                typer.echo(
                    "Error: No configuration found. Run 'autoinfo init' first. See docs/dev/required-api-keys.md for API key setup.",  # noqa: E501
                    err=True,
                )
                raise typer.Exit(code=1)

            config = load_config(config_path)
            active_domains = [d.name for d in config.domains if d.active]

            if not active_domains:
                fail_if_global("EmptyResult", "No active domains found in configuration.")
                typer.echo("Error: No active domains found in configuration.", err=True)
                raise typer.Exit(code=1)

            results: list[dict[str, Any]] = []
            for dom in active_domains:
                if not global_json():
                    typer.echo(f"── Collecting for domain '{dom}' ──")
                run_kwargs: dict[str, Any] = dict(
                    domain=dom,
                    topic=topic,
                    sources=sources,
                    limit=limit,
                    dry_run=dry_run,
                    progress_cb=progress_cb,
                )
                if force_full:
                    run_kwargs["force_full"] = True
                if resume_from:
                    run_kwargs["resume_from"] = resume_from
                if force_enabled:
                    run_kwargs["force_enable"] = force_enabled
                dom_result = run_collection(**run_kwargs)
                results.append(dom_result)
                if not (json_output or global_json()):
                    _print_human(dom_result)
                    typer.echo("")

            # Aggregate summary
            aggregated = {
                "domains": results,
                "total_domains": len(results),
                "total_found": sum(r["total_found"] for r in results),
                "total_new": sum(r["total_new"] for r in results),
                "total_duration_s": round(sum(r["duration_s"] for r in results), 3),
                "dry_run": dry_run,
            }

            if json_output and not global_json():
                typer.echo(json.dumps(aggregated, ensure_ascii=False, indent=2))

            # -- Unknown / failed requested sources → non-zero exit (#296) --
            if sources:
                _check_requested_sources(results)

            # -- No source succeeded at all → non-zero exit (B14) ----------
            _fail_if_no_source_succeeded(results, dry_run=dry_run)

            # -- Optional: auto-process (across all domains) ---------------
            if auto_process and not dry_run:
                for dom_result in results:
                    if dom_result["total_new"] > 0:
                        if not global_json():
                            typer.echo(f"── Running auto-process for '{dom_result['domain']}' ──")
                        _run_auto_process(dom_result["domain"], topic)
                    elif not global_json():
                        typer.echo(
                            f"No new items for '{dom_result['domain']}' — skipping auto-process."
                        )

            if emit_if_global(aggregated):
                return

        else:
            # -- Single-domain collection (existing behavior) --------------
            single_run_kwargs: dict[str, Any] = dict(
                domain=domain,
                topic=topic,
                sources=sources,
                limit=limit,
                dry_run=dry_run,
                progress_cb=progress_cb,
            )
            if force_full:
                single_run_kwargs["force_full"] = True
            if resume_from:
                single_run_kwargs["resume_from"] = resume_from
            if force_enabled:
                single_run_kwargs["force_enable"] = force_enabled
            result = run_collection(**single_run_kwargs)

            # -- Output ----------------------------------------------------
            if not global_json():
                if json_output:
                    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
                else:
                    _print_human(result)

            # -- Unknown / failed requested sources → non-zero exit (#296) --
            if sources:
                _check_requested_sources([result])

            # -- No source succeeded at all → non-zero exit (B14) ----------
            _fail_if_no_source_succeeded([result], dry_run=dry_run)

            # -- Optional: auto-process ------------------------------------
            if auto_process and not dry_run:
                if result["total_new"] > 0:
                    if not global_json():
                        typer.echo("")
                        typer.echo("── Running auto-process ──")
                    _run_auto_process(domain, topic)
                elif not global_json():
                    typer.echo("")
                    typer.echo("No new items — skipping auto-process.")

            if emit_if_global(result):
                return

    except FileNotFoundError as exc:
        fail_if_global("NotFound", str(exc))
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1)
    except ValueError as exc:
        fail_if_global("ValidationError", str(exc))
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1)
    except ImportError as exc:
        fail_if_global("InternalError", f"collect module not available: {exc}")
        typer.echo(f"Error: collect module not available: {exc}", err=True)
        raise typer.Exit(code=1)

    if dry_run and not global_json():
        typer.echo("")
        typer.echo("ℹ Dry-run — no items were stored.")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _check_requested_sources(results: list[dict[str, Any]]) -> None:
    """Exit non-zero when explicitly requested sources were unknown or failed.

    Issue #296: a requested source that is missing from the domain config
    (``unknown_sources``) or that errored/skipped/was auto-disabled during
    collection must surface as a CLI failure — never a silent exit 0.  Only
    enforced when ``--source`` was provided (the caller guards on ``sources``).
    """
    unknown: list[str] = []
    failed: list[str] = []
    for res in results:
        domain_label = res.get("domain", "")
        for name in res.get("unknown_sources") or []:
            unknown.append(f"'{name}' (domain '{domain_label}')")
        for src in res.get("per_source", []):
            if src.get("status") in ("error", "skipped", "disabled_auto"):
                failed.append(f"'{src.get('source')}' (domain '{domain_label}')")

    if unknown:
        fail_if_global(
            "InvalidSourceId",
            f"requested source(s) not found in domain config: {', '.join(unknown)}",
        )
        typer.echo(
            f"Error: requested source(s) not found in domain config: {', '.join(unknown)}",
            err=True,
        )
        raise typer.Exit(code=1)
    if failed:
        fail_if_global(
            "CollectionFailed",
            f"requested source(s) failed during collection: {', '.join(failed)}",
        )
        typer.echo(
            f"Error: requested source(s) failed during collection: {', '.join(failed)}",
            err=True,
        )
        raise typer.Exit(code=1)


def _fail_if_no_source_succeeded(
    results: list[dict[str, Any]], *, dry_run: bool = False
) -> None:
    """Exit non-zero when every attempted source failed (B14).

    A run where no source succeeded at all is a broken collection, not a
    successful empty result — batch scripts that only read the exit code must
    see it as a failure.  ``success``/``partial`` count as success, ``error``
    as failure, and ``skipped``/``disabled_auto`` as unattempted (neither).
    Nothing is reported when any source succeeded, when no source was even
    attempted, or in dry-run mode.
    """
    if dry_run or any(res.get("dry_run") for res in results):
        return

    succeeded = 0
    failed = 0
    failed_domains: set[str] = set()
    for res in results:
        domain_label = res.get("domain", "")
        for src in res.get("per_source") or []:
            status = src.get("status")
            if status in ("success", "partial"):
                succeeded += 1
            elif status == "error":
                failed += 1
                failed_domains.add(domain_label)

    if succeeded == 0 and failed > 0:
        message = (
            f"no source succeeded ({failed} source(s) errored across "
            f"{len(failed_domains)} domain(s))"
        )
        fail_if_global("CollectionFailed", message)
        typer.echo(f"Error: {message}", err=True)
        raise typer.Exit(code=1)


def _count_notes(filtered: int, duplicate: int) -> str:
    notes = []
    if filtered:
        notes.append(f"{filtered} filtered")
    if duplicate:
        notes.append(f"{duplicate} dup-skipped")
    return f" ({', '.join(notes)})" if notes else ""


def _make_progress_printer() -> Callable[[Any], None]:
    """Return a callback printing a live per-source progress line.

    Called by ``run_collection`` as each source finishes, so the human sees
    progress during the run instead of only the final summary. Uses
    ``print(..., flush=True)`` so lines appear immediately.
    """
    icons = {
        "success": "✓",
        "partial": "⚠",
        "error": "✗",
        "skipped": "–",
        "disabled_auto": "⊘",
    }

    def _on_source_done(src_result: Any) -> None:
        icon = icons.get(src_result.status, "?")
        filtered = getattr(src_result, "items_filtered", 0) or 0
        duplicate = getattr(src_result, "items_duplicate", 0) or 0
        line = (
            f"  {icon} {src_result.source}: {src_result.items_new} new / "
            f"{src_result.items_found} found{_count_notes(filtered, duplicate)}"
        )
        print(f"{line} ({src_result.duration_s:.1f}s)", flush=True)

    return _on_source_done


def _print_human(result: dict[str, Any]) -> None:
    """Print a human-readable collection summary."""
    typer.echo(f"Collection {result['collection_id']} for domain '{result['domain']}'")
    typer.echo("")

    for src in result["per_source"]:
        status_icon = {
            "success": "✓",
            "partial": "⚠",
            "error": "✗",
            "skipped": "–",
            "disabled_auto": "⊘",
        }.get(src["status"], "?")

        filtered = src.get("items_filtered", 0) or 0
        duplicate = src.get("items_duplicate", 0) or 0
        line = (
            f"  {status_icon} {src['source']}: {src['items_new']} new / "
            f"{src['items_found']} found{_count_notes(filtered, duplicate)}"
        )
        typer.echo(f"{line} ({src['duration_s']:.1f}s)")

        for err in src.get("errors", []):
            typer.echo(f"      ↳ {err.get('message', 'unknown error')}", err=True)

    typer.echo("")
    resumed = result.get("resumed_skipped") or []
    if resumed:
        typer.echo(f"  – resumed: skipped {len(resumed)} completed source(s): {', '.join(resumed)}")
    typer.echo(
        f"Total: {result['total_new']} new items from {result['total_found']} found "
        f"in {result['duration_s']:.1f}s"
        f"{_count_notes(0, result.get('items_duplicate', 0) or 0)}"
    )


def _run_auto_process(domain: str, topic: str = "") -> None:
    """Call the processing pipeline after collection."""
    try:
        from autoinfo.process import run_processing

        proc_result = run_processing(domain=domain, topic=topic if topic else None)
        if global_json():
            return
        typer.echo(
            f"Processing: {proc_result.total_items} items → "
            f"{proc_result.passed_gates} passed G1-G3 → "
            f"{proc_result.kb_entries_created} KB entries created "
            f"({proc_result.duration_s:.1f}s)"
        )
        if proc_result.errors:
            typer.echo(f"  {len(proc_result.errors)} item(s) failed", err=True)
    except Exception as exc:
        if not global_json():
            typer.echo(f"Auto-process failed: {exc}", err=True)
