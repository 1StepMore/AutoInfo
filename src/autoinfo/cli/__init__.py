"""AutoInfo CLI entry point."""

from __future__ import annotations

import sys
from collections.abc import Sequence
from importlib.metadata import version as _dist_version
from typing import Any

import typer
from typer.core import TyperGroup

from autoinfo.dotenv import load_user_env
from autoinfo.mcp.errors import ErrorCode

from . import (
    agent_callback,
    alert_rules,
    audit,
    billing,
    cefr,
    clean,
    collect,
    cost,
    cron,
    doctor,
    domain,
    email,
    enduser,
    import_kb,
    kb,
    keywords,
    knowledge,
    mvp,
    output,
    portal,
    process,
    query_collected,
    serve,
    sources,
    status,
    summaries,
    topics,
    trace,
    validate,
    validate_restore,
    validation,
)
from . import (
    gov as gov_module,
)
from ._output import (
    detect_global_json,
    emit_error_envelope,
    is_usage_error,
    set_global_json,
)

# Import init function directly (not as typer app — single-command module)
from .init import init as init_func


class _EnvelopeGroup(TyperGroup):
    """Root group that turns every global ``--json`` error into the envelope (T-S-07/#242a).

    Without this seam, a usage error (Click prints its usage block and exits
    2) or an uncaught exception exits with **empty stdout**, so a
    ``--json`` consumer cannot parse the failure.  Two detection paths are
    needed because ``Group.invoke`` resolves the command *before* the root
    callback runs:

    * subcommand usage errors (callback already ran → ContextVar ``True``),
    * unknown top-level commands and bad group-level flags (callback never ran
      → the argv leading-scan detects ``--json``).

    ``standalone_mode=False`` suppresses Click's own error printing so the
    exception propagates here; when the flag is absent the call is delegated
    untouched, preserving the historical human-facing usage output and exit
    codes.
    """

    def main(
        self,
        args: Sequence[str] | None = None,
        prog_name: str | None = None,
        complete_var: str | None = None,
        standalone_mode: bool = True,
        windows_expand_args: bool = True,
        **extra: Any,
    ) -> Any:
        argv = list(args) if args is not None else list(sys.argv[1:])
        if not detect_global_json(argv):
            return super().main(
                args=args,
                prog_name=prog_name,
                complete_var=complete_var,
                standalone_mode=standalone_mode,
                windows_expand_args=windows_expand_args,
                **extra,
            )

        set_global_json(True)
        try:
            result = super().main(
                args=args,
                prog_name=prog_name,
                complete_var=complete_var,
                standalone_mode=False,
                windows_expand_args=windows_expand_args,
                **extra,
            )
        except SystemExit:
            # _EnvelopeExit / Click's own sys.exit — preserve the exit code.
            raise
        except BaseException as exc:
            usage = is_usage_error(exc)
            code = ErrorCode.VALIDATION_ERROR if usage else ErrorCode.INTERNAL_ERROR
            emit_error_envelope(code.value, str(exc) or type(exc).__name__)
            raise SystemExit(2 if usage else 1) from exc
        # With standalone_mode=False an explicit Exit surfaces as its code.
        if isinstance(result, int) and result != 0:
            raise SystemExit(result)
        return result


app = typer.Typer(
    name="autoinfo",
    help=(
        "Universal information tracking and knowledge base platform. "
        "Thin shell: 9 visible human-facing entries; all 31 registered groups "
        "remain callable by name."
    ),
    no_args_is_help=True,
    cls=_EnvelopeGroup,
)


def _installed_version() -> str:
    """Installed distribution version (never the source VERSION file)."""
    return _dist_version("autoinfo")


def _print_version() -> None:
    typer.echo(f"autoinfo {_installed_version()}")


def _version_callback(value: bool) -> None:
    if value:
        _print_version()
        raise typer.Exit()


@app.callback()
def main(
    ctx: typer.Context,
    json: bool = typer.Option(False, "--json", help="Enable JSON output"),
    version: bool = typer.Option(
        False,
        "--version",
        is_eager=True,
        expose_value=False,
        callback=_version_callback,
        help="Show the installed autoinfo version and exit",
    ),
) -> None:
    """AutoInfo CLI — collect, process, and manage your information."""
    load_user_env()
    ctx.obj = {"json": json}
    set_global_json(json)


@app.command(name="version", help="Show the installed autoinfo version")
def version() -> None:
    """Print ``autoinfo <version>`` and exit."""
    _print_version()


