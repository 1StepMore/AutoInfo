# 矩阵归属（模态分工）

> owner 2026-11-19 定：**视频 / 语音 / 图片 = code profile（本机 code 侧）**；**文本 = owner 侧 agent / harness**。
> 判定口径见 `docs/dev/matrix-verdict-policy.md`（跨仓契约，勿只改本仓副本）。

## 谁跑哪些格

本仓 capability 矩阵 = **81 格**（3 domain × 27 已实现 product:format）。

| 模态 | 格（product:format）| 格数 | Owner | 跑法 |
|:--|:--|--:|:--|:--|
| 语音 | `digest:audio` `report:audio` | 6 | **code** | `--only digest:audio --only report:audio` |
| 有声书 | `digest:audiobook` `report:audiobook` | 6 | **code** | `--only digest:audiobook --only report:audiobook` |
| 视频 | `report:video` | 3 | **code** | `--only report:video` |
| 文本 | markdown 24 / html 18 / agent 12 / json 6 / epub 6 | **66** | **owner 侧** | 同上，按 format 逐类 `--only` |

命令模板（本机）：

```bash
.venv/bin/python scripts/capability_matrix.py \
  --domains ai-commercial,language-learning,medical-research \
  --only report:video --force \
  --out docs/dev/validation-reports/capability-27x3
```

报告落点：`docs/dev/validation-reports/capability-27x3/`（`matrix.json` + `matrix.md`）。
覆盖矩阵（`scripts/coverage_matrix.py`）与全矩阵执行器（`src/autoinfo/validation_matrix.py`）同样按此分工念：**音视频格＝code，文本格＝owner 侧**。

## 现状（文本侧 2026-11-19 本机重验；音视频 2026-11-14 本机跑，未提交）

- 文本 **L3 达标 66/66 全绿**（三域各 22/22，全部 keyed 真生成）。路径：修 `detect_llm_available`
  key 解析漂移 → 两域重采（ai-commercial +104、medical-research +40 条 KB entries）→ 按口径只重跑红格。
  判定与四轮证据：`docs/dev/validation-reports/capability-27x3/text-66-verdict-2026-11-19.md`。
  flaky 1/66（1.5% < 10% 停刷线）。
- 音视频（11-14 旧值，未重跑）：L3 10/15，3 格生成报错、2 格源过期——仍待 code 侧重跑。
  `matrix.json` 里对应 15 行是 10-27 assert 旧行，不代表本次判定。

## 硬规矩

- 提交矩阵产物前必须**先重跑**；不许手改数字。
- 仓里提交的 `matrix.md` 是 2026-10-28 的（#642），**已滞后于代码**，以重跑为准。

## 3 个 ⛔ 格（`report:video` × 三域）—— 2026-12-12 定性

跨仓矩阵（2026-12-10）把这 3 格林标记为 ⛔ `blocked-render-timeout`。这不是「视频没实现」，是**这台机器的渲染预算不够**：

- 格：`report:video@ai-commercial` / `report:video@language-learning` / `report:video@medical-research`
- 判定代码：`scripts/capability_matrix.py:523`（`blocked-render-timeout` 分类）、`:1019`（per-cell 兜底，单格异常不再中断整批）
- 触发命令：`bun x hyperframes render --quality draft` 在默认预算内没出片
- 框架侧已修：AutoInfo#1063（超时不再整批 traceback 退出且零产物，改为按格记 ⛔）

**复发判据（双向）**：默认预算内仍 `blocked-render-timeout` ⇒ 仍是环境缺；一旦这三格转 `L3`（出片且 l2 通过）⇒ 说明渲染环境已武装，**必须删掉本节**。

复验：

```bash
.venv/bin/python scripts/capability_matrix.py \
  --domains medical-research,language-learning,ai-commercial \
  --only report:video --force --out /tmp/video-check
```
