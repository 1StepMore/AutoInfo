"""Tests for scripts/nightly_gap.py — 差距计算器。

Issue #455: ``_log_run`` 对 ``status="skipped"`` 也追加运行记录，于是被策略跳过
（应用审核闸 #450、robots 门 #452、handler 构造失败）的源在差距矩阵里被算成
「已跑」——被闸挡住的源伪装成覆盖。本文件锁死新的三态口径：

* skipped 不计「已跑/覆盖」，也不计「源损坏」，而是带原因的单独一类；
* ``sources_healthy`` 自洽：跳过的源既不算 healthy 也不算 unhealthy；
* 无 skip 的域输出与改动前**逐字一致**（防回归）；
* 边界语义（既有成功又有跳过）按「最近一次」判定，并锁死。

全部离线：读 ``tmp_path`` 夹具（``collections/<domain>/<source>/_runs.json``），
不起子进程、不联网、不调 LLM。``main()`` 里的 ``autoinfo status`` 调用被
monkeypatch 成夹具。
"""

from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import pytest

# scripts/ is not a package — load it via sys.path like the script itself does.
_SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
sys.path.insert(0, str(_SCRIPTS_DIR))

import nightly_gap as ng  # noqa: E402  (sys.path insert above)

# ---------------------------------------------------------------------------
# Fixtures / helpers
# ---------------------------------------------------------------------------


def _write_runs(collections: Path, domain: str, source: str, runs: list[dict[str, Any]]) -> None:
    d = collections / domain / source
    d.mkdir(parents=True, exist_ok=True)
    (d / "_runs.json").write_text(json.dumps(runs, ensure_ascii=False, indent=2), encoding="utf-8")


def _run(
    status: str,
    items: int = 0,
    ts: str = "2026-08-10T00:00:00+00:00",
    errors: list[dict] | None = None,
) -> dict[str, Any]:
    return {
        "collection_id": f"c-{ts}",
        "timestamp": ts,
        "status": status,
        "items_found": items,
        "items_new": items,
        "items_filtered": 0,
        "errors": errors or [],
        "duration_ms": 1.0,
    }


APP_REVIEW_MSG = (
    "source 'bilibili-popular' requires platform app/interface review "
    "but no acknowledgement is recorded — skipped (fail-closed)"
)
ROBOTS_MSG = "robots.txt disallows /popular (HTTP 200 body: Disallow: /popular)"


def _health(
    name: str,
    total_runs: int,
    status: str = "healthy",
    last_run: str = "2026-08-10T00:00:00+00:00",
) -> dict[str, Any]:
    """`autoinfo --json status` 里 source_health 的一个条目形状。"""
    return {
        "name": name,
        "status": status,
        "last_run": last_run,
        "total_runs": total_runs,
    }


def _domains_dir(tmp_path: Path, *domains: str) -> Path:
    d = tmp_path / "domains"
    for dom in domains:
        (d / dom).mkdir(parents=True, exist_ok=True)
        (d / dom / "sources.yaml").write_text("sources: []\n", encoding="utf-8")
    return d


def _outputs_dir(tmp_path: Path, *domains: str) -> Path:
    d = tmp_path / "outputs"
    for dom in domains:
        (d / dom).mkdir(parents=True, exist_ok=True)
        (d / dom / "digest.md").write_text("# digest\n", encoding="utf-8")
    return d


def _created(dt: datetime) -> str:
    """``entries.created_at`` 的真实格式：``YYYY-MM-DD HH:MM:SS``（UTC，无时区）。"""
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _make_entries_db(path: Path, rows: list[tuple[str, str, str, int]]) -> Path:
    """造一个最小 ``entries`` 表：(domain, created_at, collected_at, deleted)。

    ``dedup_status`` 必须在列 —— goal doc 2026-11-06 #1 起新增口径按它
    排除重复入库行（生产库经 kb.py 迁移始终带该列）。
    """
    con = sqlite3.connect(path)
    try:
        con.execute(
            "CREATE TABLE entries ("
            "entry_id TEXT PRIMARY KEY, domain TEXT, created_at TEXT, "
            "collected_at TEXT, dedup_status TEXT DEFAULT 'unique', "
            "deleted INTEGER DEFAULT 0)"
        )
        con.executemany(
            "INSERT INTO entries (entry_id, domain, created_at, collected_at, deleted) "
            "VALUES (?, ?, ?, ?, ?)",
            [(f"e{i}", *row) for i, row in enumerate(rows)],
        )
        con.commit()
    finally:
        con.close()
    return path


