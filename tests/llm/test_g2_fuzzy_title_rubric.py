"""Lock the AI-H3-1 G2 fuzzy-title rubric behaviour (issue #1242).

Rules verified here are generic title-comparison rules (not sample-specific):
reordered/synonym-rewritten headlines converge; version/year changes,
different actions/subjects, question-intent titles, and generic-only titles
do not; the >30-day time window still suppresses duplicates (R6).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from autoinfo.models import Item, KBEntry
from autoinfo.quality import G2Dedup

_BASE = datetime(2026, 12, 20, tzinfo=timezone.utc)


def _check(title: str, existing_title: str, days_ago: int = 2) -> bool:
    item = Item(
        id="candidate",
        source_name="test",
        source_type="api",
        source_url="",
        title=title,
        content="",
        collected_at=_BASE.isoformat(),
        domain="test",
    )
    entry = KBEntry(
        entry_id="existing",
        title=existing_title,
        domain="test",
        tier="01-Raw",
        source_url="",
        collected_at=(_BASE - timedelta(days=days_ago)).isoformat(),
    )
    result = G2Dedup().check(item, [entry])
    return bool(result.details.get("is_duplicate"))


@pytest.mark.parametrize(
    ("title", "existing_title"),
    [
        ("OpenAI 发布 GPT-5.2 模型", "OpenAI 正式发布 GPT-5.2"),
        ("Google 上线 Gemini 3", "Google Gemini 3 上线"),
        ("Anthropic 推出 Claude Opus 4.5", "Anthropic 发布 Claude Opus 4.5"),
        ("字节跳动开源 UI-TARS 桌面代理", "字节跳动开源 UI-TARS 桌面 Agent"),
        ("字节跳动开源 UI-TARS", "UI-TARS 开源，字节跳动"),
        ("谷歌发布 Gemini 3", "Gemini 3 由谷歌发布"),
        ("OpenAI 发布 GPT-5.2", "OpenAI 发布 GPT-5.2 模型，支持 1M 上下文"),
        ("MCP 协议加入 Linux 基金会", "MCP 协议加入 Linux 基金会，成为开源项目"),
        ("Claude Code 更新", "Claude Code 更新了"),
        ("DeepSeek V4.1 发布", "Deepseek V4.1 发布"),
        ("OpenAI 发布 GPT-5", "OpenAI 发布 GPT-5（更正）"),
    ],
)
def test_same_event_rewrites_are_duplicates(title: str, existing_title: str) -> None:
    assert _check(title, existing_title) is True


@pytest.mark.parametrize(
    ("title", "existing_title"),
    [
        ("Claude Code 1.2 更新", "Claude Code 2.0 更新"),
        ("DeepSeek V4.1 开源", "DeepSeek V4.1 评测"),
        ("DeepSeek V4.1 开源", "DeepSeek V4.1 融资"),
        ("微软 Copilot 发布", "微软 Copilot 安全漏洞"),
        ("华为发布盘古", "阿里发布通义"),
        ("2025 年 AI 编程工具排行", "2026 年 AI 编程工具排行"),
        ("GPT-5 发布", "GPT-4 发布"),
        ("Anthropic 发布 Claude Code", "Anthropic 发布 Claude 4.5"),
        ("AI 编程工具", "AI 编程工具哪个好"),
        ("AI 编程工具对比", "AI 绘画工具对比"),
        ("", "AI 编程工具对比"),
    ],
)
def test_distinct_events_are_not_duplicates(title: str, existing_title: str) -> None:
    assert _check(title, existing_title) is False


def test_identical_generic_title_is_duplicate() -> None:
    assert _check("AI", "AI") is True


def test_generic_title_vs_specific_is_not_duplicate() -> None:
    assert _check("AI", "AI 编程工具对比") is False


def test_time_window_outside_30_days_still_suppresses() -> None:
    assert _check("OpenAI 发布 GPT-5.2 模型", "OpenAI 正式发布 GPT-5.2", 31) is False
    assert _check("OpenAI 发布 GPT-5.2 模型", "OpenAI 正式发布 GPT-5.2", 30) is True
