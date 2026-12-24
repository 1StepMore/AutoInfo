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
- **Fix**: `scripts/capability_matrix.py` ships three minimal example topics
  (`EXAMPLE_TOPICS`) and `load_topics()` layers the local config on top (local
  entries that declare topics still win). The topics deliberately live in the
  matrix layer, not in `src/autoinfo/data/default_config.yaml`: that file is read
  by *every* command, and a long `domains:` block there pushed `fault-injection`
  and `regression-magazine-editorial` onto a stale-source path (#1074).
- **Recurrence criterion**: in a clean room (fresh clone, empty `HOME`,
  `.autoinfo/config.yaml` absent or carrying only `llm:`), running
  `scripts/capability_matrix.py --domains medical-research,language-learning
  --only presentation:markdown` reports `blocked-no-topic` again.
  Verified fixed 2026-12-11: same command reports `blocked-no-llm-key`
  (unkeyed room) instead of `blocked-no-topic`.

## Standing

### 3 cells — `report:video × {medical-research,language-learning,ai-commercial}`

- **Quadrant**: 环境缺 (outdated TTS client; the free Microsoft endpoint rejects it)
- **Symptom**: `reached = blocked-generation-error`, **not** a render timeout:
  `RuntimeError: Local TTS (edge-tts <ver>) failed: WSServerHandshakeError: 403,
  message='Invalid response status', url='wss://speech.platform.bing.com/...'`.
  It dies in narration, before HyperFrames ever starts, so no MP4 is produced and
  there is nothing for a render budget to time out on. A 30-minute
  `AUTOINFO_VIDEO_RENDER_TIMEOUT` changes nothing (measured twice, 2026-12-12).
- **Root cause**: the Microsoft read-aloud endpoint only accepts newer client
  versions. Measured on this host: `edge-tts 7.2.8` and `7.3.1` both handshake
  403; `7.4.2` synthesises normally (16 272-byte MP3 for a short sentence).
- **Fix**: the `tts` extra now requires `edge-tts>=7.4.2` (`pyproject.toml:112-117`).
  The diagnostic raise site is `src/autoinfo/output/audio.py:723`
  (`_tts_upstream_error` appends the "upgrade the tts extra" hint).
- **Recurrence criterion**: `report:video` reporting `blocked-generation-error`
  with `403` in the detail **even with the freshest `tts` extra** means the
  endpoint moved the goalposts again, not that the product regressed. A
  `blocked-render-timeout` is a different quadrant and needs its own observation.

### LLM-gated cells in an unkeyed room

- **Quadrant**: 凭据缺
- **Symptom**: `reached = blocked-no-llm-key`. The spec already renders this as
  `未配置unconfigured` — it is **not** a gap and must not be counted as one.
- **Recurrence criterion**: expected whenever no LLM key is resolvable; only a
  key appearing without the cells then reaching `L3` would indicate a regression.

### Interview/agent-format syntheses that answer in prose

- **Quadrant**: 设计边界 (model behaviour, mitigated in code)
- **Symptom**: `reached = L2-degraded` with a `..._llm_unusable` or
  `..._synthesis_empty` reason: the model answered a structured request with a
  markdown document, all three parser tiers missed, and the cell fell back to KB.
  It flips between rounds on the same machine — tutorial red in one round, green
  in the next, presentation/report the other way round.
- **Fix**: one strict-JSON retry plus `response_format` negotiation (#1076,
  `ce5c72ac`); provenance now ends in `:no_json_after_retry` when even the strict
  retry fails, so the tier is visible without digging in stderr.
- **Recurrence criterion**: a cell reporting `L2-degraded` with
  `:no_json_after_retry` means the model refused twice in a row under the strict
  contract — that is model behaviour, not a parser bug. A cell reporting the old
  bare `_llm_unusable` (no tier suffix) would mean the retry tier never ran.

### 3 validation scenarios stay `unconfigured` without owner-supplied BYOK keys

- **Quadrant**: 凭据缺
- **Symptom**: in a full run with `AUTOINFO_LLM_API_KEY` configured, these 3 scenarios still report `unconfigured` (a recorded known-limit, never a red):
  - `products-billing` — needs `STRIPE_API_KEY`
  - `regression-grouping-degradation-honesty` — needs `AUTOINFO_FAULT_INJECT`
  - `sources-a6-keyed` — needs `FRED_API_KEY` / `FINNHUB_API_KEY`
- **Handling**: recorded as a declared external boundary (BYOK key not supplied); turning them green is the owner's call (supply the key).
- **Recurrence criterion**: the key is configured and the scenario still reports `unconfigured` ⇒ regression (the key-reading path broke), not a missing key.