def _run_main(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    status: dict[str, dict],
    domains: list[str],
    db: Path | None = None,
) -> tuple[int, dict, str]:
    """跑 main() 一次（status 用夹具替身），返回 (退出码, gap.json, gap.md)。

    ``db`` 缺省指向一个不存在的路径 → 产出轴标 ``unavailable``，既有用例保持
    原期望（新增产出轴用例显式传临时 DB）。
    """
    monkeypatch.setattr(ng, "status_by_domain", lambda python, collections=None: status)
    jp, mp = tmp_path / "gap.json", tmp_path / "gap.md"
    rc = ng.main(
        [
            "--domains-dir",
            str(_domains_dir(tmp_path, *domains)),
            "--outputs",
            str(_outputs_dir(tmp_path, *domains)),
            "--collections",
            str(tmp_path / "collections"),
            "--db",
            str(db if db is not None else tmp_path / "missing.db"),
            "--skip-assertions",
            "--json-out",
            str(jp),
            "--md-out",
            str(mp),
        ]
    )
    return rc, json.loads(jp.read_text(encoding="utf-8")), mp.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# source_run_state — 三态分类
# ---------------------------------------------------------------------------


def test_success_with_items_is_produced() -> None:
    st = ng.source_run_state([_run("success", items=7)])
    assert st["state"] == ng.STATE_PRODUCED
    assert st["skipped"] is False
    assert st["runs_productive"] == 1


def test_success_without_items_is_ran_empty() -> None:
    st = ng.source_run_state([_run("success", items=0), _run("success", items=0)])
    assert st["state"] == ng.STATE_RAN_EMPTY
    assert st["skipped"] is False
    assert (st["runs_productive"], st["runs_empty"]) == (0, 2)


def test_skipped_only_is_skipped_not_ran() -> None:
    """核心 bug：只有一条 skipped 记录的源，旧口径（total_runs>0）算「已跑」。"""
    st = ng.source_run_state(
        [
            _run("skipped", errors=[{"message": APP_REVIEW_MSG, "app_review_required": True}]),
        ]
    )
    assert st["state"] == ng.STATE_SKIPPED
    assert st["skipped"] is True
    assert st["skip_reason"] == ng.SKIP_REASON_APP_REVIEW
    assert st["runs_productive"] == 0


def test_error_only_source_stays_failed_and_keeps_legacy_ran_semantics() -> None:
    """error-only 的源历史上就算「已跑」；#455 不动这条口径（只动 skipped）。"""
    st = ng.source_run_state([_run("error", errors=[{"message": "boom", "reason": "boom"}])])
    assert st["state"] == ng.STATE_FAILED
    assert st["skipped"] is False


def test_no_runs_is_never_ran() -> None:
    st = ng.source_run_state([])
    assert st["state"] == ng.STATE_NEVER_RAN
    assert st["skipped"] is False


def test_legacy_entry_without_status_counts_as_success() -> None:
    """缺 status 的历史条目按 success 读（与 autoinfo.status.get_source_health 一致）。"""
    legacy = {"timestamp": "2026-07-01T00:00:00+00:00", "items_found": 3, "items_new": 3}
    assert ng.source_run_state([legacy])["state"] == ng.STATE_PRODUCED


# ---------------------------------------------------------------------------
# 边界语义：既有成功又有跳过 → 按「最近一次」（#455）
# ---------------------------------------------------------------------------


def test_boundary_success_then_skip_is_skipped() -> None:
    """所选语义：**最近一次运行决定 skipped**（而不是「历史上有过任一次成功」）。

    锁定理由（与 source_run_state 的注释一致）：矩阵是当前差距报表，策略跳过是当下
    待解开的阻断；「任一成功」口径会让曾经能采、现在被闸挡住的源继续显示为已覆盖，
    正是 #455 报的伪装。
    """
    st = ng.source_run_state(
        [
            _run("success", items=5, ts="2026-08-01T00:00:00+00:00"),
            _run(
                "skipped",
                ts="2026-08-10T00:00:00+00:00",
                errors=[{"message": APP_REVIEW_MSG, "app_review_required": True}],
            ),
        ]
    )
    assert st["state"] == ng.STATE_SKIPPED
    assert st["skipped"] is True
    assert st["skip_reason"] == ng.SKIP_REASON_APP_REVIEW
    # 历史信息不丢：产出与跳过次数都记着，供判断「这是可回收的覆盖」
    assert st["runs_productive"] == 1
    assert st["runs_skipped"] == 1
    assert st["runs_total"] == 2


def test_boundary_skip_then_success_is_ran_again() -> None:
    """反向：最近一次跑成功了 → 覆盖恢复（历史跳过不株伤当下口径）。"""
    st = ng.source_run_state(
        [
            _run(
                "skipped",
                ts="2026-08-01T00:00:00+00:00",
                errors=[{"message": ROBOTS_MSG, "robots_disallowed": True}],
            ),
            _run("success", items=4, ts="2026-08-10T00:00:00+00:00"),
        ]
    )
    assert st["state"] == ng.STATE_PRODUCED
    assert st["skipped"] is False
    assert st["runs_skipped"] == 1  # 历史跳过仍可见


