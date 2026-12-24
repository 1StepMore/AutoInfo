# MCP Tool Inventory

> Extracted from `founder-expectations.md §12.11`. References: all F-numbers — every feature has a corresponding MCP tool surface.
> **Keystone matrix:** [`docs/dev/cross-dimensional-catalog.md`](../cross-dimensional-catalog.md) — MCP tools are the B2 (Direct Agent) interface to every A1-A7 pipeline capability. The CD catalog's B2 row shows which stages have full tool coverage and which have gaps.

**151 tools across 35 categories** (baseline refreshed 2026-11-06; matches live `_full_tool_list()` and `doc_inventory --check`). Phase 4 adds 1 new category (Delivery Schedule) and 4 new tools: `generate_cross_domain_report`, `add_delivery_schedule`, `list_delivery_schedules`, `remove_delivery_schedule`. v1.8.1 added `configure_llm` to the System category for agent-oriented BYOK setup, plus `simplify_content` (Simplification category, E14 CEFR-parameterized content simplification). `test_llm_connection` (System category) probes LLM connectivity through the configured fallback chain. v1.8.0 added a 12-tool batch + 1 new category (Audit): `get_tool_count`, `topic_group_add`, `topic_group_remove`, `clean_cache`, `create_kb_entry`, `knowledge_graph_export`, `cefr_batch`, `email_config`, `get_feeds`, `cost_dashboard`, `cost_allocation`, `query_audit_log`. v1.5 added 3 categories (Quality Gate Config, Product, Alert Rules). v1.6 adds 5 categories (End User, Cost, Data Privacy, Knowledge Lifecycle, Observability). v1.6.2 adds a 12-tool batch: `reindex_kb`, `find_similar_items`, `get_budget_thresholds`, `set_budget_thresholds`, `list_active_deliveries`, `get_delivery_log`, `get_billing_summary`, `get_enduser_history`, `get_enduser_products`, `get_enduser_usage`, `get_enduser_invoice`, `query_delivery_log`.

---

