# 凭据坏了怎么办（401 / 429 / 超时 / 无 key）

> 这是 `AGENTS.md` 的「LLM Configuration」段的下沉细节：`AGENTS.md` 有 200 行硬顶（C3），
> 所以处置表放在这里，入口只留一行指针。

| 症状 | 系统行为 | 怎么修 |
|:--|:--|:--|
| `blocked:no-llm-key`（rc=**1**） | **开跑前就停**：0 条目落库、0 行 `Missing credentials` 日志 | `export AUTOINFO_LLM_API_KEY=<你的 key>`，或在 `.autoinfo/config.yaml` 写 `llm.api_key`（可写 `${VAR}`） |
| HTTP `401` / `invalid api key` | **不自动重试**（重试只会再 401） | 换 key；确认 key 与 `base_url` 属于同一服务商 |
| `429` / `rate limit` | 链内退避重试；持续 429 走降级 | 等 ~60s 重跑，或把 `llm.model` 换到额度更宽的模型 |
| 连接超时 / connection refused | 判为环境坏，rc=**1** | 查 `base_url`：`127.0.0.1` 指**本机**，不是容器或 WSL 之外 |

## 两个实测数字，别当成卡死

- **推理模型冷启动 60–90s**：`subq-savant-1.4-free` 第一门用了 **68.7s** 才出第一个字。
- **无凭据 fail-fast**：`rc=1` / **4.2s**（加前置探测之前是 180.5s）、`entries` **0** 条、`Missing credentials` **0** 行。

## 失败条目仍会入库

空摘要占位 + 台账标已处理（不丢采集数据）。摘要行会明说 `N item(s) have no usable summary`，
并给出续跑方式：

```bash
autoinfo process --domain <domain> --resume-from start
```

只能用 `start`：`auto` 会跳过已标处理的条目，而那些占位条正是被标处理过的，用 `auto` 救不回来。