# ---------------------------------------------------------------------------
# classify_skip_reason — 原因归纳
# ---------------------------------------------------------------------------


def test_skip_reason_from_explicit_app_review_marker() -> None:
    runs = [_run("skipped", errors=[{"message": APP_REVIEW_MSG, "app_review_required": True}])]
    assert ng.classify_skip_reason(runs) == (ng.SKIP_REASON_APP_REVIEW, APP_REVIEW_MSG)


def test_skip_reason_from_explicit_robots_marker() -> None:
    runs = [_run("skipped", errors=[{"message": ROBOTS_MSG, "robots_disallowed": True}])]
    assert ng.classify_skip_reason(runs)[0] == ng.SKIP_REASON_ROBOTS


def test_skip_reason_from_message_sniff_when_no_marker() -> None:
    """handler 构造失败只写 message（collect.py 的 ValueError 分支）。"""
    runs = [_run("skipped", errors=[{"message": "Unknown source type: bilibili"}])]
    assert ng.classify_skip_reason(runs) == (ng.SKIP_REASON_OTHER, "Unknown source type: bilibili")


def test_skip_reason_falls_back_to_other() -> None:
    assert (
        ng.classify_skip_reason([_run("skipped", errors=[{"message": "???"}])])[0]
        == ng.SKIP_REASON_OTHER
    )
    assert ng.classify_skip_reason([_run("skipped")])[0] == ng.SKIP_REASON_OTHER


def test_explicit_marker_beats_message_sniff() -> None:
    """显式标记优先于文本嗅探；两个显式标记同时存在时 app_review 优先（可操作的闸）。"""
    runs = [
        _run(
            "skipped",
            errors=[
                {"message": "robots disallowed", "robots_disallowed": True},
                {"message": APP_REVIEW_MSG, "app_review_required": True},
            ],
        )
    ]
    assert ng.classify_skip_reason(runs)[0] == ng.SKIP_REASON_APP_REVIEW


def test_skip_reason_ignores_non_skipped_runs() -> None:
    """error 条目里的同名字样不能把一次真错误误判成 skip 原因。"""
    runs = [_run("error", errors=[{"message": "app review required"}])]
    assert ng.classify_skip_reason(runs) == (ng.SKIP_REASON_OTHER, "")


# ---------------------------------------------------------------------------
# summarize_sources — 域级聚合
# ---------------------------------------------------------------------------


def test_skipped_source_not_counted_as_ran(tmp_path: Path) -> None:
    col = tmp_path / "collections"
    _write_runs(col, "online-video", "pubmed-like", [_run("success", items=9)])
    _write_runs(
        col,
        "online-video",
        "bili-popular",
        [_run("skipped", errors=[{"message": APP_REVIEW_MSG, "app_review_required": True}])],
    )
    _write_runs(col, "online-video", "untouched", [])
    health = [_health("pubmed-like", 3), _health("bili-popular", 1), _health("untouched", 0)]

    agg = ng.summarize_sources(health, col, "online-video")

    assert agg["sources_total"] == 3
    # 旧口径会给 2（bili-popular 有 total_runs=1 → 算已跑）；现在只有 pubmed-like
    assert agg["sources_ran"] == 1
    assert agg["sources_skipped"] == 1
    assert agg["sources_productive"] == 1
    assert agg["skipped_sources"] == [
        {
            "source": "bili-popular",
            "reason": ng.SKIP_REASON_APP_REVIEW,
            "detail": APP_REVIEW_MSG,
            "runs_total": 1,
            "runs_skipped": 1,
            "runs_productive": 0,
        }
    ]


def test_skipped_source_is_neither_healthy_nor_unhealthy(tmp_path: Path) -> None:
    col = tmp_path / "collections"
    _write_runs(col, "d", "ok", [_run("success", items=2)])
    _write_runs(
        col,
        "d",
        "gated",
        [_run("skipped", errors=[{"message": ROBOTS_MSG, "robots_disallowed": True}])],
    )
    _write_runs(col, "d", "broken", [_run("error", errors=[{"message": "boom"}])])
    health = [
        _health("ok", 2, "healthy"),
        # status.py 只看时间新鲜度 → 被跳过的源在 status 里也是 healthy
        _health("gated", 1, "healthy"),
        _health("broken", 1, "stale"),
    ]

    agg = ng.summarize_sources(health, col, "d")

    assert agg["sources_healthy"] == 1  # ok（gated 被踢出 healthy）
    assert agg["sources_skipped"] == 1
    assert agg["sources_unhealthy"] == 1  # 只有 broken；gated 两边都不算
    # 恒等式：三类互斥且合起来 = 总数
    assert (agg["sources_healthy"] + agg["sources_unhealthy"] + agg["sources_skipped"]) == agg[
        "sources_total"
    ]


