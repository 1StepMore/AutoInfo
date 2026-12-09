"""#1047 part B (option 1, Owner-approved 2026-12-09): failed items stay stored.

The storage trade-off is deliberate — an item whose LLM extraction came back
empty is still written to the KB with an empty summary, and the ledger marks it
processed so a later run does not duplicate it. What must not happen is the
headline numbers reading like success: ``69 KB entries created`` next to
``68 item(s) failed processing`` is what an agent sees, and it looks done.

These tests pin the human-readable wording for all three shapes of a run:
every item failed, some items failed, nothing failed.
"""

from __future__ import annotations

from unittest.mock import patch

from typer.testing import CliRunner

from autoinfo.cli.process import app as process_app
from autoinfo.process import ProcessResult

runner = CliRunner()


def _result(**kwargs: object) -> ProcessResult:
    base: dict[str, object] = {
        "domain": "medical-research",
        "total_items": 3,
        "processed_count": 3,
        "remaining_count": 0,
        "is_complete": True,
        "duration_s": 1.0,
    }
    base.update(kwargs)
    return ProcessResult(**base)  # type: ignore[arg-type]


def _invoke(result: ProcessResult):
    with (
        patch("autoinfo.cli.process.credential_preflight_block", return_value=None),
        patch("autoinfo.cli.process.run_processing", return_value=result),
    ):
        return runner.invoke(process_app, ["--domain", "medical-research"])


def test_every_item_failed_says_they_are_placeholders() -> None:
    res = _invoke(
        _result(
            total_items=69,
            passed_gates=0,
            kb_entries_created=0,
            extraction_failed=69,
            errors=[{"item": "i", "error": "no credential"} for _ in range(69)],
        )
    )

    assert res.exit_code == 2, res.output
    out = res.output
    # The number is still there, but it is no longer the whole story.
    assert "0 KB entries created" in out
    assert "0 usable entries (69 failed" in out
    assert "empty-summary placeholders" in out
    assert "autoinfo process --resume-from start" in out


def test_partial_failure_names_the_unusable_items() -> None:
    """2 real entries + 1 placeholder must not read as "2 created, done"."""
    res = _invoke(
        _result(
            total_items=3,
            passed_gates=2,
            kb_entries_created=2,
            extraction_failed=1,
            errors=[{"item": "item-3", "error": "llm exploded"}],
        )
    )

    assert res.exit_code == 2, res.output
    out = res.output
    assert "2 KB entries created" in out
    assert "1 item(s) have no usable summary" in out
    assert "empty-summary placeholders" in out
    assert "autoinfo process --resume-from start" in out


def test_clean_run_gets_no_placeholder_wording() -> None:
    """A run with no failures must stay quiet — no resume hint, no warning."""
    res = _invoke(_result(total_items=3, passed_gates=3, kb_entries_created=3))

    assert res.exit_code == 0, res.output
    out = res.output
    assert "3 KB entries created" in out
    assert "usable" not in out
    assert "placeholder" not in out
    assert "--resume-from" not in out
