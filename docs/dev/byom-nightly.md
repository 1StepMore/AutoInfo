# BYOM nightly answers loop (#1329)

Default processing engine is `agent` (BYOM): `autoinfo process` never calls a
provider, records unanswered requests in a plan JSONL, and exits `4`
(`pending`). The nightly process stage therefore cannot just run
`autoinfo process --domain D` — nobody answers the plan and the whole night
spins on `exit 4`.

`scripts/byom_loop.py` closes that loop; `scripts/nightly_process.py` uses it
by default whenever `--engine agent` (the default) is in effect.

## How it works

Per domain:

1. Clean environment: every `*_API_KEY` and `*_BASE_URL`, plus `PYTHONPATH` /
   `PYTHONHOME`, is removed; `HOME` / `USERPROFILE` point at a fresh temp
   directory. No provider key is ever needed or read.
2. Run `autoinfo process --domain D --engine agent --plan P --answers A`
   (nightly adds `--resume-from auto`, batch / window flags).
3. If `rc == 4`: read the unanswered `req_id`s from `P`, write a prompt with
   the req list and the plan/answers paths, and call the harness
   (first hop `deveco run --auto --format json -m
   deveco/DeepSeek-V4.1-Flash-1214 --dir <sandbox> <prompt>`; on Windows the
   PowerShell wrapper `deveco_dispatch.ps1` is used when present, or
   `AUTOINFO_BYOM_DEVECO_WRAPPER` overrides it).
4. Re-run the process command until `rc == 0`, harness failure, or
   `--max-rounds` (default 8).
5. Write one provenance line per domain to
   `<sandbox>/.autoinfo/byom/provenance.jsonl`:
   `domain / harness / model / rounds / answers_sha256 / rc / reason /
   duration_s`.

Plan/answers for nightly live at `.autoinfo/byom/<domain>-plan.jsonl` and
`.autoinfo/byom/<domain>-answers.jsonl`. Missing answers or a missing plan
never crash the loop: rc 4 with no pending ids stops with `pending_no_ids`.

## Running

Standalone single domain (sandbox = repo root):

```bash
python scripts/byom_loop.py --domain medical-research --sandbox . \
    --batch-size 1 --max-rounds 8
```

Through the nightly stage (agent loop is the default):

```bash
python scripts/nightly_process.py --domain medical-research \
    --since-days 7 --newest-first
```

Legacy provider path (E4 fallback, unchanged behaviour except explicit
`--engine llm`):

```bash
python scripts/nightly_process.py --domain medical-research --engine llm
```

## Budget / time baseline (M9 measurement)

- 21 domains in one nightly run: `processed=205`, wall clock `1.25h`,
  every domain finished `rc 0`.
- Because the agent loop needs one harness round per pending batch, budget by
  domain count rather than by the old LLM seconds-per-item estimate; keep
  `--max-seconds` (default 2400) / `--timeout` high enough for at least one
  harness round per due domain.

## Zero-key note

The loop is designed for 0 provider keys. `autoinfo process --engine agent`
only needs the plan/answers files; the harness model (BYOM) writes answers.
`--engine llm` still requires the legacy LLM configuration / keys.