def test_ran_breakdown_matches_ran_total(tmp_path: Path) -> None:
    """self-consistency: ran = productive + ran_empty + failed（skipped 不在其中）。"""
    col = tmp_path / "collections"
    _write_runs(col, "d", "a", [_run("success", items=3)])
    _write_runs(col, "d", "b", [_run("success", items=0)])
    _write_runs(col, "d", "c", [_run("error", errors=[{"message": "x"}])])
    _write_runs(col, "d", "e", [_run("skipped", errors=[{"message": "y"}])])
    health = [_health(n, 1) for n in "abce"]

    agg = ng.summarize_sources(health, col, "d")

    assert agg["sources_ran"] == 3
    assert (agg["sources_productive"], agg["sources_ran_empty"], agg["sources_failed"]) == (1, 1, 1)
    assert agg["sources_ran"] == (
        agg["sources_productive"] + agg["sources_ran_empty"] + agg["sources_failed"]
    )


def test_missing_collections_dir_is_all_never_ran(tmp_path: Path) -> None:
    agg = ng.summarize_sources([_health("a", 2)], tmp_path / "nope", "d")
    assert agg["sources_skipped"] == 0
    assert agg["skipped_sources"] == []
    assert agg["sources_productive"] == 0


def test_corrupt_runs_json_does_not_crash(tmp_path: Path) -> None:
    col = tmp_path / "collections"
    d = col / "d" / "a"
    d.mkdir(parents=True)
    (d / "_runs.json").write_text("{not json", encoding="utf-8")
    assert ng._read_runs(col, "d", "a") == []
    assert ng.summarize_sources([_health("a", 2)], col, "d")["sources_skipped"] == 0


# ---------------------------------------------------------------------------
# summarize_sources — 新鲜度（#528）
# ---------------------------------------------------------------------------


def test_summarize_sources_reports_latest_last_run_and_stale_days(tmp_path: Path) -> None:
    """``latest_last_run`` 取各源 ``last_run`` 的最大值；``stale_days`` 随之计算。"""
    health = [
        _health("a", 2, status="stale", last_run="2026-01-01T00:00:00+00:00"),
        _health("b", 2, status="stale", last_run="2026-02-01T00:00:00+00:00"),
    ]
    agg = ng.summarize_sources(health, tmp_path / "collections", "d")

    assert agg["latest_last_run"] == "2026-02-01T00:00:00+00:00"
    assert isinstance(agg["stale_days"], int)
    assert agg["stale_days"] > 7


def test_summarize_sources_no_last_run_yields_none(tmp_path: Path) -> None:
    """全空 ``last_run`` → 两个字段均为 ``None``（而不是 0 / 空串）。"""
    agg = ng.summarize_sources(
        [_health("a", 0, status="unknown", last_run="")], tmp_path / "collections", "d"
    )

    assert agg["latest_last_run"] is None
    assert agg["stale_days"] is None


# ---------------------------------------------------------------------------
# main() 端到端（夹具替身，无子进程/无网络）
# ---------------------------------------------------------------------------


def test_gap_md_marks_skipped_count(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    col = tmp_path / "collections"
    _write_runs(col, "online-video", "pubmed-like", [_run("success", items=9)])
    _write_runs(
        col,
        "online-video",
        "bili-popular",
        [_run("skipped", errors=[{"message": APP_REVIEW_MSG, "app_review_required": True}])],
    )
    status = {
        "online-video": {
            "entries": 30,
            **ng.summarize_sources(
                [_health("pubmed-like", 3), _health("bili-popular", 1)], col, "online-video"
            ),
        }
    }

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["online-video"])

    assert rc == 0  # 跳过不是差距，也不是源损坏
    assert "| online-video | 30 | 1/2（含 1 策略跳过） | 1 | 0 | ✅ 达标 |" in md
    unit = payload["units"][0]
    assert unit["sources_skipped"] == 1
    assert unit["skipped_sources"][0]["source"] == "bili-popular"
    assert unit["skipped_sources"][0]["reason"] == ng.SKIP_REASON_APP_REVIEW
    assert payload["skip_summary"] == {
        "sources_skipped": 1,
        "by_reason": {ng.SKIP_REASON_APP_REVIEW: 1},
    }
    assert "## 策略跳过的源（不计覆盖，也不计源损坏，#455）" in md
    assert "`app_review_required`" in md


