"""Post-restore validation CLI.

Implements the five checks from ``docs/dev/specs/ops-runbook.md`` §2.3:

1. SQLite integrity (``PRAGMA integrity_check``)
2. KB tier counts (recorded, no threshold)
3. No orphan Drafts (every Draft has a Raw parent)
4. System health (reuses :func:`autoinfo.doctor.run_doctor`)
5. Smoke test (KB search + deterministic digest render)

Usage::

    autoinfo validate-restore [--domain TEXT] [--json] [--db PATH] [--verbose]

Exit codes: ``0`` when no step failed, ``2`` when any step failed (``1`` is
reserved for usage/parameter errors, matching the rest of the CLI).
"""

from __future__ import annotations

import io
import json
import sqlite3
import traceback
from contextlib import closing, contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any, Callable, Iterator

import typer

from autoinfo import db
from autoinfo.config import get_config_path, load_config
from autoinfo.kb import _default_kb_base_path

app = typer.Typer()

StepResult = dict[str, Any]
StepFn = Callable[[], tuple[str, str]]

_TIERS = ("01-Raw", "02-Draft", "03-Wiki")


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _resolve_db_path(db_override: str | None) -> Path:
    """Resolve the KB database path.

    ``--db`` wins; otherwise reuse the same project-root resolution as
    :class:`autoinfo.kb.KBStore` (``<root>/knowledge`` -> ``<root>/autoinfo.db``)
    instead of inventing a second path scheme.
    """
    if db_override:
        return Path(db_override).expanduser()
    return _default_kb_base_path().parent / "autoinfo.db"


def _connect_readonly(db_path: Path) -> sqlite3.Connection:
    if not db_path.is_file():
        raise FileNotFoundError(f"database not found: {db_path}")
    return db.connect(db_path, readonly=True)


