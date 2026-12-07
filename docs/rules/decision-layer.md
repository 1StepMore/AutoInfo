# 判定层条款卡（decision layer）

> **读者 = agent。** 这张卡回答一个问题：哪些「通过 / 不通过」的判断已经写死在代码里、
> 你不得绕过；哪些判断必须交回给人或由你按语义做。不是给最终用户的手册。
>
> **已核实 35 条判定点**（H1=7 / H2=12 / H3=4 / H4=7 / H5=5）。
>
> 取证口径：每条都必须能指到 `src/` 或 `scripts/` 的 `path:line`（或 `path::function`）。
> 测试名经 grep 核实，**不存在就写「无测试覆盖」，不补编**。纯日志级 advisory
> 告警（`logger.warning` 过后继续跑、不影响返回值）不计入判定点。

## 分类定义

| 类别 | 名称 | 判据（为什么必须是代码） |
|:--|:--|:--|
| H1 | 不可逆闸 | 放过去就回不来：覆盖、发布、删除、对外发送。人后悔时数据已经没了 |
| H2 | 数据契约 | 产物 / 接口的形状与语义。错放过去下游直接崩，或产出空壳 |
| H3 | 幂等去重 | 重复执行不得产生第二份副作用（第二条、第二份文件、第二次计费） |
| H4 | 安全边界 | 路径穿越、凭据、越权、非法内容、未授权抓取 |
| H5 | 成本配额 | 计费、限流、额度、并发上限。放过去是烧钱或打爆上游 |

### 枚举口径（为什么是 35 条）

扫描的形态：`src/autoinfo/` 内所有「判定后 raise / 返回失败 / 置 blocked」的分支、名字含
`validate|check|gate|guard|verify|assert_` 的模块与函数，以及 `scripts/` 中在 CI 或维护流程里
产出退出码（0/1/2）的 gate 脚本。

**未计入**两类，因为它们今天不会改变结果，写进卡会误导 agent 以为有拦截：

- `logger.warning` 之后继续返回成功的 advisory 检查（例：`src/autoinfo/output/entries.py:492::_warn_cjk_leak`）。
- 默认 `action="flag"` 的软门：`G1-TosCompliance`（`src/autoinfo/quality.py:567`）与
  `G7-EntityFactConsistency`（`src/autoinfo/quality.py:2082`）出厂都只标记不拦截；
  `G7` 提升为 `block` 需要逐域显式配置。

---

## H1 不可逆闸（7）

### H1-1 删除 03-Wiki 必须由 director 发起

- **条款**：03-Wiki 的软删除与彻底清除（`soft_delete_entry` / `delete_entry`）都必须先过 `_ensure_wiki_delete_allowed`，非白名单 actor 一律抛 `DirectorOnlyError`。
- **为什么**：`delete_entry` 会删索引行并 `unlink` 磁盘文件，没有回滚；软删除虽可 `restore_entry` 复原，但把已发布条目移出检索面仍是对外可见的撤销动作。
- **代码位置**：`src/autoinfo/kb.py:140::_ensure_wiki_delete_allowed`（硬删调用点 `kb.py:1221`，软删调用点 `kb.py:5241`）
- **证据**：`tests/kb/test_director_backdoor.py::TestSoftDeleteWikiGuard`、`::TestPurgeWikiGuard`

### H1-2 降级 03-Wiki 必须由 director 发起

- **条款**：`demote_entry` 在动文件之前先校验 actor，非 director 直接 `DirectorOnlyError`。
- **为什么**：降级把条目从 03-Wiki 挪回 02-Draft，检索面与产物覆盖面当场缩小；这是对外可见的撤销动作，误触发无法自愈。
- **代码位置**：`src/autoinfo/kb.py:4434::demote_entry`（抛错点 `kb.py:4472`）
- **证据**：`tests/kb/test_director_backdoor.py::TestDemoteEntry`

### H1-3 强制提升（绕过准入闸）必须由 director 发起