def test_domain_with_only_skipped_sources_reports_skip_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """全部源被闸挡住 → ① 不达标，且措辞说清是被跳过，不是「从未跑过」。"""
    col = tmp_path / "collections"
    _write_runs(
        col,
        "online-video",
        "bili",
        [_run("skipped", errors=[{"message": ROBOTS_MSG, "robots_disallowed": True}])],
    )
    status = {
        "online-video": {
            "entries": 0,
            **ng.summarize_sources([_health("bili", 1)], col, "online-video"),
        }
    }

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["online-video"])

    assert rc == 1
    unit = payload["units"][0]
    assert unit["passing"] is False
    assert unit["missing"] == ["真语料（该域没有任何源跑过：1 个源被策略跳过）"]
    assert "1/0" not in md  # 分母是配置源数，不是 0
    assert "| online-video | 0 | 0/1（含 1 策略跳过） |" in md
    assert "robots_disallowed" in md


def test_no_skip_domain_output_is_verbatim_identical(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """防回归：无 skipped 的域，md 行、missing、数字全部与改动前一致。

    注意「逐字一致」的边界：gap.json 的 unit 新增了 #455 要求的字段
    （sources_skipped / skipped_sources / 三态细分），所以整份 JSON 不可能逐字相同；
    本例锁定的是**改动前就存在的每个字段** + md 表格行逐字不变。
    """
    col = tmp_path / "collections"
    _write_runs(col, "d", "a", [_run("success", items=5)])
    _write_runs(col, "d", "b", [_run("success", items=0)])
    _write_runs(col, "d", "c", [_run("error", errors=[{"message": "boom"}])])
    health = [_health("a", 4), _health("b", 1), _health("c", 2)]

    status = {"d": {"entries": 12, **ng.summarize_sources(health, col, "d")}}
    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["d"])

    # 旧口径（改动前的算法）在这里复算一遍，逐字段对比
    legacy_ran = sum(1 for s in health if int(s.get("total_runs") or 0) > 0)
    legacy_healthy = sum(1 for s in health if str(s.get("status")) == "healthy")
    unit = payload["units"][0]
    assert unit["sources_ran"] == legacy_ran == 3
    assert unit["sources_healthy"] == legacy_healthy
    assert unit["sources_total"] == len(health)
    assert unit["entries"] == 12
    assert unit["missing"] == []  # 与改动前同一份 missing 列表
    assert unit["passing"] is True
    assert unit["output_files"] == 1
    assert unit["assertion_failures"] == 0
    # md 表格行逐字不变：没有「（含 N 策略跳过）」后缀，也没有跳过小节
    assert "| d | 12 | 3/3 | 1 | 0 | ✅ 达标 |" in md
    assert "策略跳过" not in md
    # 新字段归零（不是缺失，是显式 0）
    assert unit["sources_skipped"] == 0
    assert unit["skipped_sources"] == []
    assert payload["skip_summary"] == {"sources_skipped": 0, "by_reason": {}}
    assert rc == 0


def test_no_skip_domain_low_entries_message_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """低条数域的 missing 文案也不因 #455 变化（无 skip → 原话术）。"""
    col = tmp_path / "collections"
    _write_runs(col, "d", "a", [_run("success", items=5)])
    status = {"d": {"entries": 7, **ng.summarize_sources([_health("a", 4)], col, "d")}}

    _, payload, md = _run_main(tmp_path, monkeypatch, status, ["d"])

    assert payload["units"][0]["missing"] == ["真语料（7 条 < 阈值 10）"]
    assert "| d | 7 | 1/1 | 1 | 0 | 真语料（7 条 < 阈值 10） |" in md


def test_mixed_domain_counts_only_real_coverage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """11 源 / 3 跳过 → md 显式写「8/11（含 3 策略跳过）」，json 同步字段。"""
    col = tmp_path / "collections"
    names = []
    for i in range(11):
        name = f"s{i}"
        names.append(name)
        if i < 3:
            _write_runs(
                col,
                "big",
                name,
                [_run("skipped", errors=[{"message": ROBOTS_MSG, "robots_disallowed": True}])],
            )
        else:
            _write_runs(col, "big", name, [_run("success", items=3)])
    health = [_health(n, 1) for n in names]
    status = {"big": {"entries": 40, **ng.summarize_sources(health, col, "big")}}

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["big"])

    assert rc == 0
    assert "| big | 40 | 8/11（含 3 策略跳过） | 1 | 0 | ✅ 达标 |" in md
    unit = payload["units"][0]
    assert (unit["sources_ran"], unit["sources_total"], unit["sources_skipped"]) == (8, 11, 3)
    assert [e["source"] for e in unit["skipped_sources"]] == ["s0", "s1", "s2"]
    assert payload["skip_summary"]["by_reason"] == {ng.SKIP_REASON_ROBOTS: 3}


# ---------------------------------------------------------------------------
# #1069 — status 失败时不得让旧 gap.json 继续冒充当日读数
# ---------------------------------------------------------------------------