| Category | Tools |
|----------|-------|
| **System** | `health_check`, `diagnose_system`, `get_config`, `list_available_models`, `get_tool_count`, `configure_llm`, `test_llm_connection` |
| **Discovery** | `list_domains`, `list_available_platforms`, `get_domain_schema`, `get_effective_llm_config`, `list_output_templates`, `activate_domain`, `deactivate_domain`, `get_domain_config` |
| **Domain** | `add_domain`, `remove_domain` |
| **Source** | `add_source` (idempotent), `add_sources` (batch), `remove_source`, `test_source` (with extract_fields + tier warnings), `list_sources`, `get_source_health`, `get_feeds` |
| **Topic** | `add_topic`, `remove_topic`, `list_topics`, `list_keywords`, `approve_keyword`, `reject_keyword`, `suggest_keywords`, `topic_group_add`, `topic_group_remove` |
| **Collection** | `collect_sources` (with dry_run, domain-less), `get_collection_progress`, `get_collection_status`, `process_collection` (with batch, check_factual, check_translation), `get_processing_progress`, `batch_run`, `clean_cache` |
| **KB** | `search_knowledge_base` (hybrid: FTS5+vector, paginated; `filter_custom_fields` faceted filter — dict of dot-paths into `custom_fields`, `""` = presence, non-empty = exact match, path-injection validated), `get_kb_entry`, `list_summaries`, `get_summary`, `create_kb_entry` (direct Raw-tier with source metadata), `create_kb_draft` (from Raw only), `reject_kb_draft`, `promote_kb_draft` (agent promotion Draft→Wiki), `demote_kb_wiki` (director-only), `force_promote` (director-only), `promote_pending`, `list_kb_tier`, `reindex_kb`, `flag_for_knowledge_base` |
| **KB Relations** | `link_items`, `get_item_relations` |
| **KB Versioning** | `get_entry_history`, `restore_entry_version` |
| **KB Monitor** | `get_collection_stats`, `get_collection_diff` |
| **KB Graph** | `query_knowledge_graph`, `knowledge_graph_export` |
| **Output** | `list_output_templates`, `generate_digest` (with `product` param — selects a differentiated product template, e.g. `magazine-digest`), `generate_report` (Markdown/JSON/HTML/Audio/Agent/Video/EPUB/Audiobook; `product` param for `premium-briefing` / `enterprise-briefing`; `video` renders via HyperFrames HTML+GSAP→MP4), `generate_cross_domain_report`, `generate_tutorial`, `generate_presentation`, `localize_content` |
| **Export/Import** | `export_kb`, `import_kb` |
| **CEFR** | `classify_cefr` (EN/ZH/JA LLM-based classification), `cefr_batch` (batch classification) |
| **Keywords** | `approve_keyword`, `reject_keyword`, `suggest_keywords` |
| **Email** | `send_email_digest`, `email_config` |
| **Q&A** | `query_collected` (FTS5 + LLM synthesis with source citations) |
| **Custom Extraction** | `extract_fields`, `get_extraction` |
| **Cron** | `list_schedules`, `add_schedule`, `remove_schedule`, `run_schedules`, `get_schedule_status` |
| **Source Health** | `get_source_health`, `rate_item`, `get_feeds` (RSS feeds, supports format="rss") |
| **Projects** | `init_project`, `list_projects`, `get_project_assets`, `archive_project` |
| **Monitor** | `list_active_collections`, `list_active_deliveries`, `get_channel_health` |
| **Webhooks** | `set_domain_webhooks`, `get_domain_webhooks` |
| **Quality Gate Config** | `get_gate_config`, `set_gate_config` |
| **Product** | `list_products`, `get_product` |
| **Alert Rules** | `add_alert_rule`, `get_alert_rules`, `remove_alert_rule` |
| **End User** | `send_to_enduser`, `get_enduser_history`, `get_enduser_products`, `query_delivery_log`, `get_delivery_log`, `activate_trial`, `check_trial_expiry`, `update_preferences`, `get_preferences`, `get_subscription_status`, `enduser_create`, `enduser_get`, `enduser_update`, `enduser_delete`, `enduser_list` |
| **Cost** | `get_billing_summary`, `get_budget_thresholds`, `set_budget_thresholds`, `create_checkout_session`, `get_enduser_usage`, `get_enduser_invoice`, `cost_dashboard`, `cost_allocation` |
| **Data Privacy** | `soft_delete_entry` (with purge flag), `restore_entry`, `export_user_data`, `delete_user_data` |
| **Knowledge Lifecycle** | `compare_versions`, `find_similar_items`, `merge_items`, `get_domain_decay`, `mark_stale`, `calculate_freshness_score`, `recommend_content`, `simplify_content` |
| **Observability** | `trace_item`, `get_metrics`, `get_prometheus_metrics`, `diagnose_system` |
| **Audit** | `query_audit_log` (immutable audit log query) |
| **Agent Callbacks** | `set_agent_callback`, `list_agent_callbacks`, `remove_agent_callback` |
| **Delivery Schedule** | `add_delivery_schedule`, `list_delivery_schedules`, `remove_delivery_schedule` |
| **Validation** | `list_validation_scenarios` (list available Agent-native scenarios; 185 scenarios (82 functional + 103 regression); each entry carries a `regression: true/false` bool field — regression entries also carry `regression_issue`), `run_validation_scenario` (execute a scenario in-process: each step makes a real MCP/CLI/HTTP call and asserts on the `{success, data}` envelope; `llm_assert` steps run a real model call; env-gated steps report `unconfigured` when BYOK keys are missing — parameters: scenario (required), steps (optional, 1-based indices)), `get_coverage_report` (classify the 126 stage×user cells + 72 founder expectations into exactly one committed state with zero-unclassified enforcement; T-A-02/T-A-07), `run_all_validation_scenarios` (run the full live scenario library as one suite and persist a single aggregate run whose `scenarios[]` array holds every per-scenario result, so `scripts/validation_report.py` renders the whole suite from one run; parameters: save_results (default true), timeout (default 180s); R-S-05). Scenarios in `src/autoinfo/mcp/scenarios/` (functional flat + `regression/` subdirectory, recursive-glob auto-load); authoring contract in `docs/dev/validation-scenario-contract.md`. |