- **条款**：`force_promote_kb_draft` 只对 director 开放；它是唯一能跳过 provenance / G0 / G1 / G3 / G4 的路径。
- **为什么**：绕过准入等于把未验证内容写进 append-only 的 03-Wiki；一旦落盘就是「已发布」，只能靠降级回滚，而降级又要 director。
- **代码位置**：`src/autoinfo/kb.py:4378::force_promote_kb_draft`（抛错点 `kb.py:4417`）
- **证据**：`tests/kb/test_director_backdoor.py::TestForcePromoteBypass`

### H1-4 Draft→Wiki 必须先过准入闸，判定失败不得移动文件

- **条款**：`promote_kb_draft` 先跑 `check_promotion_admission`；不通过就写 `_failed/<domain>/<entry_id>.md` 标记并在原地抛 `PromotionRejected`，文件永不移动、永不删除。
- **为什么**：如果先搬文件再校验，被拒条目会卡在 03-Wiki 里成为「已发布但没过门」的孤儿；这是 append-only 层最难清理的一种脏数据。
- **代码位置**：`src/autoinfo/kb.py:4156::promote_kb_draft`（判定 `kb.py:4222`，抛错 `kb.py:4224`）；闸本体 `src/autoinfo/promotion.py:154`
- **证据**：`tests/kb/test_promotion.py::TestPromoteAdmissionGate`、`tests/kb/test_kb_draft.py::TestPromoteKbDraft`

### H1-5 02-Draft 只能由 01-Raw 生成

- **条款**：`create_kb_draft` 的每个 `raw_ids` 必须解析到 `tier == "01-Raw"` 的条目，否则 `ValueError`；空列表同样拒绝。
- **为什么**：跳过 01-Raw 就等于跳过 source_url / source_type / source_platform 的采集出处，Draft 变成无源之文，下游 G0 与 provenance 准入全线失守。
- **代码位置**：`src/autoinfo/kb.py:3737::create_kb_draft`（`raw_ids` 空判 `kb.py:3771`，tier 判 `kb.py:3785`）
- **证据**：`tests/kb/test_kb_draft.py::TestCreateKbDraft::test_nonexistent_raw_id_raises_value_error`、`::test_empty_raw_ids_raises_value_error`

### H1-6 归档移动遇到同名目标时跳过，不得覆盖

- **条款**：归档脚本在 `candidate.dst.exists()` 时记入 `skipped_conflict` 并跳过该文件，绝不覆盖既有文件；未加 `--apply` 时任何文件都不移动。
- **为什么**：产物目录里的同名文件可能来自不同批次。覆盖即永久丢失一份已交付产物，而归档脚本没有内容 diff 能力来判断哪一份该保留。
- **代码位置**：`scripts/archive_stale_outputs.py:242`（跳过分支），`--apply` 门槛 `scripts/archive_stale_outputs.py:414`
- **证据**：`tests/test_archive_stale_outputs.py::test_existing_destination_is_skipped_not_overwritten`、`::test_dry_run_is_inert_and_counts_correctly`

### H1-7 交付门判定为 block 时产物必须标记为不可投递

- **条款**：D1 完整性判定 `action == "block"` 时置 `DeliveryOutput.delivery_blocked = True`；取到 `DeliveryOutput` 的调用方必须先检查这个标记再投递。
- **为什么**：产物一旦推到邮件 / RSS / 社媒就收不回来。空壳或残缺报告损害的是读者信任，本地文件删掉也补不回来；标记被忽略等于闸没关。
- **代码位置**：`src/autoinfo/output/gates.py:381`（`delivery_blocked = True`，D1 分支），字段定义 `src/autoinfo/output/contracts.py:60`
- **证据**：`tests/output/test_d1_section_grid.py::test_d1_verdict_grid`、`tests/delivery/test_gate_report_gates.py::TestRunDeliveryGates`

---

## H2 数据契约（12）

### H2-1 G0 三个出处字段缺一不可

