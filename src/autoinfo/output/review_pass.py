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


def _message_content(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("content")
    return getattr(message, "content", None)


def _response_text(response: Any) -> str | None:
    content = getattr(response, "content", None)
    if content is None and not isinstance(response, str):
        choices = getattr(response, "choices", None)
        if choices is None and isinstance(response, dict):
            choices = response.get("choices")
        if isinstance(choices, dict):
            choices = [choices]
        if isinstance(choices, (list, tuple)) and choices:
            first = choices[0]
            if isinstance(first, dict):
                message = first.get("message")
            else:
                message = getattr(first, "message", None)
            content = _message_content(message)
    if content is None:
        content = response
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        return json.dumps(content)
    logger.debug("Review response has no extractable text (type=%s)", type(response).__name__)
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


_NUMBER_RE = re.compile(r"\d+")
_URL_RE = re.compile(r"https?://[^\s<>\"'()\[\]{}]+")
_BOLD_LABEL_RE = re.compile(r"(?m)^\*\*[^*\n]+\*\*")
_MD_LINK_RE = re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)")
_BRACKET_LABEL_RE = re.compile(r"\[([^\[\]\n]{1,60})\]")
_LEAK_PHRASES = ("placeholder", "remove this", "todo", "replace with actual")


def _bracket_label_tokens(text: str) -> list[str]:
    """The non-numeric ``[label]`` tokens in *text* (e.g. ``view source``).

    Issue #1330: #1301's link-set guard only fires on a COMPLETE markdown link,
    so a reviewer could still translate the label of ``[View Source]`` by
    quoting the label alone — the two surviving ``[Ver Fonte]`` in the p01
    digest.  A bracket token that carries no digit is a label, not a citation,
    so its set must be preserved verbatim.
    """
    tokens: list[str] = []
    for match in _BRACKET_LABEL_RE.finditer(text):
        body = match.group(1).strip()
        if not body or any(ch.isdigit() for ch in body):
            continue
        tokens.append(body.lower())
    return sorted(tokens)


def _replacement_block_reason(quote: str, replacement: str) -> str | None:
    """Return a reason when *replacement* is not a safe mechanical fix."""
    if _NUMBER_RE.findall(quote) != _NUMBER_RE.findall(replacement):
        return "numeric set changed"
    if set(_URL_RE.findall(quote)) != set(_URL_RE.findall(replacement)):
        return "URL set changed"
    lowered = replacement.lower()
    for phrase in _LEAK_PHRASES:
        if phrase in lowered:
            return f"replacement contains placeholder/instruction phrase {phrase!r}"
    if _BOLD_LABEL_RE.findall(quote) != _BOLD_LABEL_RE.findall(replacement):
        return "markdown bold label set changed"
    if _MD_LINK_RE.findall(quote) != _MD_LINK_RE.findall(replacement):
        return "markdown link set changed"
    if _bracket_label_tokens(quote) != _bracket_label_tokens(replacement):
        return "markdown label set changed"
    return None


_ENTRY_HEADING_RE = re.compile(r"^(?:###|##)\s", re.MULTILINE)
_PARA_SPLIT_RE = re.compile(r"(\n\s*\n)")
_MAX_CHUNK_CHARS = 6000
_MAX_CHUNKS_PER_ROUND = 12

_PT_WORDS = frozenset(
    {"de", "do", "da", "dos", "das", "não", "nao", "para", "que", "em",
     "com", "por", "uma", "um", "os", "as", "ao", "aos", "se", "mais"}
)
_EN_WORDS = frozenset(
    {"the", "of", "and", "that", "is", "for", "with", "to", "in",
     "are", "was", "were", "this", "these", "on", "at", "by"}
)


def _split_long_block(block: str, max_chars: int) -> list[str]:
    if len(block) <= max_chars:
        return [block]
    pieces = _PARA_SPLIT_RE.split(block)
    chunks: list[str] = []
    cur = ""
    for piece in pieces:
        if not piece:
            continue
        while len(piece) > max_chars:
            if cur:
                chunks.append(cur)
                cur = ""
            chunks.append(piece[:max_chars])
            piece = piece[max_chars:]
        if cur and len(cur) + len(piece) > max_chars:
            chunks.append(cur)
            cur = ""
        cur += piece
    if cur:
        chunks.append(cur)
    return chunks


