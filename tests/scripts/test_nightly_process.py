"""Tests for the backlog-triggered nightly process stage (#554, #596)."""

from __future__ import annotations

import json
import logging
import sqlite3
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import nightly_process as np  # noqa: E402


def _seed_domain(tmp_path: Path, domain: str = "alpha", count: int = 10) -> None:
    domain_dir = tmp_path / "domains" / domain
    domain_dir.mkdir(parents=True)
    (domain_dir / "sources.yaml").write_text("sources: []\n", encoding="utf-8")

    cache_dir = tmp_path / "collections" / domain / "source" / "2026-10-21"
    cache_dir.mkdir(parents=True)
    for index in range(count):
        (cache_dir / f"{index:03d}.json").write_text(json.dumps({"id": index}), encoding="utf-8")
    # Bookkeeping files must not count as backlog.
    (cache_dir / "_runs.json").write_text("{}", encoding="utf-8")
    failed = cache_dir / "_failed"
    failed.mkdir()
    (failed / "broken.json").write_text("{}", encoding="utf-8")


def _seed_progress(tmp_path: Path, domain: str = "alpha", last: int = 0, total: int = 0) -> None:
    conn = sqlite3.connect(tmp_path / "autoinfo.db")
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS processing_progress ("
            "domain TEXT PRIMARY KEY, "
            "last_processed_index INTEGER NOT NULL DEFAULT 0, "
            "total_items INTEGER NOT NULL DEFAULT 0)"
        )
        conn.execute(
            "INSERT OR REPLACE INTO processing_progress "
            "(domain, last_processed_index, total_items) VALUES (?, ?, ?)",
            (domain, last, total),
        )
        conn.commit()
    finally:
        conn.close()


def _args(tmp_path: Path, *extra: str) -> list[str]:
    return [
        "--domains-dir",
        str(tmp_path / "domains"),
        "--collections",
        str(tmp_path / "collections"),
        "--db",
        str(tmp_path / "autoinfo.db"),
        "--repo",
        str(tmp_path),
        # Existing tests pin the pre-#722 threshold semantics; dynamic-mode
        # behaviour is covered explicitly by the #722 tests below.
        "--min-backlog-mode",
        "fixed",
        *extra,
    ]


def _read_report(tmp_path: Path) -> dict:
    report_path = tmp_path / "report.json"
    return json.loads(report_path.read_text(encoding="utf-8"))


class _FakeClock:
    """Monotonic stand-in so budget arithmetic is deterministic in tests."""

    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_below_threshold_skips(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=6)
    calls: list[str] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request.domain)
        return 0, 0.1

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
    )

    assert rc == 0
    assert calls == []
    report = _read_report(tmp_path)
    assert report["domains"][0]["backlog"] == 6
    assert report["domains"][0]["action"] == "skip"
    assert report["summary"]["selected"] == 0


def test_at_threshold_runs_and_writes_reports(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        _seed_ledger(tmp_path / "autoinfo.db", "alpha", completed=1, incomplete=0)
        return 0, 1.5

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--timeout",
            "30",
            "--json-out",
            str(tmp_path / "report.json"),
            "--md-out",
            str(tmp_path / "report.md"),
        ),
        runner=runner,
    )

    assert rc == 0
    assert calls == [np.ProcessRequest("alpha", tmp_path, 30, 10)]
    report = _read_report(tmp_path)
    assert report["domains"][0]["action"] == "run"
    assert report["domains"][0]["exit_code"] == 0
    assert report["domains"][0]["budget_s"] == 30.0
    assert report["domains"][0]["batch_size"] == 10
    assert report["summary"] == {
        "domains": 1,
        "selected": 1,
        "executed": 1,
        "failed": 0,
        "skipped": 0,
        "skipped_budget": 0,
        "stalled": 0,
        "budget_exhausted": False,
    }
    assert (
        "| alpha | 10 | 0 | 10 | 10 | run | fixed | 30.0 | 10 | 0 | 1.5 |"
        in (tmp_path / "report.md").read_text(encoding="utf-8")
    )


def test_progress_reduces_backlog(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=30)
    _seed_progress(tmp_path, last=25, total=30)
    calls: list[str] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request.domain)
        return 0, 0.1

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
    )

    assert rc == 0
    assert calls == []
    report = _read_report(tmp_path)
    assert report["domains"][0]["processed_count"] == 25
    assert report["domains"][0]["backlog"] == 5
    assert report["domains"][0]["action"] == "skip"