- **条款**：`G0SchemaIntegrity.MANDATORY_FIELDS` 要求 `source_url` / `source_type` / `source_platform` 均为非空字符串；frontmatter 若是字符串必须是合法 YAML。
- **为什么**：这三个字段是「这条内容从哪来」的唯一凭证。缺了以后任何下游产物都无法回溯，读者无法核实，X1 跨产物实体冲突检查也失去锚点。
- **代码位置**：`src/autoinfo/quality.py:372`（`MANDATORY_FIELDS`），校验循环 `quality.py:392`
- **证据**：`tests/llm/test_v1_5_quality_gates.py::TestG0SchemaIntegrity`、`tests/quality/test_gate_registry.py::test_g0_counts_exactly_one_invocation_per_item`

### H2-2 G0 判定 block 时条目进 `_failed/` 且不得进入抽取

- **条款**：G0 结果为 `block` 时写 `collections/<domain>/_failed/<item_id>.json`、记 `g0_blocked`、跳过 LLM 抽取与入库。
- **为什么**：让坏条目继续走抽取会把「无出处」固化成一个看起来正常的 KB 条目，并额外付一次 LLM 费用；`_failed/` 是对账时唯一能证明「这条被拦过」的证据。
- **代码位置**：`src/autoinfo/process.py:1320`（block 分支），落盘函数 `process.py:932::_write_failed_item`
- **证据**：`tests/process/test_g0_block_exit_code.py::test_run_processing_counts_g0_blocked_without_an_error`、`::test_cli_json_reports_g0_blocked_and_exits_2`

### H2-3 晋升准入要求 provenance 可解析到 01-Raw

- **条款**：准入组件 (a) 要求 `entry.source_ids` 非空，且每个引用的 01-Raw 条目都能解析出非空的 `source_url` / `source_type` / `source_platform`；解析器缺失时 **fail-closed**。
- **为什么**：`source_ids` 字符串存在不等于出处存在。指针悬空的 Draft 一旦晋升，条目的「来源」就只剩一个失效 id。
- **代码位置**：`src/autoinfo/promotion.py:170`（`PROVENANCE_MISSING`），fail-closed 语义见 `promotion.py:114`
- **证据**：`tests/kb/test_promotion.py::TestProvenance`

### H2-4 D2 产物格式完整性

- **条款**：D2 判定产物格式是否可解析（markdown / html / json / agent JSON-LD），格式不可解析时按 `fallback` 降级重渲染，ToS 受限来源的 RAW 交付按 `block` 拦截。
- **为什么**：把不可解析的产物交给下游渠道，渠道侧会截断或渲染成乱码；对受限来源做 RAW 交付是许可违约，不是排版问题。
- **代码位置**：`src/autoinfo/quality.py:2501::D2FormatIntegrity`，交付侧降级分支 `src/autoinfo/output/gates.py:407`
- **证据**：`tests/llm/test_v1_5_quality_gates.py::TestD2FormatIntegrity`

### H2-5 导出格式必须在白名单内

- **条款**：`export_kb` 只接受 `markdown/json/sqlite/pdf/rss/csv/graphml/agent/bundle/sitemap/epub/mobi`；其余抛 `ValueError` 并列出支持项。
- **为什么**：未知格式若静默通过，会返回一个「成功但没有文件」的结果，调用方（CLI / MCP）拿不到任何错误信号。
- **代码位置**：`src/autoinfo/output/export.py:108`（`Unsupported export format`），dispatch 兜底 `export.py:275`
- **证据**：`tests/kb/test_export.py::TestErrors::test_invalid_format`

### H2-6 目标受众词表封闭

- **条款**：`_normalize_report_audience` 只接受词表内取值；空串归一为 `general`，非法值抛 `ValueError` 并列出合法项。
- **为什么**：受众决定提示词结构（researcher / executive / …）。非法值若被放行，产物会退回通用结构，用户以为选了「投资人视角」实际拿到通稿。
- **代码位置**：`src/autoinfo/output/audience.py:6::_normalize_report_audience`（抛错 `audience.py:20`）
- **证据**：`tests/output/test_audience_validation.py::TestNormalizeReportAudience::test_invalid_audience_raises`

### H2-7 新鲜度过滤清空全部候选时不得产出空壳