def _split_chunks(text: str, max_chars: int = _MAX_CHUNK_CHARS) -> list[str]:
    if not text:
        return []
    starts = [m.start() for m in _ENTRY_HEADING_RE.finditer(text)]
    if not starts:
        blocks = [text]
    else:
        blocks = []
        if starts[0] > 0:
            blocks.append(text[: starts[0]])
        for idx, start in enumerate(starts):
            end = starts[idx + 1] if idx + 1 < len(starts) else len(text)
            blocks.append(text[start:end])
    chunks: list[str] = []
    for block in blocks:
        chunks.extend(_split_long_block(block, max_chars))
    return chunks


def infer_language(text: str) -> str:
    """Best-effort language inference from the first 2000 characters."""
    sample = text[:2000].lower()
    cjk = sum(1 for ch in sample if "\u4e00" <= ch <= "\u9fff")
    if cjk >= 5:
        return "zh"
    words = re.findall(r"[a-z\u00c0-\u00ff]+", sample)
    if not words:
        return ""
    pt_count = sum(1 for w in words if w in _PT_WORDS)
    en_count = sum(1 for w in words if w in _EN_WORDS)
    if pt_count == 0 and en_count == 0:
        return ""
    return "pt" if pt_count >= en_count else "en"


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
        logger.warning("Content review returned no extractable text; skipping chunk")
        return None
    parsed = _parse_issue_list(raw)
    if parsed is None:
        logger.warning("Content review response was not parseable issue JSON; skipping chunk")
    return parsed


def review_and_repair(
    text: str,
    *,
    product_type: str,
    language: str,
    llm_config: Config | None = None,
    max_rounds: int = 2,
) -> tuple[str, list[str]]:
    """Review *text* with a bounded LLM pass and return ``(text, unresolved)``.

    Issue #1330: the deterministic repairs run FIRST and again after the LLM
    rounds, and they run even without an API key.  The LLM reviewer is an
    opportunistic second line of defence; the mechanical classes it kept
    missing (bullet fragments, unbalanced quotes, mixed labels, curated
    misspellings, title/Further-Reading grounding) are fixed deterministically.
    """
    if not text:
        return text, []

    from autoinfo.output.text_repairs import deterministic_repair

    if not language:
        language = infer_language(text)

    current = deterministic_repair(text, product_type=product_type, language=language)

    if max_rounds <= 0:
        return current, []

    from autoinfo.llm import agent_engine_enabled
    from autoinfo.output import _llm_key_available, call_with_fallback

    if not agent_engine_enabled(llm_config) and not _llm_key_available(llm_config):
        return current, []

    skipped: list[str] = []
    for _ in range(max_rounds):
        chunks = _split_chunks(current)
        issues = deterministic_issues(
            current, product_type=product_type, language=language
        )
        hit: set[int] = set()
        for issue in issues:
            if not issue.quote:
                continue
            for idx, chunk in enumerate(chunks):
                if issue.quote in chunk:
                    hit.add(idx)
                    break
        order = sorted(range(len(chunks)), key=lambda i: (0 if i in hit else 1, i))
        selected = order[:_MAX_CHUNKS_PER_ROUND]

        changed = False
        round_skipped: list[str] = []
        had_response = False
        for idx in selected:
            chunk = chunks[idx]
            try:
                listed = _ask_reviewer(
                    chunk, product_type, language, llm_config, call_with_fallback
                )
            except Exception:
                logger.debug("Content review skipped (fail-open)", exc_info=True)
                continue
            if listed is None:
                continue
            had_response = True
            updated = chunk
            for item in listed:
                quote = item.get("quote")
                replacement = item.get("replacement")
                problem = str(item.get("problem") or "issue")
                if not isinstance(quote, str) or not quote or not isinstance(replacement, str):
                    continue
                if quote not in updated:
                    round_skipped.append(
                        f"review quote not found: {problem} | quote={quote!r}"
                    )
                    continue
                if quote == replacement:
                    continue
                blocked = _replacement_block_reason(quote, replacement)
                if blocked is not None:
                    round_skipped.append(
                        f"review replacement rejected ({blocked}): {problem} | quote={quote!r}"
                    )
                    continue
                updated = updated.replace(quote, replacement, 1)
                changed = True
            chunks[idx] = updated

        current = "".join(chunks)
        skipped.extend(round_skipped)
        if not had_response or not changed:
            break

    # Issue #1330: re-run the deterministic repairs after the LLM rounds — a
    # reviewer replacement may have re-introduced a fragment, an unbalanced
    # quote or a label change, and the deterministic layer is the authority.
    current = deterministic_repair(current, product_type=product_type, language=language)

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