def test_status_failure_marks_existing_gap_json_stale(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """status rc != 0 ⇒ exit 2，且旧 gap.json 被改写成 stale 占位。"""
    domains = _domains_dir(tmp_path, "d")
    jp = tmp_path / "gap.json"
    old = {
        "schema_version": 5,
        "tool": "nightly_gap.py",
        "generated_at": "2026-12-11T02:00:00+00:00",
        "total_units": 21,
        "passing_units": 21,
        "gap_units": 0,
        "units": [{"domain": "d", "passing": True}],
        "rows": [{"domain": "d", "passing": True}],
    }
    jp.write_text(json.dumps(old), encoding="utf-8")
    monkeypatch.setattr(ng, "_run", lambda cmd, timeout=0: (1, "", "status exploded"))

    rc = ng.main(
        [
            "--domains-dir",
            str(domains),
            "--outputs",
            str(tmp_path / "outputs"),
            "--collections",
            str(tmp_path / "collections"),
            "--db",
            str(tmp_path / "missing.db"),
            "--skip-assertions",
            "--json-out",
            str(jp),
        ]
    )

    assert rc == 2
    payload = json.loads(jp.read_text(encoding="utf-8"))
    assert payload["stale"] is True
    assert payload["stale_from"] == old["generated_at"]
    # 旧数字必须不可能被当当日读数：两个消费入口都清空。
    assert payload["units"] == []
    assert payload["rows"] == []
    # null（不是 0）——忽略 stale 标记的消费者也不会读成「差距归零」。
    assert payload["passing_units"] is None
    assert payload["gap_units"] is None
    err = capsys.readouterr().err
    assert "rc=1" in err
    assert "stale" in err


def test_status_failure_without_existing_gap_json_creates_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """没有旧文件就没有可保护的读数；不要凭空造一个 gap.json。"""
    domains = _domains_dir(tmp_path, "d")
    jp = tmp_path / "gap.json"
    monkeypatch.setattr(ng, "_run", lambda cmd, timeout=0: (7, "", "boom"))

    rc = ng.main(
        [
            "--domains-dir",
            str(domains),
            "--outputs",
            str(tmp_path / "outputs"),
            "--collections",
            str(tmp_path / "collections"),
            "--db",
            str(tmp_path / "missing.db"),
            "--skip-assertions",
            "--json-out",
            str(jp),
        ]
    )

    assert rc == 2
    assert not jp.exists()


def test_status_command_error_carries_returncode() -> None:
    """The exception keeps the rc so main() can name it in the stale reason."""
    exc = ng.StatusCommandError(3, "boom")
    assert exc.returncode == 3
    assert exc.detail == "boom"
    assert "退出码 3" in str(exc)


# ---------------------------------------------------------------------------
# #528 — ① 真语料的新鲜度判据（累计跑过不再算达标）
# ---------------------------------------------------------------------------


def test_stale_domain_fails_with_freshness_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """夹具域 A：源曾跑过 2 次但 ``last_run`` 超 7 天（status=stale）。

    当前实现（#528 前）只看 ``ran>0`` + ``entries`` ⇒ 判 pass —— 这就是要修的假绿。
    现在必须带「新鲜度」missing 且 ``passing=False``。
    """
    col = tmp_path / "collections"
    stale_ts = (datetime.now(timezone.utc) - timedelta(days=15)).isoformat()
    _write_runs(col, "d", "old", [_run("success", items=20, ts=stale_ts)])
    status = {
        "d": {
            "entries": 40,
            **ng.summarize_sources(
                [_health("old", 2, status="stale", last_run=stale_ts)], col, "d"
            ),
        }
    }

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["d"])

    assert rc == 1
    unit = payload["units"][0]
    assert unit["passing"] is False
    assert any("新鲜度" in m for m in unit["missing"])
    assert unit["sources_healthy"] == 0
    assert unit["latest_last_run"] == stale_ts
    assert unit["stale_days"] > 7
    assert "新鲜度" in md


def test_fresh_domain_passes_freshness(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """夹具域 B：源 ``last_run`` 在 7 天内（status=healthy）⇒ ① 不产生 missing。"""
    col = tmp_path / "collections"
    fresh_ts = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    _write_runs(col, "d", "fresh", [_run("success", items=20, ts=fresh_ts)])
    status = {
        "d": {
            "entries": 40,
            **ng.summarize_sources(
                [_health("fresh", 2, status="healthy", last_run=fresh_ts)], col, "d"
            ),
        }
    }

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["d"])

    assert rc == 0
    unit = payload["units"][0]
    assert unit["passing"] is True
    assert unit["missing"] == []
    assert not any("新鲜度" in m for m in unit["missing"])
    assert unit["stale_days"] <= 7


# ---------------------------------------------------------------------------
# #554 — 产出轴：读 entries.created_at，不再只信 last_run
# ---------------------------------------------------------------------------