- **条款**：`include_stale=False` 且过滤后一条不剩时，plain 路径抛 `StaleSourceError`（`ValueError` 子类）；配置了 `delivery_gates` 时返回 `delivery_blocked=True` 的空产物。两条路径都不允许返回「正常空壳」。
- **为什么**：空壳产物会一路走到交付门并被当成「今天没有新闻」。对读者而言这是产品故障，对系统而言这条路径没有任何错误可观测。
- **代码位置**：`src/autoinfo/output/contracts.py:65::StaleSourceError`，抛出点 `src/autoinfo/output/__init__.py:3288`，gated 分支 `__init__.py:3280`
- **证据**：`tests/output/test_freshness_stale.py::TestStaleSourceGuard::test_all_stale_raises_stalesourceerror`、`::test_all_stale_is_valueerror_subclass`

### H2-8 数据库 schema 比代码新时拒绝启动

- **条款**：`check_schema` 在 `db_version > SCHEMA_VERSION` 时抛 `SchemaVersionError`，只允许旧库向前迁移。
- **为什么**：旧代码读新库会按旧列假设写数据，损坏的是用户唯一的 KB 库；先报错让人升级代码，代价远小于静默写坏。
- **代码位置**：`src/autoinfo/schema.py:149::check_schema`（抛错 `schema.py:174`）
- **证据**：`tests/integration/test_v1_2_integration.py::TestSchemaVersioning::test_check_schema_newer_db_raises`

### H2-9 治理契约必须自洽才放行

- **条款**：`gov.contract.validate` 要求 derive 目标可导入且可调用、gate source 文件存在、每条 scan 排除项都带理由、各 profile 键集一致、每个 decision 的 ADR 文件存在。
- **为什么**：契约是 CI 与文档的事实源。断链的 derive 目标会让「派生数字」在无人察觉的情况下停止更新，文档从此与代码静默漂移。
- **代码位置**：`src/autoinfo/gov/contract.py:235::validate`
- **证据**：`tests/gov/test_contract.py::test_exclusion_without_reason_fails_validation`、`::test_profile_key_set_mismatch_fails_validation`

### H2-10 产物真实性：结构化载荷必须带完整出处

- **条款**：`check_authenticity` 对 JSON/JSONL 载荷逐条要求非空 `source_url`（且不是 `example.com` 占位符）、`source_type`、`source_platform`；md/html 判 N/A。
- **为什么**：交付包里嵌的条目是读者唯一能核对的出处。占位 URL 会让「可核实」变成假象，比不给出处更有害。
- **代码位置**：`src/autoinfo/delivery/gate_report.py:320::check_authenticity`
- **证据**：`tests/delivery/test_gate_report_authenticity.py::TestStructuredJsonPayloads::test_missing_source_url_fails`、`::test_example_com_placeholder_fails`

### H2-11 L0 产物结构检查（quality_gate）

- **条款**：对产物目录执行确定性结构检查（F1 空壳 / F2 占位符 / F3 重复引用 / F4 禁词 / C1 造假条目 / C2 日志泄漏 / C3 CJK 残留 / C4 截断 / C5 出处完整性 / C6 叙事孤儿 / G6 汇率量级 / X1 跨产物实体冲突）；有真缺陷退出 1，纯用法错误退出 2，无缺陷退出 0。
- **为什么**：空壳、占位符、「看起来写完了」的编造条目是 LLM 产物最主要的失败形态；这些缺陷靠人眼审阅成本高且必漏，且 L0 是唯一不依赖 LLM key 的产物级检查。
- **代码位置**：`scripts/quality_gate.py:1661::main`（退出码 `:1745` / `:1748` / `:1754`）
- **证据**：`tests/scripts/test_quality_gate.py::test_f1_tiny_text_fails`、`::test_c1_fake_entry_markers_detected`、`::test_c2_llm_error_text_detected`（注：CI 未接线，强制形态是 `docs/demo-release-standard.md` 的 DoD 勾选）

### H2-12 场景可移植性不得静默跳过失败

