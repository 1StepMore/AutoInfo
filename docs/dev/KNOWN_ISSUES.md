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
