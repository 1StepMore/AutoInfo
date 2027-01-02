"""Factual review pass over a rendered product (M8.3 A, issue #1295).

The M5.4 B review pass (:mod:`autoinfo.output.review_pass`) is a *mechanical*
editor: language mixing, fragments, placeholders.  It deliberately never touches
facts.  Measured blind-review defects showed the opposite failure mode — a
generated product silently drops the qualifier a source hedged with ("believed
to have shot down" → "shot down", "non-ART" → "IVF", "low certainty" →
"significantly reduced"), or asserts something the source never said.

This pass asks the model only for *locatable, mechanically safe* fixes against
the KB entries the product drew on:

- ``quote`` is a verbatim sentence from the delivered text;
- ``replacement`` is that same sentence with the qualifier restored, and is
  rejected by :func:`autoinfo.output.review_pass._replacement_block_reason`
  when it changes the numeric or URL set (the same guard the review pass uses);
- an empty ``replacement`` means "cannot fix safely" and is skipped.

Fail-open by contract, exactly like the review pass: no LLM key, a transport
error, or unparseable JSON leaves the text untouched and never raises.  The
pass is bounded — one round by default, at most
:data:`autoinfo.output.review_pass._MAX_CHUNKS_PER_ROUND` chunks — and the
source block is capped (:data:`_MAX_SOURCE_CHARS`) so a large knowledge base
cannot blow the prompt up.
"""

from __future__ import annotations

import logging
import os
from typing import Any

from autoinfo.config import Config
from autoinfo.output.review_pass import (
    _MAX_CHUNKS_PER_ROUND,
    _parse_issue_list,
    _replacement_block_reason,
    _response_text,
    _split_chunks,
    infer_language,
)
from autoinfo.prompts import render_prompt

logger = logging.getLogger("autoinfo.output")

#: Per-entry cap for the source block (title + summary).
_MAX_SOURCE_ENTRY_CHARS = 400
#: Whole-source cap — the prompt must stay inside a single review round.
_MAX_SOURCE_CHARS = 6000
#: Entry cap — a 40-entry source block is already ~16k characters.
_MAX_SOURCE_ENTRIES = 40


def _factual_gate_enabled() -> bool:
    """False when ``AUTOINFO_FACTUAL_GATE`` is explicitly disabled."""
    raw = os.environ.get("AUTOINFO_FACTUAL_GATE", "")
    return raw.strip().lower() not in ("0", "false", "no", "off")


def _source_block(entries: list[dict[str, Any]]) -> str:
    """Render the KB entries as a capped ``title: summary`` source list."""
    lines: list[str] = []
    used = 0
    for entry in entries:
        if len(lines) >= _MAX_SOURCE_ENTRIES:
            break
        title = str(entry.get("title") or "").strip()
        summary = str(entry.get("summary") or "").strip()
        if not title and not summary:
            continue
        block = "- " + ": ".join(part for part in (title, summary) if part)
        block = block[:_MAX_SOURCE_ENTRY_CHARS]
        if not block:
            continue
        # ``len(lines)`` newlines will be inserted by the join for this line.
        remaining = _MAX_SOURCE_CHARS - used - len(lines)
        if remaining <= 0:
            break
        if len(block) > remaining:
            lines.append(block[:remaining])
            break
        lines.append(block)
        used += len(block)
    return "\n".join(lines)


def _ask_factual_reviewer(
    source: str,
    text: str,
    product_type: str,
    language: str,
    llm_config: Config | None,
    call_fn: Any,
) -> list[dict[str, Any]] | None:
    prompt = render_prompt(
        "factual_reviewer",
        product_type=product_type,
        language=language or "unknown",
        source=source,
        body=text,
    )
    response = call_fn(
        [{"role": "user", "content": prompt}],
        config=llm_config,
        task="factual_review",
        json_mode=True,
    )
    raw = _response_text(response)
    if raw is None:
        logger.warning("Factual review returned no extractable text; skipping chunk")
        return None
    parsed = _parse_issue_list(raw)
    if parsed is None:
        logger.warning("Factual review response was not parseable issue JSON; skipping chunk")
    return parsed


def apply_factual_review(
    text: str,
    entries: list[dict[str, Any]],
    *,
    product_type: str,
    language: str = "",
    llm_config: Config | None = None,
    max_rounds: int = 1,
) -> tuple[str, list[str]]:
    """Re-check *text* against *entries* and return ``(text, unresolved)``.

    Unresolved items are descriptive strings for the delivery warnings — a quote
    the model returned that is not in the text, or a replacement the safety
    guard rejected.  Infrastructure failures are never reported there: they are
    swallowed (fail-open) and the text is returned untouched.
    """
    if not text or max_rounds <= 0:
        return text, []
    if not _factual_gate_enabled():
        return text, []

    usable = [entry for entry in (entries or []) if isinstance(entry, dict)]
    if not usable:
        return text, []

    from autoinfo.llm import agent_engine_enabled
    from autoinfo.output import _llm_key_available, call_with_fallback

    if not agent_engine_enabled(llm_config) and not _llm_key_available(llm_config):
        return text, []

    source = _source_block(usable)
    if not source:
        return text, []

    if not language:
        language = infer_language(text)

    current = text
    skipped: list[str] = []
    for _ in range(max_rounds):
        chunks = _split_chunks(current)
        selected = list(range(len(chunks)))[:_MAX_CHUNKS_PER_ROUND]
        changed = False
        had_response = False
        round_skipped: list[str] = []
        for idx in selected:
            chunk = chunks[idx]
            try:
                listed = _ask_factual_reviewer(
                    source, chunk, product_type, language, llm_config, call_with_fallback
                )
            except Exception:
                logger.debug("Factual review skipped (fail-open)", exc_info=True)
                continue
            if listed is None:
                continue
            had_response = True
            updated = chunk
            for item in listed:
                quote = item.get("quote")
                replacement = item.get("replacement")
                problem = str(item.get("problem") or "issue")
                if not isinstance(quote, str) or not quote:
                    continue
                # An empty replacement is the model's "cannot fix safely".
                if not isinstance(replacement, str) or not replacement.strip():
                    continue
                if quote not in updated:
                    round_skipped.append(f"factual quote not found: {problem} | quote={quote!r}")
                    continue
                if quote == replacement:
                    continue
                blocked = _replacement_block_reason(quote, replacement)
                if blocked is not None:
                    round_skipped.append(
                        f"factual replacement rejected ({blocked}): {problem} | quote={quote!r}"
                    )
                    continue
                updated = updated.replace(quote, replacement, 1)
                changed = True
            chunks[idx] = updated

        current = "".join(chunks)
        skipped.extend(round_skipped)
        if not had_response or not changed:
            break

    unresolved: list[str] = []
    seen: set[str] = set()
    for description in skipped:
        if description not in seen:
            seen.add(description)
            unresolved.append(description)
    return current, unresolved