- **条款**：运行期枚举出的每个可移植场景，非通过时必须出现在 `KNOWN_RED_BASELINE` 且带理由，否则退出 1；已修复却仍留在基线的条目同样退出 1。
- **为什么**：允许静默跳过失败场景，等于让验证套件自证清白；基线条目修好却不移除，会让「已知红」变成永久免死金牌，以后没人再看得见它是否真的恢复了。
- **代码位置**：`scripts/scenario_portability_gate.py:423`（`unlisted`）、`:427`（`stale`），失败返回 `:440`
- **证据**：`tests/scripts/test_scenario_portability_gate.py::test_unneutralized_delivery_gate_call_is_flagged`

---

## H3 幂等去重（4）

### H3-1 G2 去重：URL / PMID / DOI / 模糊标题

- **条款**：四条匹配按序执行；URL 比对必须走 `canonical_url` 归一（跟踪参数、大小写、尾斜杠不算新条目），模糊标题只在该时间窗内生效。
- **为什么**：同一篇文章重复入库会让产物出现重复段落，并推高 D1 的条目计数，让「今天有几条新闻」这个数字失真。
- **代码位置**：`src/autoinfo/quality.py:725::G2Dedup`（URL 归一 `quality.py:781`）
- **证据**：`tests/llm/test_v1_5_quality_gates.py::TestG2DedupAction`、`tests/collectors/test_collection.py::TestDedupChecker`

### H3-2 重摄取保留既有生命周期状态

- **条款**：同 `entry_id` 重跑时，已有 `active` / `archived` / `deprecated` 状态优先于本轮门禁结果；只有 G3 重评 ≥ 60 才允许 `archived → active`。
- **为什么**：重跑门禁是一次幂等操作，不能把已交付条目降级成 `archived` 从而把它从后续产物里删掉（空壳回归）；`deprecated` 是人的决定，机器永远不能反向修改。
- **代码位置**：`src/autoinfo/kb.py:3244`（`existing_entry` 读取与状态保留分支）
- **证据**：`tests/kb/test_archive_semantics.py::TestReprocessPreservesDeliverableStatus`

### H3-3 同步时重复 `entry_id` 不得互相覆盖

- **条款**：`sync` 扫到两个文件声明同一 `entry_id`，或文件路径与索引记录不一致时，记 `sync_errors` 并跳过该文件，不做覆盖写。
- **为什么**：两个文件抢一个 id 时任何写入都是丢数据的赌博；报告冲突让人去决定，比自动挑一个「赢家」安全。
- **代码位置**：`src/autoinfo/kb.py:5141`（`duplicate entry_id ... already used by`）
- **证据**：`tests/kb/test_entry_id_uniqueness.py::TestReindexCollisions::test_duplicate_entry_ids_are_reported`

### H3-4 条目 id 由内容指纹派生，同源重摄取命中同一 id

- **条款**：`entry_id` 必须由 `_source_fingerprint(basis)` 派生（basis = source_url，缺省 item id，再缺省 title+content），不得回退成「domain-topic-slug」拼接。
- **为什么**：slug 拼接让同标题的两条内容塌到同一个 id 和同一个文件名，后写覆盖先写（历史事故：2937 个 tier 文件中 161 个对检索不可见）。
- **代码位置**：`src/autoinfo/kb.py:310::_source_fingerprint`
- **证据**：`tests/kb/test_entry_id_uniqueness.py::TestStoreEntryIdentity::test_same_source_and_day_updates_one_entry`、`::test_fingerprint_is_stable_for_the_same_source`

---

## H4 安全边界（7）

### H4-1 robots.txt 未授权路径不得抓取

- **条款**：`check_url_allowed` 按 RFC 9309 判定（最长匹配优先、等长偏好 Allow、空 Disallow 为无操作）；判定为不允许时采集器抛 `RobotsDisallowed`。**robots.txt 不可达时 fail-open**（RFC 9309 §2.3.1），但必须记日志。
- **为什么**：未经许可抓取是越权访问他人资源，会把整个产品拖进许可纠纷；fail-open 是有意选择（不可达不等于禁止），不是漏洞。
- **代码位置**：`src/autoinfo/collectors/robots.py:198::check_url_allowed`，异常类 `robots.py:70::RobotsDisallowed`
- **证据**：`tests/collectors/test_robots_gate.py::test_check_blocks_when_robots_disallows`、`::test_check_fails_open_when_robots_unreachable`、`::test_web_fetch_raises_robots_disallowed_without_page_request`

