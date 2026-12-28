"""Bounded LLM review pass for rendered products (M5.4 B).

One review round asks the reviewer prompt for a JSON list of locatable issues
(verbatim ``quote`` + ``replacement``), applies exact one-shot replacements,
and re-runs the deterministic content checks.  At most ``max_rounds`` rounds.

Fail-open by contract: no LLM key, transport error, or unparseable JSON leaves
the text untouched and never raises.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from autoinfo.config import Config
from autoinfo.output.content_checks import ContentIssue, deterministic_issues
from autoinfo.prompts import render_prompt

logger = logging.getLogger("autoinfo.output")


def _response_text(response: Any) -> str | None:
    content = getattr(response, "content", None)
    if content is None:
        content = response
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        return json.dumps(content)
    return None


def _parse_issue_list(raw: str) -> list[dict[str, Any]] | None:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError, ValueError):
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return None
        try:
            data = json.loads(match.group(0))
        except (json.JSONDecodeError, TypeError, ValueError):
            return None
    if not isinstance(data, dict):
        return None
    issues = data.get("issues")
    if issues is None:
        return []
    if not isinstance(issues, list):
        return None
    return [item for item in issues if isinstance(item, dict)]


def _describe_issue(issue: ContentIssue) -> str:
    quote = issue.quote if len(issue.quote) <= 120 else issue.quote[:120] + "…"
    return f"{issue.kind}: {issue.detail} | quote={quote!r}"


def _ask_reviewer(
    text: str,
    product_type: str,
    language: str,
    llm_config: Config | None,
    call_fn: Any,
) -> list[dict[str, Any]] | None:
    prompt = render_prompt(
        "content_reviewer",
        product_type=product_type,
        language=language or "unknown",
        body=text,
    )
    response = call_fn(
        [{"role": "user", "content": prompt}],
        config=llm_config,
        task="content_review",
        json_mode=True,
    )
    raw = _response_text(response)
    if raw is None:
        return None
    return _parse_issue_list(raw)


def review_and_repair(
    text: str,
    *,
    product_type: str,
    language: str,
    llm_config: Config | None = None,
    max_rounds: int = 2,
) -> tuple[str, list[str]]:
    """Review *text* with a bounded LLM pass and return ``(text, unresolved)``."""
    if not text or max_rounds <= 0:
        return text, []

    from autoinfo.output import _llm_key_available, call_with_fallback

    if not _llm_key_available(llm_config):
        return text, []

    current = text
    skipped: list[str] = []
    for _ in range(max_rounds):
        try:
            listed = _ask_reviewer(
                current, product_type, language, llm_config, call_with_fallback
            )
        except Exception:
            logger.debug("Content review skipped (fail-open)", exc_info=True)
            break
        if listed is None:
            break

        changed = False
        round_skipped: list[str] = []
        for item in listed:
            quote = item.get("quote")
            replacement = item.get("replacement")
            problem = str(item.get("problem") or "issue")
            if not isinstance(quote, str) or not quote or not isinstance(replacement, str):
                continue
            if quote not in current:
                round_skipped.append(f"review quote not found: {problem} | quote={quote!r}")
                continue
            if quote == replacement:
                continue
            current = current.replace(quote, replacement, 1)
            changed = True

        skipped.extend(round_skipped)
        if not changed:
            break

    unresolved: list[str] = []
    seen: set[str] = set()
    for description in skipped:
        if description not in seen:
            seen.add(description)
            unresolved.append(description)
    for issue in deterministic_issues(current, product_type=product_type, language=language):
        description = _describe_issue(issue)
        if description not in seen:
            seen.add(description)
            unresolved.append(description)
    return current, unresolved