# Thin shell (B3): default `--help` advertises only the 9 human-facing
# entries (commands init/serve/version + groups doctor/collect/process/status/
# kb/output).  Every other group below is registered with hidden=True: it is
# still callable by name for old scripts, it is just not advertised.  Nothing
# is unregistered, so the derived `cli_groups` fact stays 31.

# Register subcommand modules as top-level commands
app.command()(init_func)
# Governance thin forward (T04): a single passthrough command, NOT a sub-app —
# keeps the derived cli_groups fact at 31 and forwards argv verbatim to the
# only entry point, `python -m autoinfo.gov`.
app.command(
    name="gov",
    hidden=True,
    context_settings={"allow_extra_args": True, "ignore_unknown_options": True},
    help="Governance verbs (thin forward to `python -m autoinfo.gov`)",
)(gov_module.gov)
app.add_typer(doctor.app, name="doctor")
app.add_typer(
    collect.app,
    name="collect",
    help="Collect content from configured sources for a domain",
)
app.add_typer(
    process.app,
    name="process",
    help="Process collected items with LLM extraction and quality gates",
)
app.add_typer(status.app, name="status", help="Show collection and processing status overview")
app.add_typer(
    sources.app,
    name="sources",
    help="Manage source configurations for domains",
    hidden=True,
)
app.add_typer(
    topics.app,
    name="topics",
    help="Manage topics and keywords for domains",
    hidden=True,
)
app.add_typer(
    topics.topic_group_app,
    name="topic-group",
    help="Manage topic groups (MCP topic_group_add/remove parity)",
    hidden=True,
)
app.add_typer(
    domain.app,
    name="domain",
    help="Manage domains (add, remove, list, activate, deactivate)",
    hidden=True,
)
app.add_typer(audit.app, name="audit", hidden=True)
app.add_typer(billing.app, name="billing", hidden=True)
app.add_typer(kb.app, name="kb")
app.add_typer(
    output.app,
    name="output",
    help="Generate digests, reports, tutorials, presentations, and exports",
)
app.add_typer(
    cefr.app,
    name="cefr",
    help="Classify text by CEFR reading level (EN/ZH/JA)",
    hidden=True,
)
app.add_typer(clean.app, name="clean", hidden=True)
app.add_typer(email.app, name="email", help="Send email digests via SMTP", hidden=True)
app.add_typer(cron.app, name="cron", hidden=True)
app.add_typer(
    summaries.app,
    name="summaries",
    help="Browse and manage collected summaries",
    hidden=True,
)
app.add_typer(
    keywords.app,
    name="keywords",
    help="Manage per-domain keyword lifecycle",
    hidden=True,
)
app.add_typer(knowledge.knowledge_app, name="knowledge", hidden=True)
app.add_typer(cost.app, name="cost", hidden=True)
app.add_typer(enduser.app, name="enduser", hidden=True)
app.add_typer(portal.app, name="portal", hidden=True)
app.add_typer(trace.app, name="trace", hidden=True)
app.add_typer(
    validate.app,
    name="validate",
    help="Run the full-matrix acceptance executor + regression guard (#331/#332)",
    hidden=True,
)
app.add_typer(
    validate_restore.app,
    name="validate-restore",
    help="Validate a restored database against the runbook's five checks",
    hidden=True,
)
app.add_typer(
    validation.app,
    name="validation",
    help="Browse the validation scenario library (list_validation_scenarios parity)",
    hidden=True,
)
app.add_typer(
    import_kb.app,
    name="import-kb",
    help="Import entries into the KB (01-Raw) — mirrors MCP import_kb",
    hidden=True,
)
app.add_typer(
    query_collected.app,
    name="query-collected",
    help="Q&A over collected content (FTS5 + LLM) — mirrors MCP query_collected",
    hidden=True,
)
app.add_typer(
    alert_rules.app,
    name="alert-rules",
    help="Manage alert rules — mirrors MCP add/get/remove_alert_rule",
    hidden=True,
)
app.add_typer(
    agent_callback.app,
    name="agent-callback",
    help="Manage agent push callbacks — mirrors MCP set/list/remove_agent_callback",
    hidden=True,
)
app.command(
    name="serve",
    help=(
        "Run the AutoInfo MCP server over stdio "
        "('autoinfo serve --agent' = read-only 4-tool mode)"
    ),
)(serve.serve)
app.add_typer(
    mvp.app,
    name="mvp",
    help="Concierge MVP pilots: provision and list paying pilot users (mvp init/list)",
    hidden=True,
)

if __name__ == "__main__":
    app()