### H4-2 场景泄漏扫描打不开库时必须报错，不得报「干净」

- **条款**：`_scan_autoinfo_test_leaks` 无法打开或查询 KB 库时抛 `LeakScanError`，不得返回空列表。
- **为什么**：空列表在调用方等价于「没有泄漏」。库坏掉时静默通过，残留就永远没人发现。
- **代码位置**：`src/autoinfo/mcp/validation.py:2095::_scan_autoinfo_test_leaks`（抛错 `validation.py:2112` / `:2121`）
- **证据**：`tests/mcp/test_scenario_leak_guard.py::test_leak_scenario_reports_warning`

### H4-3 原始 LLM 错误文本不得进入 markdown/html 产物

- **条款**：`_contains_raw_llm_leak` 命中时，D2 结果改为 `passed=False, action="fallback"`，触发降级重渲染。
- **为什么**：泄漏进产物的是未重构的 LLM 原始输出——fenced JSON、prompt echo、litellm/BerriAI 错误块、ANSI 转义与 traceback。它既把内部实现暴露给读者，也会把真正的正文挤到后面。
- **代码位置**：`src/autoinfo/output/gates.py:390`（`_leak_detected`），检测器 `src/autoinfo/output/entries.py:454::_contains_raw_llm_leak`
- **证据**：`tests/output/test_render_layer_defects.py::TestLLMLeakDetection::test_clean_product_no_flag`

### H4-4 能力边界 default-deny

- **条款**：`gov.policy.decide` 对未在 profile allow 列表中的动作返回 `FORBIDDEN`（default-deny）；未声明 profile 返回 `UNKNOWN_PROFILE` 且 `attempted=False`。
- **为什么**：allow 列表外的一切都必须被拒。默认放行意味着新加一个动作就自动获得全部权限，而 `attempted` 字段是「真的执行过」的唯一证据，不能靠表查询伪造。
- **代码位置**：`src/autoinfo/gov/policy.py:33::decide`（default-deny 分支 `policy.py:77`）
- **证据**：`tests/gov/test_policy_degrade_escalate.py::TestPolicy::test_default_deny_for_unlisted_action`、`::test_unknown_profile_is_not_attempted`

### H4-5 改动治理路径必须带授权标签

- **条款**：改动 CODEOWNERS 保护路径（CODEOWNERS 文件自身永远受保护）且 PR 无指定标签时，`check_governance_paths` 退出码 1。
- **为什么**：CI 权限事实是唯一的硬边界。没有这条，任何 agent 都能在同一个 PR 里改掉约束自己的规则，提示词层的所有约束随之失效。
- **代码位置**：`scripts/check_governance_paths.py:153`（`FAIL: ... without the '<label>' label`，`return 1` 在 `:156`）
- **证据**：`tests/test_check_governance_paths.py::test_protected_without_label_fails`、`::test_codeowners_file_itself_is_protected`

### H4-6 提交必须本人签名（DCO 身份一致）

- **条款**：`check_signoff_identity` 要求 `Signed-off-by` 地址与作者地址一致；GitHub noreply 作者豁免比对但仍须带签名，bot 与 merge commit 豁免。
- **为什么**：DCO 是作者身份背书，签成别人就是伪造溯源。豁免名单只覆盖「GitHub 自己改写了 author 字段」这一真实人群，不做泛化豁免。
- **代码位置**：`scripts/check_signoff_identity.py:125::main`（失败分支 `return 1` 在 `:155`）
- **证据**：`tests/scripts/test_check_signoff_identity.py::test_real_mismatch_is_reported`、`::test_missing_signoff_on_a_human_commit_is_reported`

### H4-7 人类保留维度禁止机器裁决

