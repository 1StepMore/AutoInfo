# Known issues — capability matrix ⛔ cells

Scope: cells the capability matrix marks `⛔` (any `reached` that is not `L3`,
plus the `blocked-*` verdicts). Every ⛔ cell must appear here (or in the
platform support declaration, for publish targets) with its quadrant and a
**recurrence criterion** — the observation that proves it came back.

Quadrants: 设计边界 / 环境缺 / 数据缺 / 凭据缺.

## Fixed

### 6 cells — `presentation × {markdown,html,agent} × {medical-research,language-learning}`

- **Quadrant**: 环境缺 (shipped config carried no topics)
- **Symptom**: `reached = blocked-no-topic` while `docs/dev/specs/end-user-matrix.yaml`
  declares all six `capability: implemented` — a false negative of a missing
  config, not a capability gap.
- **Root cause**: `scripts/capability_matrix.py::load_topics()` read only the
  repo-local `.autoinfo/config.yaml`, which `.gitignore:16` keeps out of the
  repository. A fresh clone therefore had no topics at all.
- **Fix**: `src/autoinfo/data/default_config.yaml` ships three minimal example
  topics, and `load_topics()` layers them under the local config (local entries
  that declare topics still win).
- **Recurrence criterion**: in a clean room (fresh clone, empty `HOME`,
  `.autoinfo/config.yaml` absent or carrying only `llm:`), running
  `scripts/capability_matrix.py --domains medical-research,language-learning
  --only presentation:markdown` reports `blocked-no-topic` again.
  Verified fixed 2026-12-11: same command reports `blocked-no-llm-key`
  (unkeyed room) instead of `blocked-no-topic`.

## Standing

### LLM-gated cells in an unkeyed room

- **Quadrant**: 凭据缺
- **Symptom**: `reached = blocked-no-llm-key`. The spec already renders this as
  `未配置unconfigured` — it is **not** a gap and must not be counted as one.
- **Recurrence criterion**: expected whenever no LLM key is resolvable; only a
  key appearing without the cells then reaching `L3` would indicate a regression.

### 3 cells — `report:video × {medical-research, language-learning, ai-commercial}`

- **Quadrant**: 环境缺 (渲染引擎时间预算)
- **Cells**: `report:video@medical-research` / `report:video@language-learning` / `report:video@ai-commercial`
  （2026-12-10 矩阵读数：三格均 `blocked-render-timeout`）
- **Symptom**: `reached = blocked-render-timeout` —— `bun x hyperframes render --quality draft`
  在默认预算内没有出片。这不是「视频能力没实现」，是这台机器的渲染预算不够。
- **What already improved**: AutoInfo#1063 已修 —— 超时不再让整批矩阵 traceback 退出且零产物，
  现在按格记 `blocked-render-timeout`（`scripts/capability_matrix.py:523` 分类，`:1019` 是 per-cell 兜底）。
  即「框架行为」已经对，「格子结论」仍是环境缺。
- **Recurrence criterion**: 在默认预算内仍报 `blocked-render-timeout` ⇒ 仍是环境缺，保留本行；
  一旦这三格转 `L3`（出片且 l2 通过），说明渲染环境已武装，**必须删掉这一节**。
  判据命令：`scripts/capability_matrix.py --only report:video --domains medical-research,language-learning,ai-commercial`