def _kb_table(conn: sqlite3.Connection) -> str:
    """Return the KB entries table name present in this database.

    The current schema uses ``entries``; the runbook SQL was written against
    an older ``kb_entries`` shape.  Supporting both keeps the command usable
    on restored databases from either generation.
    """
    names = {
        str(row[0])
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table', 'view')"
        ).fetchall()
    }
    for candidate in ("kb_entries", "entries"):
        if candidate in names:
            return candidate
    raise sqlite3.OperationalError("no KB entries table (kb_entries or entries) found")


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {str(row[1]) for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def _parent_ids(custom_fields: Any) -> list[str]:
    """Extract source Raw IDs from a Draft's ``custom_fields`` JSON."""
    if not custom_fields:
        return []
    try:
        data = json.loads(custom_fields) if isinstance(custom_fields, str) else custom_fields
    except (TypeError, ValueError):
        return []
    if not isinstance(data, dict):
        return []
    value = data.get("source_raw_ids", data.get("source_ids"))
    if isinstance(value, str):
        return [part.strip() for part in value.split(",") if part.strip()]
    if isinstance(value, list):
        return [str(part).strip() for part in value if str(part).strip()]
    return []


# ---------------------------------------------------------------------------
# The five steps
# ---------------------------------------------------------------------------


def _step_kb_integrity(db_path: Path) -> tuple[str, str]:
    with closing(_connect_readonly(db_path)) as conn:
        rows = [str(row[0]) for row in conn.execute("PRAGMA integrity_check").fetchall()]
    if rows == ["ok"]:
        return "pass", "PRAGMA integrity_check: ok"
    return "fail", "PRAGMA integrity_check: " + "; ".join(rows or ["(no result)"])


def _step_kb_counts(db_path: Path) -> tuple[str, str]:
    with closing(_connect_readonly(db_path)) as conn:
        table = _kb_table(conn)
        counts = {
            tier: int(
                conn.execute(f"SELECT COUNT(*) FROM {table} WHERE tier = ?", (tier,)).fetchone()[0]
            )
            for tier in _TIERS
        }
    detail = ", ".join(f"{tier}={counts[tier]}" for tier in _TIERS)
    return "pass", f"{table}: {detail}"


def _step_no_orphan_drafts(db_path: Path) -> tuple[str, str]:
    with closing(_connect_readonly(db_path)) as conn:
        table = _kb_table(conn)
        columns = _columns(conn, table)
        id_col = "id" if "id" in columns else "entry_id"

        if "draft_id" in columns:
            # Runbook SQL, adapted only for the table/id column names.
            count = int(
                conn.execute(
                    f"SELECT COUNT(*) FROM {table} e "
                    "WHERE tier = '02-Draft' "
                    f"AND e.{id_col} NOT IN "
                    f"(SELECT draft_id FROM {table} WHERE tier = '01-Raw')"
                ).fetchone()[0]
            )
        else:
            # Current schema keeps the parent Raw IDs in custom_fields.
            raw_ids = {
                str(row[0])
                for row in conn.execute(
                    f"SELECT {id_col} FROM {table} WHERE tier = '01-Raw'"
                ).fetchall()
            }
            drafts = conn.execute(
                f"SELECT {id_col}, custom_fields FROM {table} WHERE tier = '02-Draft'"
            ).fetchall()
            orphans = [
                str(entry_id)
                for entry_id, custom_fields in drafts
                if not _parent_ids(custom_fields)
                or any(parent not in raw_ids for parent in _parent_ids(custom_fields))
            ]
            count = len(orphans)

    if count == 0:
        return "pass", "orphan drafts: 0"
    return "fail", f"orphan drafts: {count}"


def _step_doctor() -> tuple[str, str]:
    # Reuse the real doctor checks; source HEAD probes are disabled so this
    # step never touches the network.
    from autoinfo.doctor import run_doctor

    result = run_doctor(probe_llm=False, probe_sources=False)
    critical: list[str] = []
    if result.get("python", {}).get("status") == "error":
        critical.append(f"python: {result['python'].get('version', '?')}")
    config = result.get("config", {})
    if config.get("status") == "error":
        errors = "; ".join(config.get("errors", [])) or "invalid configuration"
        critical.append(f"config: {errors}")

    llm_status = result.get("llm", {}).get("status", "unknown")
    if critical:
        return "fail", "critical check(s) failed: " + " | ".join(critical)
    return "pass", f"python=ok, config=ok, llm={llm_status} (not critical)"


def _resolve_domain(domain: str | None) -> str:
    if domain:
        return domain
    config_path = get_config_path()
    if config_path is None:
        raise ValueError("no configuration file found; pass --domain explicitly")
    config = load_config(config_path)
    for domain_config in config.domains:
        if domain_config.active:
            return domain_config.name
    raise ValueError("no active domain configured; pass --domain explicitly")


@contextmanager
def _kb_path_override(db_path: Path | None) -> Iterator[None]:
    """Point in-process KB consumers at ``--db`` for the smoke step.

    Both ``kb search`` and ``output digest`` resolve their store through
    ``autoinfo.kb._default_kb_base_path``.  Overriding that one resolver keeps
    the smoke test on the same database as steps 1-3 without duplicating the
    search/digest logic or adding a parallel path scheme.
    """
    if db_path is None:
        yield
        return
    import autoinfo.kb as kb_module

    original = kb_module._default_kb_base_path
    kb_module._default_kb_base_path = lambda: db_path.parent / "knowledge"
    try:
        yield
    finally:
        kb_module._default_kb_base_path = original


def _invoke_command(command: Any, args: list[str]) -> tuple[int, str]:
    """Run one click command in-process, capturing its output."""
    stdout = io.StringIO()
    stderr = io.StringIO()
    rc = 0
    try:
        with redirect_stdout(stdout), redirect_stderr(stderr):
            command.main(args=args, prog_name=command.name, standalone_mode=False)
    except SystemExit as exc:
        rc = int(exc.code) if isinstance(exc.code, int) else 1
    except Exception as exc:  # click Exit carries exit_code; real errors don't
        rc = int(getattr(exc, "exit_code", 1) or 1)
        stderr.write(f"{type(exc).__name__}: {exc}")

    text = "\n".join(
        part.strip() for part in (stdout.getvalue(), stderr.getvalue()) if part.strip()
    )
    if len(text) > 800:
        text = text[:800] + "..."
    return rc, text


def _click_subcommand(module_app: Any, name: str) -> Any:
    """Resolve a Typer subcommand to its underlying click command object.

    ``@app.command()`` returns the original Python function, so the function
    alone cannot be invoked with click arguments; the registered command
    object lives on the generated click group.
    """
    import typer.main

    group = typer.main.get_command(module_app)
    commands = getattr(group, "commands", {})
    if name not in commands:
        raise LookupError(f"CLI command '{name}' is not registered")
    return commands[name]


def _step_smoke(domain: str, db_override: Path | None) -> tuple[str, str]:
    import os

    # Keep the smoke step offline even though importing the output stack pulls
    # in LiteLLM, which otherwise fetches its remote model-cost map.
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")

    from autoinfo.cli.kb import app as kb_app
    from autoinfo.cli.output import app as output_app

    kb_search = _click_subcommand(kb_app, "search")
    output_digest = _click_subcommand(output_app, "digest")

    with _kb_path_override(db_override):
        search_rc, search_out = _invoke_command(
            kb_search, ["--query", "test", "--domain", domain]
        )
        digest_rc, digest_out = _invoke_command(
            output_digest, ["--domain", domain, "--period", "daily", "--dry-run"]
        )

    failures = []
    if search_rc != 0:
        failures.append(f"kb search rc={search_rc}: {search_out}")
    if digest_rc != 0:
        failures.append(f"output digest rc={digest_rc}: {digest_out}")
    if failures:
        return "fail", " | ".join(failures)
    return "pass", f"kb search rc=0, output digest rc=0 (domain={domain})"


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


def _run_step(number: int, name: str, fn: StepFn, *, verbose: bool) -> StepResult:
    try:
        status, detail = fn()
    except Exception as exc:
        status = "fail"
        detail = f"{type(exc).__name__}: {exc}"
        if verbose:
            detail += "\n" + traceback.format_exc()
    return {"step": number, "name": name, "status": status, "detail": detail}


def validate_restore_steps(
    *,
    db_path: Path | None = None,
    domain: str | None = None,
    verbose: bool = False,
) -> list[StepResult]:
    """Run the five runbook checks and return one result per step."""
    resolved_db = _resolve_db_path(str(db_path) if db_path is not None else None)
    # A ``--db`` override must also steer the in-process smoke commands; the
    # default path needs no override (the commands already resolve it).
    smoke_db = resolved_db if db_path is not None else None

    steps: list[tuple[str, StepFn]] = [
        ("kb-integrity", lambda: _step_kb_integrity(resolved_db)),
        ("kb-counts", lambda: _step_kb_counts(resolved_db)),
        ("no-orphan-drafts", lambda: _step_no_orphan_drafts(resolved_db)),
        ("doctor", _step_doctor),
        ("smoke", lambda: _step_smoke(_resolve_domain(domain), smoke_db)),
    ]
    return [
        _run_step(number, name, fn, verbose=verbose)
        for number, (name, fn) in enumerate(steps, start=1)
    ]


@app.callback(invoke_without_command=True)
def validate_restore(
    ctx: typer.Context,
    domain: str = typer.Option(
        None, "--domain", help="Domain for the smoke test (default: first active domain)"
    ),
    json_output: bool = typer.Option(False, "--json", help="Machine-readable JSON output"),
    db_path: str = typer.Option(
        None, "--db", help="KB database path (default: the configured project database)"
    ),
    verbose: bool = typer.Option(False, "--verbose", help="Include tracebacks for failed steps"),
) -> None:
    """Validate a restored database against the runbook's five checks."""
    json_output = json_output or bool((ctx.obj or {}).get("json"))
    results = validate_restore_steps(
        db_path=Path(db_path) if db_path else None,
        domain=domain,
        verbose=verbose,
    )
    overall = "fail" if any(step["status"] == "fail" for step in results) else "pass"

    if json_output:
        typer.echo(json.dumps({"status": overall, "steps": results}, indent=2, ensure_ascii=False))
    else:
        icons = {"pass": "✅", "fail": "❌", "skip": "–"}
        for step in results:
            icon = icons.get(step["status"], "?")
            typer.echo(f"  {icon} {step['step']}. {step['name']}: {step['status']}")
            if step["detail"]:
                for line in str(step["detail"]).splitlines():
                    typer.echo(f"       {line}")
        typer.echo("")
        typer.echo(f"  Overall: {overall}")

    if overall == "fail":
        raise typer.Exit(code=2)