- **条款**：`assert_machine_allowed` 对 `HUMAN_RESERVED` 中的维度（`overall` / `AC3-human` / `AC5-director`）抛 `ValueError`；机器只能填机器行，人类维度必须走 `gov escalate`。
- **为什么**：给人类保留维度盖机器章，等于用自动化冒充责任人签字。这个章一旦进验收记录就撤不回来，且会掩盖真实的人为缺口。
- **代码位置**：`src/autoinfo/gov/acceptance.py:40::assert_machine_allowed`
- **证据**：`tests/gov/test_policy_degrade_escalate.py::TestAcceptanceBridge::test_bridge_imports_human_reserved_without_rewriting`、`tests/scripts/test_acceptance_report.py::test_machine_row_rejects_human_reserved_dim`

---

## H5 成本配额（5）

### H5-1 免费版产品数上限

- **条款**：具名用户新建 `(product_type, domain)` 组合且已有产品数达到 `max_products` 时返回 `FREE_TIER_LIMIT`；重复生成同一组合不计数。`user_id=""`（批处理）跳过。
- **为什么**：产品数是计费口径。放过去就是白送额度，而且这个判定在 CLI 与 MCP 两条入口都要生效，漏一条就是可被绕过的收费墙。
- **代码位置**：`src/autoinfo/output/free_tier.py:152::check_free_tier_generation`（判定 `free_tier.py:203`）
- **证据**：`tests/billing/test_free_tier_enforcement.py::TestProductCountLimit::test_second_product_type_blocked_with_envelope`

### H5-2 排程频率不得超过套餐上限

- **条款**：具名用户的投递计划，其**真实 cadence**（由 cron 表达式计数推导，不是 `period` 字段）高于订阅 `max_frequency` 时拒绝，返回 `FREE_TIER_LIMIT`。
- **为什么**：`period` 表示「内容窗口」，不是触发频率。用 `period` 比限额会让 `0 8 * * *` + `period=weekly` 通过周额度限制却每天推送——成本按天烧，账按周算。
- **代码位置**：`src/autoinfo/delivery/frequency_gate.py:160::check_schedule_frequency`（判定 `frequency_gate.py:201`），cadence 推导 `frequency_gate.py:82::derive_cadence`
- **证据**：`tests/billing/test_free_tier_enforcement.py::TestCadenceGateContradiction`、`::TestScheduleFrequency`

### H5-3 premium / enterprise 内容需要订阅或单篇授权

- **条款**：`check_access` 对 `premium` / `enterprise` 级别逐级比对用户 tier；带 `article_id` 且已购单篇时优先放行。
- **为什么**：这是计费与授权事实的唯一判定点。放过去等于把付费内容免费发出，而内容一旦被读到就无法回收。
- **代码位置**：`src/autoinfo/billing.py:705::check_access`
- **证据**：`tests/cli/test_cli_mvp.py::TestMvpInitHappyPath::test_check_access_premium_allowed_without_stripe`、`tests/api/test_storefront.py::TestProductDetail::test_detail_with_user_id_blocks_access_for_premium`

### H5-4 处理并发上限 16

- **条款**：`AUTOINFO_PROCESS_WORKERS` 钳位到 `1..16`，非法值回落到默认 5。
- **为什么**：每个 worker 都并发发起 LLM 调用。上限被突破的直接后果是上游 429 与按量计费飙升，且重试风暴会放大第二次计费。
- **代码位置**：`src/autoinfo/process.py:212::_resolve_process_workers`（`_PROCESS_WORKER_CAP = 16` 在 `process.py:132`）
- **证据**：`tests/process/test_worker_cap.py::TestResolveProcessWorkers`

### H5-5 每 provider 在飞请求上限 4

- **条款**：同一 `(provider, base_url)` 共享一个信号量，宽度默认 4，`AUTOINFO_LLM_MAX_CONCURRENCY` 可覆盖，低于 1 钳到 1。
- **为什么**：fallback 链上的多个模型指向同一网关时必须共享同一个计数器。各自建信号量会让实际并发翻倍，直接触发限流并把降级链变成重试链。
- **代码位置**：`src/autoinfo/llm.py:105::_max_concurrency`、`llm.py:117::get_provider_semaphore`
- **证据**：`tests/llm/test_rate_limit_429.py::TestSemaphoreConcurrency::test_sixteen_concurrent_calls_bounded_to_four`