_NOW_FIXED = datetime(2026, 10, 21, 12, 0, tzinfo=timezone.utc)


def test_entries_freshness_counts_new_and_stale_content(tmp_path: Path) -> None:
    """入库时间看 created_at；collected_at 只用来判内容陈旧；软删不计。"""
    db = _make_entries_db(
        tmp_path / "autoinfo.db",
        [
            # 新入库 + 新内容
            ("d", _created(_NOW_FIXED - timedelta(days=1)), "2026-10-20T10:00:00+00:00", 0),
            # 新入库 + 旧内容（late collect）
            ("d", _created(_NOW_FIXED - timedelta(days=2)), "2026-09-01T10:00:00+00:00", 0),
            # 旧入库（不进 7 天窗口）
            ("d", _created(_NOW_FIXED - timedelta(days=30)), "2026-09-01T10:00:00+00:00", 0),
            # 软删：即便新入库也不计
            ("d", _created(_NOW_FIXED - timedelta(days=1)), "2026-10-20T10:00:00+00:00", 1),
            # 别的域不受影响
            ("other", _created(_NOW_FIXED - timedelta(days=1)), "2026-10-20T10:00:00+00:00", 0),
        ],
    )

    res = ng.entries_freshness(db, ["d"], now=_NOW_FIXED)["d"]

    # 新口径（goal doc 2026-11-06 #1）：新增 = 首次入库 + 窗口内发布。
    # 入库 2 条（1 新内容 + 1 旧内容重采）；旧内容重采不再算「新增」。
    assert res["entries_ingested_7d"] == 2
    assert res["entries_new_7d"] == 1
    assert res["entries_new_7d_stale_content"] == 1
    assert res["entries_dup_reingested_7d"] == 0
    assert res["entries_latest_created_at"] == _created(_NOW_FIXED - timedelta(days=1))
    assert res["entries_latest_collected_at"] == "2026-10-20T10:00:00+00:00"


def test_entries_freshness_missing_db_raises_file_not_found(tmp_path: Path) -> None:
    try:
        ng.entries_freshness(tmp_path / "nope.db", ["d"])
    except FileNotFoundError:
        pass
    else:  # pragma: no cover - 失败路径
        raise AssertionError("missing DB should raise FileNotFoundError")


def test_output_axis_fresh_domain_passes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """正常新鲜：近 7 天有新入库且内容也新 ⇒ 产出轴通过。"""
    now = datetime.now(timezone.utc)
    db = _make_entries_db(
        tmp_path / "autoinfo.db",
        [("d", _created(now - timedelta(days=1)), (now - timedelta(days=2)).isoformat(), 0)],
    )
    col = tmp_path / "collections"
    fresh_ts = (now - timedelta(days=1)).isoformat()
    _write_runs(col, "d", "fresh", [_run("success", items=5, ts=fresh_ts)])
    status = {
        "d": {
            "entries": 40,
            **ng.summarize_sources(
                [_health("fresh", 2, status="healthy", last_run=fresh_ts)], col, "d"
            ),
        }
    }

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["d"], db=db)

    assert rc == 0
    unit = payload["units"][0]
    assert unit["missing"] == []
    assert unit["entries_new_7d"] == 1
    assert unit["entries_ingested_7d"] == 1
    assert unit["freshness_flags"] == []
    assert payload["output_axis"]["status"] == ng.OUTPUT_AXIS_OK
    assert (
        "产出轴：近 7 天真新增合计 1 条（入库 1 条）；FALSE_FRESH 域 0 个；LATE_COLLECT 域 0 个"
        in md
    )


def test_output_axis_zero_entries_is_false_fresh(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """源 7 天内跑过（healthy）但近 7 天 0 条入库 ⇒ FALSE_FRESH，必判缺。"""
    now = datetime.now(timezone.utc)
    db = _make_entries_db(tmp_path / "autoinfo.db", [])
    col = tmp_path / "collections"
    fresh_ts = (now - timedelta(days=1)).isoformat()
    _write_runs(col, "d", "fresh", [_run("success", items=5, ts=fresh_ts)])
    status = {
        "d": {
            "entries": 40,
            **ng.summarize_sources(
                [_health("fresh", 2, status="healthy", last_run=fresh_ts)], col, "d"
            ),
        }
    }

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["d"], db=db)

    assert rc == 1
    unit = payload["units"][0]
    assert unit["passing"] is False
    assert unit["entries_new_7d"] == 0
    assert unit["freshness_flags"] == [ng.FLAG_FALSE_FRESH]
    assert unit["missing"] == [
        "真语料（FALSE_FRESH：源 7 天内跑过，但近 7 天 0 条入库 —— 采集在空转）"
    ]
    assert "FALSE_FRESH 域 1 个" in md