All tools accept `domain` parameter where applicable. Pagination (`limit`/`offset`/`total_count`) on all list/search tools.

## Default surface (B3 #1182)

The 151-tool catalog is still registered (`_TOOL_DISPATCH` and
`_full_tool_list()` are unchanged; the governance fact `mcp_tools=151` still
holds), but the default `tools/list` advertises 8 workflow-level entries.
`AUTOINFO_MCP_SURFACE=full` (aliases `legacy` / `flat`) restores the flat
catalog; read-only mode keeps its 4-tool whitelist in either mode.

Each business entry takes `{action: <catalog tool name>, params: <object>}`
and dispatches through the same path as a flat call (param aliases, readonly,
director-only, LLM-key gate, audit).

| Workflow entry | Category | Catalog tools |
|:--|:--|--:|
| `workflow_status` | status | 7 |
| `workflow_collect` | collect | 34 |
| `workflow_knowledge` | knowledge | 44 |
| `workflow_output` | output | 9 |
| `workflow_deliver` | deliver | 22 |
| `workflow_admin` | admin | 35 |
| `workflow_discover` | meta | — |
| `workflow_call` | meta | — |

`workflow_discover` returns the six categories (`action="categories"`), one
category's tools (`action="tools"`, `params={"category": ...}`), a catalog
tool's original `inputSchema` (`action="schema"`, `params={"tool": ...}`), or
a substring search over names and descriptions (`action="search"`,
`params={"query": ...}`). `workflow_call` (`tool` + `arguments`) reaches any
catalog tool by name, including the three director-only tools, which remain
subject to the `DirectorOnly` dispatch gate. The payload-cost table below
measures the `full` surface.

## Payload cost (measured)

`tools/list` ships the tool inventory at session start, so its size is a real
per-session cost for an agent. A bare token number is not reproducible: it moves
with the tokenizer, the view, and the serialization. All three are pinned here.

- **Views**: `director` = all 149 declared tools; `agent` = the three
  `_DIRECTOR_ONLY_TOOLS` removed (146); `readonly` = the `_READONLY_TOOLS`
  whitelist (4).
- **Shapes**: `wire` = `tool.model_dump(mode="json", exclude_none=True)` per
  tool, wrapped as `{"tools": [...]}`, compact JSON (`ensure_ascii=False`,
  `separators=(",", ":")`), UTF-8 bytes; `input-only` = `{name, description,
  inputSchema}` with default `json.dumps` separators (the shape issue #562's
  repro used).
- **Tokenizer**: tiktoken `cl100k_base` and `o200k_base`.
- **Unit**: one `tools/list` response. A client that re-injects the list every
  turn multiplies these numbers by the turn count.
- **Reproduce**: `.venv/bin/python scripts/mcp_payload_cost.py` (`--json` for
  machine output).

| View | Shape | Tools | Bytes | cl100k_base | o200k_base |
|:--|:--|--:|--:|--:|--:|
| director | wire | 149 | 101,249 | 21,804 | 22,251 |
| agent | wire | 146 | 99,143 | 21,320 | 21,763 |
| readonly | wire | 4 | 4,660 | 1,014 | 1,039 |
| director | input-only | 149 | 106,004 | 26,358 | 26,373 |
| agent | input-only | 146 | 103,816 | 25,800 | 25,818 |
| readonly | input-only | 4 | 4,871 | 1,219 | 1,222 |