---

## 已删除 / 明确不做

「不做」也是判定层的一部分：agent 看到这些不要自己去补实现。

| 项 | 结论 | 依据 |
|:--|:--|:--|
| Draft→Wiki 前的人工审批门 | **不做**（rejected alternative） | `docs/adr/0002-draft-to-wiki-agent-promotion.md`「Alternatives considered — Human approve step: rejected」 |
| `user_id` / `actor` 作为鉴权边界 | **不做**（out of scope） | `docs/adr/0012-multi-tenancy-out-of-scope.md`；`src/autoinfo/kb.py:135` docstring 自述 director 白名单为 advisory |
| G4 / G5 默认常开 | **不做**（维持 opt-in） | `docs/dev/plans/agent-infra-remediation-2026-10-30.md:131` 裁决 A→A1；CLI 需 `--check-factual` / `--check-translation` |
| D1–D3 出厂默认启用 | **不做**（`delivery_gates` 未配置即关闭） | `docs/dev/plans/agent-infra-remediation-2026-10-30.md:131`；`src/autoinfo/output/gates.py:29::_resolve_delivery_gate_configs` 无配置返回 `None` |
| 03-Wiki 硬删除（非 director 路径） | **不提供** | ADR-0002「03-Wiki is append-only」；`src/autoinfo/kb.py:140::_ensure_wiki_delete_allowed` |
| 版本历史无限保留 | **不做**（上限 5） | `src/autoinfo/kb.py:1517::_prune_versions(max_versions=5)` |
| G6（汇率越界）放进 `quality.py` 运行时门 | **不做 / 未落地**：G6 只存在于 L0 脚本 | `scripts/quality_gate.py:57`（G6 幅度层）；`docs/agent-infrastructure-audit-2026-10-30.md:116`「G6 不在 quality.py」 |
| best-of-N 重生成后挑一个产物 | **不做**（single-production） | `AGENTS.md`「Single-production discipline」；失败只允许一次受约束重生成后复门 |

## 与 Agent 的分工

判据：**代码负责「要么全对要么全错」的机械命题；agent 负责需要读语义的命题；人负责价值命题。**

### 代码该做（agent 不得代劳、也不得绕过）

- 五类判定点上的一切 `pass/fail`：H1–H5 共 35 条。它们要么依赖确定性事实（字段非空、id 相同、cron 计数、并发计数），要么依赖不可逆代价，都不允许 agent 用「这次应该没事」覆盖。
- 拒绝路径的**副作用形态**：`_failed/` 标记写完、被拒文件原地不动、归档冲突记入 `skipped_conflict` → 这些是判定的一部分，不是日志。agent 补写「反正也拒了」的动作会破坏证据链。
- 计数与配额。

### Agent 该做（代码判不了的）

- **语义质量**：一段话是否真的在说来源里的事实（G4 的 LLM 部分）、译文的术语是否准确（G5）——代码只给结构化 verdict，判断素材由模型产出。
- **诚实对冲**：来源没写就写「未披露」。这是正确行为，G7 明确不 flag 含 hedge 的句子；不要为了「看起来更完整」补数字。
- **拒绝后的处置**：读 `PromotionRejected.reasons` / `sync_errors` / `_failed/*.json`，决定是补 source、改配置、还是升级给人。**不要**为了变绿去改门或改期望。
- **越权升级**：需要 director 才能做的三件事（H1-1/2/3）与人类保留维度（H4-7），agent 的动作是 `gov escalate` / 报告 `ESCALATE: <原因>`，不是自己换 actor。

### 人该做

- 价值判断与主观裁决：`overall` / `AC3-human` / `AC5-director`。
- 改变判定口径本身：阈值、`action`、`max_frequency`、allow/deny 列表。agent 改这些等于自改考题。
- 03-Wiki 的 `status: deprecated` 标记与删除授权。