def test_missing_progress_table_means_full_backlog(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=12)
    conn = sqlite3.connect(tmp_path / "autoinfo.db")
    try:
        conn.execute("CREATE TABLE unrelated (id INTEGER)")
        conn.commit()
    finally:
        conn.close()

    calls: list[str] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request.domain)
        return 0, 0.1

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
    )

    assert rc == 0
    assert calls == ["alpha"]
    assert _read_report(tmp_path)["domains"][0]["processed_count"] == 0


def test_process_failure_returns_1(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        return 1, 2.0

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
    )

    assert rc == 1
    report = _read_report(tmp_path)
    assert report["domains"][0]["exit_code"] == 1
    assert report["summary"]["failed"] == 1


def test_dry_run_does_not_execute(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    calls: list[str] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request.domain)
        return 0, 0.1

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--dry-run",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
    )

    assert rc == 0
    assert calls == []
    report = _read_report(tmp_path)
    assert report["domains"][0]["action"] == "would_run"
    assert report["summary"]["executed"] == 0


def test_fair_share_derives_batch_and_timeout(tmp_path: Path) -> None:
    _seed_domain(tmp_path, domain="alpha", count=10)
    _seed_domain(tmp_path, domain="beta", count=10)
    clock = _FakeClock()
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        clock.advance(10)
        return 0, 10.0

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--max-seconds",
            "240",
            "--seconds-per-item",
            "40",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
        clock=clock,
    )

    assert rc == 0
    # 240 s shared by two due domains -> 120 s each, 120 // 40 = 3 items.
    assert calls[0] == np.ProcessRequest("alpha", tmp_path, 120, 3)
    # The second domain gets the remainder (230 s) as the only pending domain.
    assert calls[1].domain == "beta"
    assert calls[1].timeout_s == 230
    assert calls[1].batch_size == 5


def test_budget_defers_domain_then_runs_last(tmp_path: Path) -> None:
    _seed_domain(tmp_path, domain="alpha", count=10)
    _seed_domain(tmp_path, domain="beta", count=10)
    clock = _FakeClock()
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        clock.advance(60)
        return 0, 60.0

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--max-seconds",
            "60",
            "--seconds-per-item",
            "40",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
        clock=clock,
    )

    assert rc == 0
    report = _read_report(tmp_path)
    actions = [row["action"] for row in report["domains"]]
    # alpha's 30 s share cannot fit one 40 s item, so it is deferred; beta then
    # gets the full budget as the only pending domain.
    assert actions == ["skipped_budget", "run"]
    assert calls == [np.ProcessRequest("beta", tmp_path, 60, 1)]
    assert report["summary"]["skipped_budget"] == 1
    assert report["summary"]["budget_exhausted"] is True


def test_budget_exhausted_skips_everything(tmp_path: Path) -> None:
    _seed_domain(tmp_path, domain="alpha", count=10)
    _seed_domain(tmp_path, domain="beta", count=10)

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        raise AssertionError("no domain should run under an exhausted budget")

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--max-seconds",
            "30",
            "--seconds-per-item",
            "40",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
        clock=_FakeClock(),
    )

    assert rc == 0
    report = _read_report(tmp_path)
    assert [row["action"] for row in report["domains"]] == [
        "skipped_budget",
        "skipped_budget",
    ]
    assert report["summary"]["selected"] == 0
    assert report["summary"]["skipped_budget"] == 2
    assert report["summary"]["budget_exhausted"] is True


