# output-products（B3 冻结记录）

- 日期：2026-12-22 · issue：#1184 · 分支：`chore/1184-output-freeze`
- 结论：**冻结模板生成**，保留渲染/打包；L2 对照 **NO-GO** → **不缩代码、不删模板**（do not delete templates）。

## (a) 现状 LOC

| 范围 | 现状 |
|---|---|
| `src/autoinfo/output/` | 18,725 lines |
| Python 模块 | 21 py files |
| `output/__init__.py` | 5,623 lines（生成编排 + 模板 context 组装 + LLM 合成 + 渲染胶水） |

LOC 目标 ~3k：**not reached in B3 (L2 NO-GO)**。冻结 + 记录是裁决允许的兜底，本次不删任何代码。

## (b) 冻结 vs 保留

### 冻结：模板生成（不收新类型/新样式/新模板）

| 模块 | 冻结原因 |
|---|---|
| `__init__.py` | generation orchestration: `generate_digest`/`generate_report`/`generate_tutorial`/`generate_presentation`/`localize_content`/`simplify_text` |
| `report.py` | report product synthesis (template context + LLM) |
| `tutorial.py` | tutorial product generation |
| `presentation.py` | presentation product generation |
| `localize.py` | product localization (post-translation of generated products) |
| `seo.py` | sitemap / structured-data generation for KB entries |
| `grouping.py` | theme grouping helpers used by generation |

### 保留：渲染 / 打包

| 模块 | 保留原因 |
|---|---|
| `render.py` | markdown rendering |
| `templating.py` | template loading and context plumbing |
| `export.py` | product export and packaging |
| `contracts.py` | output contracts |
| `ebook.py` | ebook packaging |
| `audio.py` | audio packaging |
| `video.py` | video packaging |
| `run_report.py` | run report output |
| `entries.py` | entry views |
| `sources.py` | source views |
| `gates.py` | output gates |
| `free_tier.py` | free-tier output |
| `fault_inject.py` | fault injection for tests |
| `audience.py` | audience handling |

机器可读真身是 `src/autoinfo/output/freeze.py`（`FROZEN_TEMPLATE_GENERATION` / `KEEP_RENDER_PACKAGING`）；上表与其一致，由 `tests/output/test_freeze_manifest.py` 守护。

## (c) L2 对照（B2 H1-B strict A/B）

- 类型：`premium-briefing`；同源同模型（`subq-savant-1.4-free` @127.0.0.1:8787）。
- 判据：Q1–Q6 质量 + 耗时/tokens 净负担。

| 臂 | 质量 | 耗时 (s) | tokens |
|---|---|---|---|
| prompt/skill 臂 | Q1–Q6 全过 | 29.37 | 6,887 |
| 模板臂 | Q1 不过（缺 `references` / `action_required` 字段） | 17.59 | 4,991 |

判定：**NO-GO**。质量上 prompt 臂 ≥ 模板臂，但净负担未降（新载体 1.67× 时延、1.38× tokens）→ **不缩代码、不删模板**。

## (d) 解冻条件

任一模块解冻前必须同时满足：

1. 同任务、同判据（同一类型 + 同一套 Q1–Q6 质量门 + 耗时/tokens 口径）；
2. 净负担更低（质量不降，且时延、tokens 不高于模板臂）；
3. 至少 2 个常用类型完成对照（当前只有 `premium-briefing` 一个）。

满足后才按 `freeze.py` 清单逐模块收缩；不满足则维持冻结。

## (e) 参考

- B2 证据（仓外）：`/mnt/d/Hermes-Workspace/00-Records/dev-assets/portfolio/agent-native价值复核-20261221/07-PhaseB2/h1b-strict/result.md`
- 设计：`agent-native价值复核-20261221/09-PhaseB3/designs/AutoInfo-output-products.md`
- 清单与测试：`src/autoinfo/output/freeze.py`、`tests/output/test_freeze_manifest.py`