Issue #562's baseline (25.8k tokens / 103,816 B) is the **agent + input-only**
row and remains reproducible. Before #588 the wire shape also carried the same
149-copy `outputSchema` (143,040 B = 58.6% of the director payload, `distinct =
1`); that shared schema was removed (ADR 0010), so `wire` no longer contains it.
`wire` is now smaller than `input-only` despite carrying more fields because
`wire` drops `None` values and uses compact separators.

A change to the tool surface or to the serialization moves these numbers and
must update this baseline.

*Baseline measured 2026-11-06 on `main` at 151 tools (previous: 149 on 2026-10-22, after #588).*

## Collector Handlers (30 total)

`list_available_platforms` advertises all 29 `VALID_SOURCE_TYPES`. The 30 collector handlers (in `src/autoinfo/collectors/`) cover:

| Handler | Source Type(s) | Notes |
|---------|---------------|-------|
| `pubmed.py` | `api` (name contains "pubmed") | PubMed E-utilities REST API |
| `rss.py` | `rss` | Generic RSS/Atom feeds |
| `web.py` | `web` | trafilatura-based web scraping |
| `web_playwright.py` | — (not registry-dispatched) | Playwright variant for JS-rendered pages; the `web` type resolves to `web.py` |
| `webhook.py` | `webhook` | Inbound HMAC webhook (no `_build_handler` dispatch) |
| `email_imap.py` | `email` / `email_imap` | IMAP email ingestion |
| `pdf.py` | `pdf` | PyMuPDF PDF parsing |
| `http_api.py` | `api` (wildcard fallback) | Generic REST API (Alpha Vantage, FRED, SEC EDGAR, etc.) |
| `semantic_scholar.py` | `api` (name contains "semantic") | Semantic Scholar API |
| `dblp.py` | `dblp` | DBLP computer science bibliography |
| `openalex.py` | `openalex` | OpenAlex scholarly works |
| `uspto.py` | `api` (name contains "uspto") | USPTO patent search |
| `nyt.py` | `nyt` | NYT API |
| `reddit.py` | `reddit` | Reddit posts |
| `spotify.py` | `spotify` | Spotify podcasts |
| `youtube.py` | `youtube` | YouTube videos |
| `bilibili.py` | `bilibili` | Bilibili videos |
| `apple_podcasts.py` | `apple_podcasts` | Apple Podcasts (iTunes Search API) |
| `ap_api.py` | `ap_api` | Paid AP API |
| `reuters_mcp.py` | `reuters_mcp` | Reuters MCP |
| `quandl.py` | `quandl` | Quandl/Nasdaq Data Link |
| `yahoo_finance.py` | `yahoo_finance` | Yahoo Finance |
| `ssrn.py` | `ssrn` | SSRN working papers (HTML search, no REST API) — **v1.8.1** |
| `gdelt.py` | `gdelt` | GDELT DOC 2.0 news events — **v1.8.1** |
| `hackernews.py` | `hackernews` | Hacker News official Firebase API (two-step fetch) — **v1.8.2** |
| `huggingface.py` | `huggingface` / `kaggle` | HuggingFace Hub + Kaggle datasets (dual provider) — **v1.8.1** |
| `unpaywall.py` | `unpaywall` (`core` is config-accepted but not pull-collectable) | Unpaywall + CORE OA fulltext, selected by `provider` (`unpaywall` default / `core`) — **v1.8.1** |
| `akshare.py` | `akshare` | AKShare open financial data (no key) — **M2 (2026-08-05)** |
| `sec_edgar.py` | `sec_edgar` | SEC EDGAR filings (ticker→CIK→filings, no key) — **M2 (2026-08-05)** |
| `edx_sitemap.py` | `edx_sitemap` | edX course sitemap crawl (robots.txt RFC 9309 gate, no key) — **M2 (2026-08-05)** |