def test_explicit_batch_size_passes_through(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        return 0, 1.0

    rc = np.main(
        _args(tmp_path, "--min-backlog", "10", "--batch-size", "7"),
        runner=runner,
        clock=_FakeClock(),
    )

    assert rc == 0
    assert calls == [np.ProcessRequest("alpha", tmp_path, 2400, 7)]


def test_unlimited_budget_disables_batching(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        return 0, 1.0

    rc = np.main(
        _args(tmp_path, "--min-backlog", "10", "--max-seconds", "0", "--timeout", "30"),
        runner=runner,
        clock=_FakeClock(),
    )

    assert rc == 0
    # 0 disables the budget: no derived batch cap, legacy per-domain timeout.
    assert calls == [np.ProcessRequest("alpha", tmp_path, 30, 0)]


def test_dry_run_reports_budget_and_batch(tmp_path: Path) -> None:
    _seed_domain(tmp_path, domain="alpha", count=10)
    _seed_domain(tmp_path, domain="beta", count=10)
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        return 0, 0.1

    rc = np.main(
        _args(
            tmp_path,
            "--dry-run",
            "--min-backlog",
            "10",
            "--max-seconds",
            "240",
            "--seconds-per-item",
            "40",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
        clock=_FakeClock(),
    )

    assert rc == 0
    assert calls == []
    report = _read_report(tmp_path)
    assert [row["action"] for row in report["domains"]] == ["would_run", "would_run"]
    assert [(row["budget_s"], row["batch_size"]) for row in report["domains"]] == [
        (120.0, 3),
        (120.0, 3),
    ]
    assert report["summary"]["executed"] == 0


def test_derived_batch_capped_by_backlog(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        return 0, 1.0

    rc = np.main(
        _args(tmp_path, "--min-backlog", "10", "--max-seconds", "2000", "--seconds-per-item", "40"),
        runner=runner,
        clock=_FakeClock(),
    )

    assert rc == 0
    # The budget would allow 50 items; the backlog is the real cap.
    assert calls[0].batch_size == 10


# ===================================================================
# AutoInfo#596 / BACKLOG B7 — item-id cursor
# ===================================================================


def _seed_id_cache(tmp_path: Path, ids: list[str], domain: str = "alpha") -> None:
    """Seed ``collections/<domain>/source/<date>/<id>.json`` cache files."""
    cache_dir = tmp_path / "collections" / domain / "source" / "2026-10-21"
    cache_dir.mkdir(parents=True, exist_ok=True)
    for item_id in ids:
        (cache_dir / f"{item_id}.json").write_text(
            json.dumps(
                {
                    "id": item_id,
                    "source_name": "source",
                    "source_type": "api",
                    "source_platform": "source",
                    "source_url": f"https://example.com/{item_id}",
                    "title": f"Title {item_id}",
                    "content": f"Content for {item_id}.",
                    "content_type": "text",
                    "collected_at": "2026-10-21T10:00:00Z",
                    "language": "en",
                    "domain": domain,
                    "topic_tags": [],
                    "quality_tier": 1,
                    "raw_data": {},
                }
            ),
            encoding="utf-8",
        )


def _all_pass_gates() -> dict:
    from autoinfo.quality import QualityResult

    return {
        "G1-SourceAuthority": QualityResult(
            gate_name="G1-SourceAuthority",
            passed=True,
            score=1.0,
            details={"quality_tier": 1, "source_name": "source"},
        ),
        "G2-Dedup": QualityResult(
            gate_name="G2-Dedup",
            passed=True,
            score=1.0,
            details={"is_duplicate": False, "matched_by": None},
        ),
        "G3-RelevanceScoring": QualityResult(
            gate_name="G3-RelevanceScoring",
            passed=True,
            score=80.0,
            details={"hidden": False},
        ),
    }


def test_cursor_survives_item_count_change(tmp_path: Path, monkeypatch) -> None:
    """Growing the cache no longer resets the cursor (AutoInfo#596 / B7).

    Seed 10 cached items and run a batch that consumes all of them; then add
    3 more (10 → 13) and run again.  The second run must process exactly the
    3 new ids, never re-process the 10 already-done ones, and complete.
    """
    from unittest.mock import MagicMock

    from autoinfo import process as proc
    from autoinfo.kb import KBStore
    from autoinfo.llm import LLMExtractor
    from autoinfo.models import ExtractionResult, KBEntry

    # Isolate the progress DB inside tmp_path (process resolves it from cwd).
    monkeypatch.setattr(proc, "_get_progress_db_path", lambda: tmp_path / "autoinfo.db")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("AUTOINFO_CONFIG", raising=False)

    domain = "alpha"
    first_ids = [f"item-{i:03d}" for i in range(10)]
    _seed_id_cache(tmp_path, first_ids, domain=domain)

    processed: list[str] = []

    def track(item, **kwargs):
        processed.append(item.id)
        return ExtractionResult(
            item_id=item.id,
            title=item.title,
            tl_dr="summary",
            key_points=["p"],
            entities=[],
            relevance_score=80.0,
        )

    entry = KBEntry(entry_id="e", title="t", domain=domain)
    store = MagicMock(spec=KBStore)
    store.store_entry.return_value = entry
    store.list_entries.return_value = []

    monkeypatch.setattr(LLMExtractor, "extract", MagicMock(side_effect=track))
    monkeypatch.setattr(proc, "run_quality_gates", MagicMock(return_value=_all_pass_gates()))
    monkeypatch.setattr(proc, "KBStore", MagicMock(return_value=store))

    # Round 1 — the whole 10-item cache.
    r1 = proc.run_processing(domain, batch_size=100)
    assert r1.total_items == 10
    assert r1.processed_count == 10
    assert r1.is_complete is True
    assert sorted(processed) == sorted(first_ids)

    # The ledger is the anchor: 10 ids recorded.
    assert proc._read_processed_ids(domain) == set(first_ids)
    assert np.read_processed_count(tmp_path / "autoinfo.db", domain) == 10

    # Round 2 — collect adds 3 new items (total 10 → 13).
    new_ids = [f"item-{i:03d}" for i in range(10, 13)]
    _seed_id_cache(tmp_path, new_ids, domain=domain)
    processed.clear()

    r2 = proc.run_processing(domain, batch_size=100)
    assert r2.total_items == 13
    # ... but the cursor does NOT reset: only the 3 new ids are processed.
    assert r2.processed_count == 3
    assert r2.is_complete is True
    assert sorted(processed) == sorted(new_ids)
    assert proc._read_processed_ids(domain) == set(first_ids) | set(new_ids)
    assert np.read_processed_count(tmp_path / "autoinfo.db", domain) == 13


def test_cursor_read_processed_count_prefers_ledger(tmp_path: Path) -> None:
    """``read_processed_count`` reads the id ledger, not the legacy column."""
    db_path = tmp_path / "autoinfo.db"
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "CREATE TABLE processing_progress ("
            "domain TEXT PRIMARY KEY, last_processed_index INTEGER NOT NULL DEFAULT 0, "
            "total_items INTEGER NOT NULL DEFAULT 0)"
        )
        conn.execute(
            "INSERT INTO processing_progress (domain, last_processed_index, total_items) "
            "VALUES ('alpha', 3, 3)"
        )
        conn.execute(
            "CREATE TABLE processing_items ("
            "domain TEXT NOT NULL, item_id TEXT NOT NULL, processed_at TEXT NOT NULL, "
            "PRIMARY KEY (domain, item_id))"
        )
        conn.executemany(
            "INSERT INTO processing_items (domain, item_id, processed_at) VALUES ('alpha', ?, ?)",
            [(f"i{n}", "2026-10-21T00:00:00+00:00") for n in range(7)],
        )

        conn.commit()
    finally:
        conn.close()

    # The ledger wins over the stale legacy column.
    assert np.read_processed_count(db_path, "alpha") == 7
    # Unknown domains fall back to 0 (original "unavailable => 0" contract).
    assert np.read_processed_count(db_path, "beta") == 0


def _seed_ledger(
    db_path: Path,
    domain: str,
    completed: int,
    incomplete: int,
    ids: list[str] | None = None,
) -> None:
    """Seed the ledger.  *ids* lets a test use the real cache stems (#734)."""
    if ids is None:
        done_ids = [f"done-{i}" for i in range(completed)]
        pending_ids = [f"placeholder-{i}" for i in range(incomplete)]
    else:
        done_ids = list(ids[:completed])
        pending_ids = list(ids[completed : completed + incomplete])
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS processing_items ("
            "domain TEXT NOT NULL, item_id TEXT NOT NULL, processed_at TEXT, "
            "PRIMARY KEY (domain, item_id))"
        )
        conn.executemany(
            "INSERT OR REPLACE INTO processing_items VALUES (?, ?, ?)",
            [(domain, item_id, "2026-10-30T18:32:30+00:00") for item_id in done_ids]
            + [(domain, item_id, None) for item_id in pending_ids],
        )
        conn.commit()
    finally:
        conn.close()


def test_read_processed_count_ignores_unfinished_rows(tmp_path: Path) -> None:
    db_path = tmp_path / "autoinfo.db"
    _seed_ledger(db_path, "alpha", completed=7, incomplete=23)
    assert np.read_processed_count(db_path, "alpha") == 7


def test_unfinished_rows_keep_domain_due(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=30)
    # Real stems: 30 cached files, 7 finished, 23 unfinished rows that must not
    # count as processed (#722), and the backlog is the set difference (#734).
    _seed_ledger(
        tmp_path / "autoinfo.db",
        "alpha",
        completed=7,
        incomplete=23,
        ids=[f"{index:03d}" for index in range(30)],
    )
    calls: list[str] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request.domain)
        return 0, 0.1

    rc = np.main(
        _args(tmp_path, "--min-backlog", "20", "--json-out", str(tmp_path / "report.json")),
        runner=runner,
    )

    assert rc == 0
    assert calls == ["alpha"]
    row = _read_report(tmp_path)["domains"][0]
    assert row["processed_count"] == 7
    assert row["backlog"] == 23
    assert row["action"] == "run"


def test_run_without_ledger_advance_is_reported_stalled(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _seed_domain(tmp_path, count=10)

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        return 0, 1.0

    with caplog.at_level(logging.WARNING, logger="autoinfo.nightly_process"):
        rc = np.main(
            _args(tmp_path, "--min-backlog", "10", "--json-out", str(tmp_path / "report.json")),
            runner=runner,
        )

    assert rc == 0
    report = _read_report(tmp_path)
    row = report["domains"][0]
    assert row["processed_delta"] == 0
    assert row["stalled"] is True
    assert report["summary"]["stalled"] == 1
    assert any("stalled" in record.getMessage().lower() for record in caplog.records)


def test_run_that_advances_the_ledger_is_not_stalled(tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    db_path = tmp_path / "autoinfo.db"

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        _seed_ledger(db_path, "alpha", completed=1, incomplete=0)
        return 0, 1.0

    rc = np.main(
        _args(tmp_path, "--min-backlog", "10", "--json-out", str(tmp_path / "report.json")),
        runner=runner,
    )

    assert rc == 0
    report = _read_report(tmp_path)
    row = report["domains"][0]
    assert row["processed_delta"] == 1
    assert row["stalled"] is False
    assert report["summary"]["stalled"] == 0


# ===================================================================
# AutoInfo#596 root cause 3 — freshness window + newest-first
# ===================================================================


def _seed_dated_cache(
    tmp_path: Path, date_name: str, ids: list[str], domain: str = "alpha"
) -> None:
    """Seed ``collections/<domain>/source/<date_name>/<id>.json`` cache files."""
    cache_dir = tmp_path / "collections" / domain / "source" / date_name
    cache_dir.mkdir(parents=True, exist_ok=True)
    for item_id in ids:
        (cache_dir / f"{item_id}.json").write_text(json.dumps({"id": item_id}), encoding="utf-8")


def test_since_days_and_newest_first_reach_request(tmp_path: Path) -> None:
    from tests._freshness import fresh_date

    _seed_domain(tmp_path)
    _seed_dated_cache(tmp_path, fresh_date(1), [f"new-{i:03d}" for i in range(10)])
    calls: list[np.ProcessRequest] = []

    def runner(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        return 0, 1.0

    rc = np.main(
        _args(
            tmp_path,
            "--min-backlog",
            "10",
            "--since-days",
            "7",
            "--newest-first",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=runner,
        clock=_FakeClock(),
    )

    assert rc == 0
    assert calls == [np.ProcessRequest("alpha", tmp_path, 2400, 10, 7, True)]
    row = _read_report(tmp_path)["domains"][0]
    assert row["since_days"] == 7
    assert row["newest_first"] is True


def test_run_process_forwards_window_flags(tmp_path: Path) -> None:
    recorded: list[list[str]] = []

    class _Completed:
        returncode = 0

    def fake_run(cmd: list[str], **kwargs: object) -> _Completed:
        recorded.append(cmd)
        return _Completed()

    original = np.subprocess.run
    np.subprocess.run = fake_run  # type: ignore[assignment]
    try:
        np._run_process(np.ProcessRequest("alpha", tmp_path, 30, 0, 7, True))
        np._run_process(np.ProcessRequest("alpha", tmp_path, 30, 0))
    finally:
        np.subprocess.run = original  # type: ignore[assignment]

    assert recorded[0][-3:] == ["--since-days", "7", "--newest-first"]
    assert "--since-days" not in recorded[1]
    assert "--newest-first" not in recorded[1]


def test_count_cached_items_applies_window_to_date_dirs(tmp_path: Path) -> None:
    from tests._freshness import fresh_date

    _seed_dated_cache(tmp_path, "2020-01-01", ["old-a", "old-b"])
    _seed_dated_cache(tmp_path, fresh_date(1), ["new-a", "new-b", "new-c"])
    _seed_dated_cache(tmp_path, "not-a-date", ["misc-a"])
    collections = tmp_path / "collections"

    assert np.count_cached_items(collections, "alpha") == 6
    assert np.count_cached_items(collections, "alpha", since_days=7) == 4


# ===================================================================
# AutoInfo#734 — backlog as a set difference against the id ledger
# ===================================================================


def _seed_domain_config(tmp_path: Path, domain: str = "alpha") -> None:
    domain_dir = tmp_path / "domains" / domain
    domain_dir.mkdir(parents=True, exist_ok=True)
    (domain_dir / "sources.yaml").write_text("sources: []\n", encoding="utf-8")


def _seed_ledger_items(tmp_path: Path, item_ids: list[str], domain: str = "alpha") -> None:
    """Seed the ``processing_items`` ledger with *item_ids* for one domain."""
    conn = sqlite3.connect(tmp_path / "autoinfo.db")
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS processing_items ("
            "domain TEXT NOT NULL, item_id TEXT NOT NULL, processed_at TEXT NOT NULL, "
            "PRIMARY KEY (domain, item_id))"
        )
        conn.executemany(
            "INSERT OR REPLACE INTO processing_items (domain, item_id, processed_at) "
            "VALUES (?, ?, ?)",
            [(domain, item_id, "2026-10-21T00:00:00+00:00") for item_id in item_ids],
        )
        conn.commit()
    finally:
        conn.close()


def test_unprocessed_is_set_difference_not_window_minus_ledger(tmp_path: Path) -> None:
    """40 cached files with 74 unrelated ledger rows -> backlog 40, not 0."""
    _seed_domain_config(tmp_path)
    window_ids = [f"cache-{i:03d}" for i in range(40)]
    _seed_dated_cache(tmp_path, "2026-10-21", window_ids)
    _seed_ledger_items(tmp_path, [f"ledger-{i:03d}" for i in range(74)])

    collections = tmp_path / "collections"
    assert np.count_unprocessed_items(collections, tmp_path / "autoinfo.db", "alpha") == 40
    # The legacy subtraction would have produced max(0, 40 - 74) == 0.
    assert np.count_cached_items(collections, "alpha") - 74 <= 0

    rc = np.main(
        _args(
            tmp_path,
            "--dry-run",
            "--json-out",
            str(tmp_path / "report.json"),
        ),
        runner=lambda request: (_ for _ in ()).throw(AssertionError("dry run")),
        clock=_FakeClock(),
    )

    assert rc == 0
    row = _read_report(tmp_path)["domains"][0]
    assert (row["cached_items"], row["processed_count"], row["backlog"]) == (40, 74, 40)


def test_unprocessed_excludes_ids_already_in_ledger(tmp_path: Path) -> None:
    """12 of the 40 window ids are in the ledger -> 28 remain."""
    _seed_domain_config(tmp_path)
    window_ids = [f"cache-{i:03d}" for i in range(40)]
    _seed_dated_cache(tmp_path, "2026-10-21", window_ids)
    _seed_ledger_items(tmp_path, window_ids[:12])

    assert (
        np.count_unprocessed_items(tmp_path / "collections", tmp_path / "autoinfo.db", "alpha")
        == 28
    )


def test_unprocessed_honours_since_days_window(tmp_path: Path) -> None:
    """Files under a date dir older than the cutoff are not counted."""
    from tests._freshness import fresh_date

    _seed_domain_config(tmp_path)
    _seed_dated_cache(tmp_path, "2020-01-01", [f"old-{i}" for i in range(5)])
    _seed_dated_cache(tmp_path, fresh_date(1), [f"new-{i}" for i in range(3)])
    _seed_ledger_items(tmp_path, ["ledger-only"])

    collections = tmp_path / "collections"
    db_path = tmp_path / "autoinfo.db"
    assert np.count_unprocessed_items(collections, db_path, "alpha") == 8
    assert np.count_unprocessed_items(collections, db_path, "alpha", since_days=7) == 3


def test_unprocessed_missing_db_returns_none_and_falls_back(tmp_path: Path) -> None:
    """No DB -> None, and ``main`` keeps the legacy ``cached - processed`` math."""
    _seed_domain_config(tmp_path)
    _seed_dated_cache(tmp_path, "2026-10-21", [f"cache-{i:03d}" for i in range(12)])

    db_path = tmp_path / "autoinfo.db"
    assert not db_path.exists()
    assert np.count_unprocessed_items(tmp_path / "collections", db_path, "alpha") is None

    rc = np.main(
        _args(tmp_path, "--dry-run", "--json-out", str(tmp_path / "report.json")),
        runner=lambda request: (_ for _ in ()).throw(AssertionError("dry run")),
        clock=_FakeClock(),
    )

    assert rc == 0
    row = _read_report(tmp_path)["domains"][0]
    # Legacy fallback: cached (12) - processed (0).
    assert (row["cached_items"], row["processed_count"], row["backlog"]) == (12, 0, 12)


# ===================================================================
# AutoInfo#722 / BACKLOG B15 — dynamic threshold + low-volume floor
# ===================================================================


def _seed_entries_recent(
    db_path: Path, domain: str = "alpha", count: int = 0, days_ago: int = 0
) -> None:
    """Seed ``entries`` rows with a recent ``created_at`` timestamp."""
    from datetime import datetime, timedelta, timezone

    stamp = (datetime.now(timezone.utc) - timedelta(days=days_ago)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS entries ("
            "entry_id TEXT PRIMARY KEY, domain TEXT, created_at TEXT)"
        )
        conn.executemany(
            "INSERT OR REPLACE INTO entries (entry_id, domain, created_at) "
            "VALUES (?, ?, ?)",
            [(f"entry-{days_ago}-{i}", domain, stamp) for i in range(count)],
        )
        conn.commit()
    finally:
        conn.close()


def _seed_last_processed(
    db_path: Path, domain: str = "alpha", days_ago: int = 0, item_id: str = "ledger-only"
) -> None:
    """Seed one completed ledger row whose ``processed_at`` is *days_ago* old."""
    from datetime import datetime, timedelta, timezone

    stamp = (datetime.now(timezone.utc) - timedelta(days=days_ago)).isoformat()
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS processing_items ("
            "domain TEXT NOT NULL, item_id TEXT NOT NULL, processed_at TEXT NOT NULL, "
            "PRIMARY KEY (domain, item_id))"
        )
        conn.execute(
            "INSERT OR REPLACE INTO processing_items (domain, item_id, processed_at) "
            "VALUES (?, ?, ?)",
            (domain, item_id, stamp),
        )
        conn.commit()
    finally:
        conn.close()


def _dry_run_row(tmp_path: Path, *extra: str) -> dict:
    rc = np.main(
        _args(
            tmp_path,
            "--dry-run",
            "--json-out",
            str(tmp_path / "report.json"),
            *extra,
        ),
        runner=lambda request: (_ for _ in ()).throw(AssertionError("dry run")),
        clock=_FakeClock(),
    )
    assert rc == 0
    return _read_report(tmp_path)["domains"][0]


def test_dynamic_mode_scales_threshold_to_daily_average(tmp_path: Path) -> None:
    """8 backlog runs because the 7-day average is 2, below the fixed 20."""
    _seed_domain(tmp_path, count=8)
    _seed_entries_recent(tmp_path / "autoinfo.db", count=14, days_ago=1)

    row = _dry_run_row(
        tmp_path,
        "--min-backlog",
        "20",
        "--min-backlog-mode",
        "dynamic",
    )

    assert (row["backlog"], row["min_backlog_effective"]) == (8, 2)
    assert (row["action"], row["action_reason"]) == ("would_run", "backlog_ok")


def test_dynamic_floor_forces_stale_low_volume_domain(tmp_path: Path) -> None:
    """3 backlog runs despite a threshold of 10 because last run was 3 days ago."""
    _seed_domain(tmp_path, count=3)
    _seed_entries_recent(tmp_path / "autoinfo.db", count=70, days_ago=1)
    _seed_last_processed(tmp_path / "autoinfo.db", days_ago=3)

    row = _dry_run_row(
        tmp_path,
        "--min-backlog",
        "20",
        "--min-backlog-mode",
        "dynamic",
    )

    assert (row["backlog"], row["min_backlog_effective"]) == (3, 10)
    assert (row["action"], row["action_reason"]) == ("would_run", "floor_forced")


def test_dynamic_below_threshold_stays_skipped(tmp_path: Path) -> None:
    """1 backlog with a fresh last run stays below the dynamic threshold."""
    _seed_domain(tmp_path, count=1)
    _seed_entries_recent(tmp_path / "autoinfo.db", count=70, days_ago=1)
    _seed_last_processed(tmp_path / "autoinfo.db", days_ago=1)

    row = _dry_run_row(
        tmp_path,
        "--min-backlog",
        "20",
        "--min-backlog-mode",
        "dynamic",
    )

    assert (row["backlog"], row["min_backlog_effective"]) == (1, 10)
    assert (row["action"], row["action_reason"]) == ("skip", "dynamic_below")


def test_fixed_mode_preserves_old_threshold(tmp_path: Path) -> None:
    """Same seeds as the floor test, but fixed mode must still skip."""
    _seed_domain(tmp_path, count=3)
    _seed_entries_recent(tmp_path / "autoinfo.db", count=70, days_ago=1)
    _seed_last_processed(tmp_path / "autoinfo.db", days_ago=3)

    row = _dry_run_row(
        tmp_path,
        "--min-backlog",
        "10",
        "--min-backlog-mode",
        "fixed",
    )

    assert (row["backlog"], row["min_backlog_effective"]) == (3, 10)
    assert (row["action"], row["action_reason"]) == ("skip", "fixed")


def test_daily_rate_prefers_processing_items_created_at(tmp_path: Path) -> None:
    """The ledger column wins over ``entries.created_at`` when present."""
    from datetime import datetime, timedelta, timezone

    db_path = tmp_path / "autoinfo.db"
    stamp = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "CREATE TABLE processing_items ("
            "domain TEXT NOT NULL, item_id TEXT NOT NULL, processed_at TEXT, "
            "created_at TEXT, PRIMARY KEY (domain, item_id))"
        )
        conn.executemany(
            "INSERT INTO processing_items (domain, item_id, processed_at, created_at) "
            "VALUES ('alpha', ?, ?, ?)",
            [(f"i{n}", stamp, stamp) for n in range(7)],
        )
        conn.commit()
    finally:
        conn.close()
    _seed_entries_recent(db_path, count=70, days_ago=1)

    # 7 ledger rows / 7 days == 1.0, not the 10.0 entries fallback.
    assert np.read_daily_new_rate(db_path, "alpha") == 1.0


# ===================================================================
# AutoInfo#1329 — BYOM agent answers loop wired into nightly_process
# ===================================================================


def test_default_engine_is_agent_and_routes_to_byom(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    calls: list[np.ProcessRequest] = []

    def fake_byom(request: np.ProcessRequest, **kwargs: object) -> tuple[int, float]:
        calls.append(request)
        return 0, 2.0

    def fail_legacy(request: np.ProcessRequest) -> tuple[int, float]:
        raise AssertionError("legacy _run_process must not be used for engine=agent")

    monkeypatch.setattr(np, "_run_byom", fake_byom)
    monkeypatch.setattr(np, "_run_process", fail_legacy)

    rc = np.main(
        _args(tmp_path, "--min-backlog", "10", "--json-out", str(tmp_path / "report.json"))
    )

    assert rc == 0
    assert [c.domain for c in calls] == ["alpha"]
    report = _read_report(tmp_path)
    assert report["engine"] == "agent"
    assert report["domains"][0]["exit_code"] == 0


def test_llm_engine_keeps_legacy_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _seed_domain(tmp_path, count=10)
    calls: list[np.ProcessRequest] = []

    def fake_legacy(request: np.ProcessRequest) -> tuple[int, float]:
        calls.append(request)
        return 0, 1.0

    def fail_byom(request: np.ProcessRequest, **kwargs: object) -> tuple[int, float]:
        raise AssertionError("BYOM loop must not be used for engine=llm")

    monkeypatch.setattr(np, "_run_process", fake_legacy)
    monkeypatch.setattr(np, "_run_byom", fail_byom)

    rc = np.main(
        _args(
            tmp_path,
            "--engine",
            "llm",
            "--min-backlog",
            "10",
            "--json-out",
            str(tmp_path / "report.json"),
        )
    )

    assert rc == 0
    assert [c.domain for c in calls] == ["alpha"]
    assert _read_report(tmp_path)["engine"] == "llm"


def test_legacy_runner_passes_engine_llm(tmp_path: Path) -> None:
    recorded: list[list[str]] = []

    class _Completed:
        returncode = 0

    def fake_run(cmd: list[str], **kwargs: object) -> _Completed:
        recorded.append(cmd)
        return _Completed()

    original = np.subprocess.run
    np.subprocess.run = fake_run  # type: ignore[assignment]
    try:
        np._run_process(np.ProcessRequest("alpha", tmp_path, 30, 3, 7, True))
    finally:
        np.subprocess.run = original  # type: ignore[assignment]

    cmd = recorded[0]
    assert cmd[cmd.index("--engine") + 1] == "llm"


def test_run_byom_invokes_loop_with_domain_paths(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import byom_loop

    captured: dict[str, object] = {}

    def fake_loop(domain: str, sandbox: Path, **kwargs: object) -> dict[str, object]:
        captured["domain"] = domain
        captured["sandbox"] = sandbox
        captured.update(kwargs)
        return {"rc": 4, "duration_s": 3.5}

    monkeypatch.setattr(byom_loop, "run_byom_loop", fake_loop)

    rc, duration = np._run_byom(
        np.ProcessRequest("alpha", tmp_path, 60, 5, 7, True),
        max_rounds=3,
        model="m1",
        harness="deveco",
    )

    assert (rc, duration) == (4, 3.5)
    assert captured["domain"] == "alpha"
    assert captured["sandbox"] == tmp_path.resolve()
    assert captured["plan"] == tmp_path.resolve() / ".autoinfo" / "byom" / "alpha-plan.jsonl"
    assert captured["answers"] == tmp_path.resolve() / ".autoinfo" / "byom" / "alpha-answers.jsonl"
    assert captured["extra_args"] == [
        "--resume-from", "auto", "--batch-size", "5", "--since-days", "7", "--newest-first"
    ]
    assert captured["max_rounds"] == 3
    assert captured["model"] == "m1"
    assert captured["harness"] == "deveco"
    assert captured["timeout_s"] == 60
