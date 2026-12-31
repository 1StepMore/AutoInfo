# Issue #1321 — BYOM `engine=agent` yield 77% vs `llm` 84% (diagnosis)

Date: 2027-01-01 · branch `fix/passrate-1321` @ `b164c75d` · no product-code change.

Inputs:

- Agent night (`2026-12-31 18:58` local = `10:58Z`): 16 domains, 205 items in the
  slice, 158 new KB rows (77.1%). Plan/answers JSONL survive in
  `.autoinfo/byom/night-*-plan.jsonl` and `night-*-answers.jsonl`
  (410 requests = 205 extraction + 205 G3), paired with the 13 archived
  `night-20261231-185845/` logs (drive/summary only).
- LLM night (`nightly/process.json`, `generated_at 2026-12-31T01:48:28Z`; ran
  `2026-12-30 23:00Z → 2026-12-31 02:00Z`): 21 domains, 249 processed,
  210 new KB rows (84.3%). Read from `autoinfo.db` (`processing_items`,
  `entries`) + the cached raw items.

## Verdict

The agent answers did **not** pass G1–G3 less often than the `llm` path, and
there is no answer-contract / schema drift / prompt-shape defect. The 7.3-point
gap decomposes into:

1. **~5.2 pts — 13 re-processed items (pre-existing ledger bug, not BYOM).**
   13 of the agent night's 205 items were already processed by the LLM night
   (10 `tech-ai-developer` Stack Exchange + 3 `general-news`). They produced
   **0** new rows (6 rejected as title-only, 7 URL-duplicate re-stores that
   updated existing rows) but counted in the 205 denominator. All 13 raw cache
   items have integer JSON `id`s.
2. **~2.0 pts — item mix (sampling).** After removing those 13, the agent night
   is 158/192 = **82.3%**, essentially equal to the LLM night's 175/214 = **81.8%**
   on the 16 domains both nights actually ran (and 84.3% overall). The remainder
   is the share of title-only raw items (`content < 50` chars), which
   `KBStore.store_entry` rejects deterministically regardless of engine:
   34/192 = 17.7% on the agent night vs 38/249 = 15.3% on the LLM night.

## Method

- **Answer contract audit** — every agent extraction/G3 answer was parsed with
  the same helpers the pipeline uses (`parse_json_response`,
  `G3RelevanceScoring._parse_score`) and checked for field presence/types.
- **Exact offline replay** — each plan extraction request was mapped 1:1 to its
  cached `collections/<domain>/<source>/<date>/<id>.json` item; a sandbox with a
  snapshot of `autoinfo.db` (pre-night rows only) + `.autoinfo/config.yaml` +
  the plan/answers was driven with
  `autoinfo process --domain D --engine agent --resume-from start --batch-size N
  --newest-first --json`. Replay reproduced `kb_entries_created` for 15/16
  domains; for `tech-ai-developer` it yields 29 store successes vs 22 new DB
  rows, and the 7 difference is exactly the 7 URL-duplicate updates of entries
  already created by the LLM night.
- **LLM-night baseline** — `processing_items` rows in the night window, matched
  to raw items (content length, id type) and to `entries` (new rows, relevance
  score, dedup_status) in the same window.

## Results

### Answer contract (agent night, 205 items)

| check | result |
|:--|--:|
| extraction answers that are valid JSON | 205/205 |
| `tl_dr` + `key_points` + `entities` + `relevance_score` present | 205/205 |
| wrong top-level types | 0 |
| entities missing/invalid `type` | 0 / 879 |
| empty `tl_dr` | 0 |
| G3 answers parsed as a plain 0–100 integer | 205/205 |
| extraction failures / parse errors | 0 |

The plan messages already carry the exact field names and G3's "return only a
number" contract; the agent followed it. No tightening or hint change needed.

### Gate outcomes

| gate | agent night (205) | LLM night |
|:--|--:|--:|
| G1 flagged | 0/205 | advisory (never blocks) |
| G2 not passed | 34/205 (16.6%) | duplicates 35/210 (16.7%) |
| G3 pass (`score ≥ 30`) | 146/205 (71.2%) | 127/210 (60.5%) |
| G3 pass among stored | 114/165 (69.1%) | 127/210 (60.5%) |
| G7 flagged (soft only) | 14/205 (6.8%) | — |
| `extraction_failed` | 0 | 2 empty-summary entries; 3 domains exit 2 (4 req/min rate limit) |
| `passed_gates` (G1+G2+G3) | 87/205 (42.4%) | ≥100/249 (≥40.2%) |

The LLM-night G3 scores were real LLM scores, not the lexical fallback (only
9/220 matched `_lexical_score`). So the agent answers passed G1–G3 at least as
often as the LLM baseline, not less.

### Why the KB-entry yield differs

`KBStore.store_entry` returns `None` when the **raw** `item.content` has fewer
than `MIN_KB_CONTENT_CHARS` (50) characters — deterministic, engine-independent,
and unrelated to the extraction answer.

| bucket | agent night (205) | LLM night (249) |
|:--|--:|--:|
| stored, new row | 132 | — |
| duplicate `fuzzy_title` (stored, new row) | 26 | — |
| duplicate `url` (re-store updates existing row; no new row) | 7 | 1 |
| rejected: raw `content < 50` | 40 (19.5%) | 38 (15.3%) |
| error / G0 / pending / gate_skipped | 0 | 0 |
| KB entries created (`store_entry` success) | 165 | 211 |
| **new KB rows** | **158 (77.1%)** | **210 (84.3%)** |

### Decomposition of the 7.3-pt gap

| step | rate |
|:--|--:|
| agent night as reported | 158/205 = 77.1% |
| remove the 13 already-processed int-id items | 158/192 = 82.3% (gap shrinks 5.2 pts) |
| LLM night, same 16 domains | 175/214 = 81.8% |
| LLM night, all 21 domains | 210/249 = 84.3% |

Remaining ~2 pts on the comparable subset is item mix (title-only share).

## Separate pre-existing bug found (not fixed under #1321)

`Item.from_dict` (`src/autoinfo/models.py`) coerces `title`, `content`,
`source_url` to `str` (#180) but leaves `id` exactly as loaded from JSON.
`_mark_processed` stores `str(item.id)` in `processing_items` and
`_read_processed_ids` returns strings, so
`it.id not in processed_ids` is always true for integer-id items. Across
`collections/` there are 153/9344 such raw items (`tech-ai-developer` 109,
`general-news` 44). They are never recorded as done and are re-processed on
every run (the night driver answered them again and counted them again).

This is pre-existing (ledger work of #596, id coercion #1057), affects the
`llm` engine identically, and is unrelated to the BYOM answer contract. A
separate fix (coerce `id` to `str` in `Item.from_dict`, one line next to the
existing #180 coercion, plus a regression test) should be its own issue/PR.

## Conclusion

#1321 is **not** an answer-contract / prompt / gate issue — no code change is
warranted here. The observed 77% vs 84% is a measurement artifact of (1) two
different backlog samples and (2) the pre-existing integer-id ledger bug
re-processing 13 items that the LLM night had already consumed.