def test_output_axis_all_stale_content_is_late_collect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """近 7 天入库 > 0，但内容发布时间全部早于 7 天前 ⇒ LATE_COLLECT，必判缺。"""
    now = datetime.now(timezone.utc)
    db = _make_entries_db(
        tmp_path / "autoinfo.db",
        [
            ("d", _created(now - timedelta(days=1)), "2026-09-29T10:00:00+00:00", 0),
            ("d", _created(now - timedelta(days=2)), "2026-10-01T10:00:00+00:00", 0),
        ],
    )
    col = tmp_path / "collections"
    fresh_ts = (now - timedelta(days=1)).isoformat()
    _write_runs(col, "d", "fresh", [_run("success", items=5, ts=fresh_ts)])
    status = {
        "d": {
            "entries": 40,
            **ng.summarize_sources(
                [_health("fresh", 2, status="healthy", last_run=fresh_ts)], col, "d"
            ),
        }
    }

    rc, payload, md = _run_main(tmp_path, monkeypatch, status, ["d"], db=db)

    assert rc == 1
    unit = payload["units"][0]
    assert unit["passing"] is False
    # 新口径（goal doc 2026-11-06 #1）：旧文重采不算新增 —— 真新增为 0，
    # 全部落入 stale_content，LATE_COLLECT 按「入库>0 但零真新增」触发。
    assert unit["entries_new_7d"] == 0
    assert unit["entries_ingested_7d"] == 2
    assert unit["entries_new_7d_stale_content"] == 2
    assert unit["freshness_flags"] == [ng.FLAG_LATE_COLLECT]
    assert unit["missing"] == [
        "真语料（LATE_COLLECT：近 7 天入库 2 条但无一真新增 —— 旧文重采 2 条、重复入库 0 条）"
    ]
    assert "LATE_COLLECT 域 1 个" in md


def test_output_axis_missing_db_is_unavailable_not_a_gap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """DB 不存在 ⇒ 不崩、产出轴整段 unavailable、不误判通过/失败。"""
    now = datetime.now(timezone.utc)
    col = tmp_path / "collections"
    fresh_ts = (now - timedelta(days=1)).isoformat()
    _write_runs(col, "d", "fresh", [_run("success", items=5, ts=fresh_ts)])
    status = {
        "d": {
            "entries": 40,
            **ng.summarize_sources(
                [_health("fresh", 2, status="healthy", last_run=fresh_ts)], col, "d"
            ),
        }
    }

    rc, payload, md = _run_main(
        tmp_path, monkeypatch, status, ["d"], db=tmp_path / "does-not-exist.db"
    )

    assert rc == 0
    unit = payload["units"][0]
    assert unit["missing"] == []
    assert unit["entries_new_7d"] is None
    assert unit["freshness_flags"] == []
    assert payload["output_axis"]["status"] == ng.OUTPUT_AXIS_UNAVAILABLE
    assert "产出轴：unavailable" in md


# ---------------------------------------------------------------------------
# Issue #744 — the console-script lookup must not guess the OS from "/"
# ---------------------------------------------------------------------------


def _write_console_script(directory: Path, name: str = "autoinfo") -> Path:
    script = directory / name
    script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    return script


def test_autoinfo_cmd_finds_sibling_console_script_for_bare_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Regression for #744.

    On Windows ``sys.executable`` is ``D:\\...\\Scripts\\python.exe`` — no forward
    slash, so the old ``"/" not in python`` test treated a real interpreter
    path as a bare name and never looked at its sibling directory. A relative
    name without a separator takes the identical branch on POSIX, which keeps
    the regression visible on Linux CI.
    """
    script = _write_console_script(tmp_path)
    monkeypatch.chdir(tmp_path)

    cmd = ng._autoinfo_cmd("python")

    assert len(cmd) == 1, cmd
    assert Path(cmd[0]).resolve() == script.resolve()


def test_autoinfo_cmd_finds_windows_console_script_exe(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Windows venv ships ``Scripts/autoinfo.exe`` — the lookup must try it too."""
    script = _write_console_script(tmp_path, "autoinfo.exe")
    monkeypatch.chdir(tmp_path)

    cmd = ng._autoinfo_cmd("python.exe")

    assert len(cmd) == 1, cmd
    assert Path(cmd[0]).resolve() == script.resolve()


def test_autoinfo_cmd_falls_back_to_documented_module_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No console script beside the interpreter → the documented ``-m`` entry.

    ``python -m autoinfo`` has no ``__main__.py``, so ``-m autoinfo`` would die
    with "No module named autoinfo.__main__"; ``-m autoinfo.cli`` is the form
    README documents and is what the nightly job must call.
    """
    monkeypatch.chdir(tmp_path)

    assert ng._autoinfo_cmd("python") == ["python", "-m", "autoinfo.cli"]
