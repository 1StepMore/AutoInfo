"""FROZEN (B3 2026-12-22): template generation — no new types/features; kept for compatibility.

Extracted from :mod:`autoinfo.output` (#582 phase 2): tutorial products.
"""

from __future__ import annotations

import json
import math
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from autoinfo.config import Config
    from autoinfo.output.contracts import DeliveryOutput as DeliveryOutput
    from autoinfo.output.contracts import _DeliveryGatesBypass as _DeliveryGatesBypass

import logging

logger = logging.getLogger("autoinfo.output")

#: Entries handed to the LLM in one tutorial prompt (issue #178 / backup #103).
#: The Sources list is aligned to this cap's citations (#1238).
_TUTORIAL_LLM_ENTRY_CAP = 10


def generate_tutorial(
    domain: str,
    collection_id: str | None = None,
    target_audience: str = "student",
    format: str = "markdown",
    custom_instructions: str = "",
    user_id: str = "",
    delivery_gate_configs: dict[str, dict[str, Any]] | _DeliveryGatesBypass | None = None,
    llm_config: Config | None = None,
    include_stale: bool = False,
) -> str | DeliveryOutput:
    """Generate a structured tutorial for *domain*, adapted to *target_audience*.

    Fetches KB entries, asks the LLM to structure a learning path with
    objectives, content sections, and exercises, then renders the result
    through ``tutorial.md.j2``.

    Parameters
    ----------
    domain : str
        Domain to generate the tutorial for (e.g. ``"medical-research"``).
    collection_id : str, optional
        Optional collection ID to scope the tutorial to a specific
        collection run.  When omitted, all KB entries for the domain
        are included.
    target_audience : str
        Intended audience for the tutorial.  One of ``"researcher"``,
        ``"clinician"``, ``"executive"``, ``"student"`` (default).
    format : str, optional
        Output format (default ``"markdown"``).  Only ``"markdown"``
        is currently supported.
    custom_instructions : str, optional
        Optional string of additional instructions to append to the LLM
        generation prompt.  Ignored when empty/absent.
    user_id : str, optional
        Optional end-user ID.  When non-empty, the user's stored
        ``content_preference`` (from
        :func:`autoinfo.user_store.get_preferences`) is auto-loaded and
        KB entries are tier-filtered accordingly (B-001).  When empty
        (default), behavior is unchanged and all tiers are included.

    Returns
    -------
    str
        Rendered tutorial string.

    Raises
    ------
    ValueError
        If *format* or *target_audience* is unsupported.
    """
    from autoinfo.output import (
        KBStore,
        _build_tutorial_markdown_prompt,
        _call_llm_for_tutorial,
        _collect_urls_in_value,
        _filter_entries_by_content_preference,
        _filter_product_entries,
        _filter_stale_entries,
        _fire_agent_notification,
        _output_config_ref_limit,
        _resolve_content_preference,
        _seed_domain_default_language,
    )
    from autoinfo.output.audience import _AUDIENCE_DESCRIPTIONS as _AUDIENCE_DESCRIPTIONS
    from autoinfo.output.audience import _VALID_AUDIENCES as _VALID_AUDIENCES
    from autoinfo.output.contracts import _JSONLD_TUTORIAL as _JSONLD_TUTORIAL
    from autoinfo.output.contracts import DeliveryOutput as DeliveryOutput
    from autoinfo.output.contracts import StaleSourceError as StaleSourceError
    from autoinfo.output.entries import _domain_display_name as _domain_display_name
    from autoinfo.output.entries import (
        _filter_entries_by_domain_exclusions as _filter_entries_by_domain_exclusions,
    )
    from autoinfo.output.entries import (
        _filter_foreign_language_teaching_entries as _filter_foreign_language_teaching_entries,
    )
    from autoinfo.output.entries import _resolve_effective_language as _resolve_effective_language
    from autoinfo.output.entries import _resolve_gloss_language as _resolve_gloss_language
    from autoinfo.output.entries import _try_notify_content_ready as _try_notify_content_ready
    from autoinfo.output.gates import _apply_content_gate as _apply_content_gate
    from autoinfo.output.gates import _apply_delivery_gates as _apply_delivery_gates
    from autoinfo.output.gates import _apply_min_content_guard as _apply_min_content_guard
    from autoinfo.output.gates import (
        _resolve_delivery_gate_configs as _resolve_delivery_gate_configs,
    )
    from autoinfo.output.sources import _is_lang_learning_domain as _is_lang_learning_domain

    if format not in ("markdown", "agent"):
        raise ValueError(f"Unsupported output format: {format!r}. Supported: markdown, agent")

    if target_audience not in _VALID_AUDIENCES:
        raise ValueError(
            f"Invalid target_audience '{target_audience}'. "
            f"Must be one of: {', '.join(sorted(_VALID_AUDIENCES))}"
        )

    import autoinfo.output as _hub  # noqa: PLC0415

    _hub.reset_llm_provenance()

    # --- Resolve delivery-gate config (issue #298: default-on in production) --
    delivery_gate_configs = _resolve_delivery_gate_configs(domain, delivery_gate_configs)

    # -- Load KB entries --------------------------------------------------
    kb_store = KBStore()
    entries = kb_store.list_entries(domain, limit=5000)

    # --- Content-preference tier filtering (B-001) ---------------------------
    content_preference: str = _resolve_content_preference(user_id)
    if content_preference != "both":
        filtered_entries = _filter_entries_by_content_preference(entries, content_preference)
        if len(filtered_entries) != len(entries):
            logger.info(
                "Excluded %d entries from tutorial for domain '%s' due to content_preference='%s'",
                len(entries) - len(filtered_entries),
                domain,
                content_preference,
            )
        entries = filtered_entries

    # --- Test/empty entry filtering (issue #298 — layer 1) -------------------
    entries = _filter_product_entries(entries)

    # --- Per-domain exclude_keywords filter (issue #319) ---------------------
    # Cross-domain noise guard: drop entries matching their own domain's
    # exclude_keywords blacklist BEFORE LLM synthesis / KB-derived sections.
    entries = _filter_entries_by_domain_exclusions(entries, domain)

    # --- Language-learning wiring (backup #59/#61/#63) -----------------------
    # Language-learning domains (default_language set) get: (1) a topic-level
    # guard dropping entries that teach a language OTHER than the domain's
    # target (#63, e.g. a Spanish grammar post in english-learning — the
    # language filter cannot catch English-written posts about another
    # language), and (2) a language-teaching tutorial prompt instead of the
    # generic news-structure prompt (#59/#61).
    lang_learning = _is_lang_learning_domain(domain)
    target_language = (
        (
            _resolve_effective_language(language="", domain=domain)
            or _seed_domain_default_language(domain)
        )
        if lang_learning
        else ""
    )
    # Issue #162: the learner's gloss language for Vocabulary translations
    # (defaults to English when the domain config does not set gloss_language).
    gloss_language = _resolve_gloss_language(domain) if lang_learning else ""
    if lang_learning and target_language:
        entries = _filter_foreign_language_teaching_entries(entries, target_language)

    # --- Staleness filter (backup #60) ---------------------------------------
    # Teaching-layer products must never silently regenerate from an old
    # corpus (e.g. 2024 Corriere after a source swap to ANSA).  Mirror the
    # digest freshness filter; all-stale raises StaleSourceError (plain path)
    # or blocks delivery (DeliveryOutput path) instead of shipping a stale
    # empty-shell product.
    prior_count = len(entries)
    entries = _filter_stale_entries(
        entries, domain, include_stale=include_stale, product="tutorial"
    )
    if not include_stale and prior_count > 0 and not entries:
        stale_msg = (
            f"All {prior_count} candidate entries for domain '{domain}' are stale. "
            f"Refusing to generate an empty-shell tutorial from old corpus. "
            f"Re-run collection to refresh the source, or pass include_stale=true."
        )
        if delivery_gate_configs is not None:
            return DeliveryOutput(
                output="",
                gate_results={},
                delivery_blocked=True,
                delivery_format=format,
                warnings=[f"STALE_SOURCE: {stale_msg}"],
            )
        raise StaleSourceError(stale_msg)

    if not entries:
        if format == "agent":
            return json.dumps(
                {
                    "@context": _JSONLD_TUTORIAL["@context"],
                    "@type": _JSONLD_TUTORIAL["@type"],
                    "error": {
                        "code": "EMPTY_CONTENT",
                        "message": (
                            f"No curated items are available for domain '{domain}' yet. "
                            "Cannot generate an agent-format tutorial."
                        ),
                    },
                    "entries": [],
                },
                indent=2,
                ensure_ascii=False,
            )
        empty_md = (
            f"# {_domain_display_name(domain)} — Tutorial\n\n"
            f"This edition has no curated items yet. Check back after the next collection run."
        )
        if delivery_gate_configs is not None:
            result = _apply_delivery_gates(
                rendered_output=empty_md,
                output_format=format,
                entries=[],
                context={},
                product_type="tutorial",
                delivery_gate_configs=delivery_gate_configs,
                llm_config=llm_config,
            )
            return _apply_min_content_guard(result, [], "tutorial")
        empty_md, _content_warnings = _apply_content_gate(
            empty_md, format, "tutorial", {}, llm_config
        )
        return empty_md

    # -- Build LLM prompt with audience adaptation ------------------------
    audience_desc = _AUDIENCE_DESCRIPTIONS.get(target_audience, "general audience")
    # Cap KB entries sent to the LLM: DeepSeek-V4-Flash is a reasoning
    # model — a long prompt burns max_tokens on reasoning_content and
    # emits empty/truncated content (issue #178 backups). Thick domains
    # (e.g. medical-research: 602 files) feed every filtered entry
    # unbounded, blowing the prompt out of the safe window and timing out
    # at 0B (backup issue #103). 10 representative entries (title +
    # summary) keep the prompt small while still grounding the tutorial in
    # domain facts.
    entry_summaries = "\n".join(
        f"- [{e.get('entry_id', '?')}] {e.get('title', '?')}: "
        f"{e.get('summary', '(no summary)')}"
        + (f" (Source: {e['source_url']})" if e.get("source_url") else "")
        for e in entries[:_TUTORIAL_LLM_ENTRY_CAP]
    )

    if format == "agent":
        prompt = _build_tutorial_json_prompt(
            target_audience,
            audience_desc,
            entry_summaries,
            custom_instructions,
            lang_learning=lang_learning,
            target_language=target_language,
            gloss_language=gloss_language,
        )
    else:
        prompt = _build_tutorial_markdown_prompt(
            target_audience,
            audience_desc,
            entry_summaries,
            custom_instructions,
            lang_learning=lang_learning,
            target_language=target_language,
            gloss_language=gloss_language,
        )

    llm_result = _normalize_tutorial_keys(_call_llm_for_tutorial(prompt))

    # -- Deterministic completeness (markdown path) --------------------------
    # DeepSeek-V4-Flash does not reliably emit the tutorial schema as
    # parseable JSON or markdown with a stable shape.  Ensure a domain that
    # HAS entries never renders the all-empty template: replace an unusable
    # LLM result entirely and fill any still-missing sections from KB entries.
    if format in ("markdown", "agent"):
        # Deterministic completeness: DeepSeek-V4-Flash does not reliably
        # emit the tutorial schema as parseable JSON/markdown.  A domain
        # that HAS entries must never render an empty tutorial — for
        # markdown AND agent (agent consumes the same KB-derived content;
        # without this, an empty LLM result yields slides/steps=[] shells,
        # e.g. 26 empty tutorial-agent artifacts in the 2026-08-11 fill
        # run).
        if not _tutorial_has_content(llm_result):
            import autoinfo.output as _hub  # noqa: PLC0415

            _hub.mark_kb_fallback(_hub._kb_fallback_reason("tutorial_llm_unusable"))
            logger.warning(
                "Tutorial LLM output unusable for domain '%s' (missing "
                "objectives/content); falling back to KB-derived tutorial",
                domain,
            )
        llm_result = _ensure_tutorial_complete(
            llm_result,
            domain,
            entries,
            target_audience,
            lang_learning=lang_learning,
            target_language=target_language,
            gloss_language=gloss_language,
        )

    # -- Build template context -------------------------------------------
    # Issue #138: day-granularity timestamp (no microseconds).
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def _coerce_exercise(item: Any) -> dict[str, str]:
        """Normalize one exercise entry to the ``{title, description}`` shape.

        LLM results occasionally carry plain strings (or scalars) instead of
        objects; rendering those through ``{{ exercise.title }}`` leaks
        Jinja's method-object repr into the product (backup-repo #22-#37
        matrix `_no_placeholder` P0 on gaming tutorial).
        """
        if isinstance(item, dict):
            return {
                "title": str(item.get("title") or item.get("question") or ""),
                "description": str(item.get("description") or ""),
            }
        return {"title": str(item), "description": ""}

    exercises_raw = llm_result.get("exercises", [])
    if isinstance(exercises_raw, list):
        exercises = [_coerce_exercise(item) for item in exercises_raw]
    else:
        exercises = []

    # P0-2: KB references for the tutorial template's ``## Sources`` section
    # (report-context item shape, deduplicated in entry order, no LLM call).
    # Issue #1238: the body is built from the entries the LLM was handed
    # (``_TUTORIAL_LLM_ENTRY_CAP``), but this list used to carry EVERY entry
    # in the domain — 305 rows in one product while the body cited 10.  When
    # the rendered body cites at least one URL, list only those sources (the
    # alignment target is the body's own ``(Source: URL)`` citations); a
    # citation-free body falls back to the entry-derived list, still bounded
    # by ``ref_limit`` so a thick domain can never dump its whole KB.
    kb_references: list[dict[str, Any]] = []
    _seen_urls: set[str] = set()
    for entry in entries:
        url = str(entry.get("source_url") or "").strip()
        if not url or url in _seen_urls:
            continue
        _seen_urls.add(url)
        kb_references.append(
            {
                "title": entry.get("title") or "",
                "source_url": url,
                "source_type": entry.get("source_type") or "",
                "source_platform": entry.get("source_platform") or "",
                "source_label": entry.get("source_label") or "",
                "domain": entry.get("domain") or domain,
            }
        )
    # The alignment target is the teaching body's own inline citations — the
    # Content sections, exercises and summary.  ``further_reading`` is a
    # separate rendered section (and the deterministic fallback derives it from
    # every entry), so it is deliberately excluded.
    _cited_urls = _collect_urls_in_value(
        [llm_result.get("content"), llm_result.get("exercises"), llm_result.get("summary")]
    )
    if _cited_urls:
        _cited_refs = [ref for ref in kb_references if ref["source_url"] in _cited_urls]
        if _cited_refs:
            kb_references = _cited_refs
    kb_references = kb_references[:_output_config_ref_limit()]

    context = {
        "title": llm_result.get("title", f"{_domain_display_name(domain)} — Tutorial"),
        "domain": domain,
        "target_audience": target_audience,
        "collection_id": collection_id or "",
        "duration": llm_result.get("duration", "TBD"),
        "prerequisites": llm_result.get("prerequisites", "None"),
        "objectives": llm_result.get("objectives", []),
        "content": llm_result.get("content", []),
        "exercises": exercises,
        "summary": llm_result.get("summary", ""),
        "further_reading": llm_result.get("further_reading", []),
        "references": kb_references,
        "generated_at": generated_at,
        "vocabulary": llm_result.get("vocabulary", []),
        "grammar": llm_result.get("grammar", []),
    }

    # -- Agent-native JSON-LD format ----------------------------------------
    if format == "agent":
        rendered_agent = _render_tutorial_agent_json(
            llm_result, domain, target_audience, generated_at, entries
        )
        _fire_agent_notification("new_tutorial", rendered_agent, product_id=f"{domain}-tutorial")
        return rendered_agent

    # -- Render via Jinja2 template ---------------------------------------
    rendered_tutorial = _render_tutorial_template(context)

    # --- Delivery gates (D1-D3) ---------------------------------------------
    if delivery_gate_configs is not None:
        result = _apply_delivery_gates(
            rendered_output=rendered_tutorial,
            output_format=format,
            entries=entries,
            context=context,
            product_type="tutorial",
            delivery_gate_configs=delivery_gate_configs,
            llm_config=llm_config,
        )
        result = _apply_min_content_guard(result, entries, "tutorial")
        if user_id:
            _try_notify_content_ready(
                user_id=user_id,
                product_type="tutorial",
                title=f"{_domain_display_name(domain)} — Tutorial",
            )
        _fire_agent_notification(
            "new_tutorial",
            result.output if isinstance(result, DeliveryOutput) else rendered_tutorial,
            product_id=f"{domain}-tutorial",
        )
        return result

    rendered_tutorial, _content_warnings = _apply_content_gate(
        rendered_tutorial, format, "tutorial", context, llm_config
    )
    _fire_agent_notification("new_tutorial", rendered_tutorial, product_id=f"{domain}-tutorial")
    return rendered_tutorial


def _render_tutorial_agent_json(
    llm_result: dict[str, Any],
    domain: str,
    target_audience: str,
    generated_at: str,
    entries: list[dict[str, Any]],
) -> str:
    """Render tutorial data as agent-native JSON-LD (``@type: KnowledgeTutorial``)."""
    # Derive source entries from KB
    from autoinfo.output.contracts import _JSONLD_TUTORIAL as _JSONLD_TUTORIAL
    from autoinfo.output.entries import _domain_display_name as _domain_display_name

    source_entries: list[dict[str, Any]] = []
    for e in entries[:50]:
        source_entries.append(
            {
                "entry_id": e.get("entry_id", ""),
                "title": e.get("title", ""),
                "source_url": e.get("source_url", ""),
                "source_platform": e.get("source_platform", ""),
            }
        )

    # Build steps from content sections
    steps: list[dict[str, Any]] = []
    for i, section in enumerate(llm_result.get("content", []), 1):
        steps.append(
            {
                "step": i,
                "heading": section.get("heading", ""),
                "body": section.get("body", ""),
                "code_example": section.get("code_example"),
                "code_language": section.get("code_language"),
                "key_takeaway": section.get("key_takeaway"),
            }
        )

    # Build exercises
    exercises: list[dict[str, Any]] = []
    for ex in llm_result.get("exercises", []):
        exercises.append(
            {
                "title": ex.get("title", ""),
                "description": ex.get("description", ""),
                "hint": ex.get("hint"),
                "solution": ex.get("solution"),
            }
        )

    output: dict[str, Any] = {
        **_JSONLD_TUTORIAL,
        "uuid": str(uuid.uuid4()),
        "title": llm_result.get("title", f"{_domain_display_name(domain)} — Tutorial"),
        "domain": domain,
        "target_audience": target_audience,
        "duration": llm_result.get("duration", "TBD"),
        "prerequisites": llm_result.get("prerequisites", ""),
        "objectives": llm_result.get("objectives", []),
        "steps": steps,
        "exercises": exercises,
        "summary": llm_result.get("summary", ""),
        "further_reading": llm_result.get("further_reading", []),
        "source_entries": source_entries,
        "generated_at": generated_at,
        "metadata": {
            "entry_count": len(entries),
            "step_count": len(steps),
            "exercise_count": len(exercises),
        },
    }
    return json.dumps(output, indent=2, ensure_ascii=False, default=str)


# Issue #1101: the parse-failure retry must keep the same format contract as
# the first answer.  The tutorial prompt family is Markdown, so the retry asks
# for the Markdown outline more firmly -- never JSON (a JSON suffix on a
# Markdown request is contradictory and the model refuses it).
_STRICT_TUTORIAL_MARKDOWN_SUFFIX = (
    "Your previous answer could not be used. Return ONLY the tutorial in Markdown.\n"
    "Use exactly these section headings, each on its own line, nothing before the first one:\n"
    "## Learning Objectives\n"
    "## Content\n"
    "## Exercises\n"
    "## Summary\n"
    "## Further Reading\n"
    "Do not wrap the answer in JSON, do not add any preamble, do not explain."
)

# Issue #1111: a length-truncated answer cannot be parsed (the JSON/markdown is
# cut mid-structure), so the single retry asks for a deliberately SHORTER
# Markdown tutorial instead of repeating the same oversized request.
_SHORT_TUTORIAL_MARKDOWN_SUFFIX = (
    "Return ONLY markdown, no JSON. Keep each bullet to one short sentence, at most 3 objectives, "
    "at most 4 content subsections, at most 2 paragraphs each, and a one-paragraph summary. "
    "Total under 1200 words."
)

#: Provenance tier recorded when both the truncation retry and the salvage
#: parse failed (``tutorial_llm_unusable:truncated``).
_PARSE_FAILURE_TIER_TRUNCATED = "truncated"

#: Maximum tail-trimming attempts when salvaging a truncated JSON answer.
_TRUNCATED_SALVAGE_ATTEMPTS = 20


def _tutorial_result_richness(result: dict[str, Any]) -> int:
    """Count populated schema fields (issue #1076).

    Used only to pick the best partial answer when neither the first reply
    nor the strict retry produced a complete tutorial: the deterministic
    completeness fill should start from whatever real content we got rather
    than from nothing.
    """
    scalar = ("title", "duration", "prerequisites", "summary")
    lists = (
        "objectives",
        "content",
        "exercises",
        "further_reading",
        "vocabulary",
        "grammar",
    )
    return sum(1 for k in scalar if str(result.get(k) or "").strip()) + sum(
        1 for k in lists if result.get(k)
    )


def _call_llm_for_tutorial(prompt: str) -> dict[str, Any]:
    """Call LiteLLM to generate structured tutorial content.

    Uses the same pattern as ``_call_llm_for_digest``.
    """
    from autoinfo.output import (
        Config,
        _call_with_json_mode,
        _parse_json_response,
        _record_parse_failure_tier,
        call_with_fallback,
        get_config_path,
        get_prompt,
        load_config,
    )

    config_path = get_config_path()
    if config_path and config_path.is_file():
        try:
            config = load_config(config_path)
        except Exception:
            config = Config()
    else:
        config = Config()

    model = config.llm.resolve_model()
    full_model = model

    def _request(user_prompt: str, *, json_mode: bool = True) -> tuple[str, str | None]:
        request_kwargs: dict[str, Any] = {
            "model": full_model,
            "messages": [
                {
                    "role": "system",
                    "content": get_prompt("tutorial_system"),
                },
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": 8000,
            "temperature": 0.1,
            "api_key": config.llm.api_key or None,
            "base_url": config.llm.base_url or None,
            "reasoning_model": config.llm.reasoning_model,
        }
        response = (
            _call_with_json_mode(**request_kwargs)
            if json_mode
            else call_with_fallback(json_mode=False, **request_kwargs)
        )
        choice = response.choices[0]
        finish_reason = getattr(choice, "finish_reason", None)
        return (
            choice.message.content or "",
            finish_reason if isinstance(finish_reason, str) else None,
        )

    try:
        content, finish_reason = _request(prompt)
    except Exception as exc:
        logger.error("Tutorial generation failed: %s", exc)
        return {}
    if not content:
        return {}

    # Issue #1111 (1a): a length-truncated answer is cut mid-structure, so
    # parsing it again is wasted work.  Spend the single retry on a shorter
    # Markdown prompt instead.
    if finish_reason == "length":
        logger.warning("Tutorial answer was truncated (finish_reason=length); retrying shorter")
        try:
            retry_content, _ = _request(
                f"{prompt}\n\n{_SHORT_TUTORIAL_MARKDOWN_SUFFIX}", json_mode=False
            )
        except Exception as exc:
            logger.warning("Tutorial short Markdown retry failed: %s", exc)
            retry_content = ""
        retried = (
            _normalize_tutorial_keys(_parse_json_response(retry_content))
            if retry_content
            else {}
        )
        retry_markdown = _parse_tutorial_markdown(retry_content) if retry_content else {}
        for candidate in (retry_markdown, retried):
            if candidate and _tutorial_has_content(candidate):
                return candidate
        if retry_content:
            _log_unparseable_tutorial(retry_content, usable=False)
        _record_parse_failure_tier(_PARSE_FAILURE_TIER_TRUNCATED)
        return max((retried, retry_markdown), key=_tutorial_result_richness)

    raw_parsed = _parse_json_response(content)
    # Issue #1114: unwrap a JSON envelope from the RAW answer before key
    # normalization.  Normalization turns ``{"content": "<markdown>"}`` into a
    # section list, after which the envelope is no longer recognizable.
    unwrapped = _unwrap_tutorial_payload(raw_parsed)
    envelope_markdown = _parse_tutorial_markdown(unwrapped) if unwrapped else {}
    if envelope_markdown and _tutorial_has_content(envelope_markdown):
        return envelope_markdown
    parsed = _normalize_tutorial_keys(raw_parsed)
    if parsed:
        if _tutorial_has_content(parsed):
            return parsed
        # Issue #1107: a JSON envelope (``{"markdown": "…"}``) is not a
        # tutorial schema; keep whichever answer carries more real content.
        if envelope_markdown and _tutorial_result_richness(
            envelope_markdown
        ) > _tutorial_result_richness(parsed):
            parsed = envelope_markdown
        # Issue #1113: a parsed answer with no tutorial content (e.g. a
        # one-line meta comment wrapped as JSON) is not a usable tutorial.
        # Keep it as a candidate and fall through to the single strict
        # Markdown retry below instead of returning it.

    # Issue #1111 (1b): a JSON answer cut off mid-object is completed from its
    # last complete element instead of being thrown away.  When the salvage
    # yields a usable tutorial it is a success; otherwise it stays available as
    # the richest partial result for the deterministic fill.
    salvaged = _normalize_tutorial_keys(_salvage_truncated_json(content))
    if salvaged and _tutorial_has_content(salvaged):
        return salvaged

    # The Markdown prompt family legitimately answers in Markdown, so a
    # usable Markdown tutorial is a success, not a parse failure: accept it
    # before spending a retry (issue #1076).
    markdown = _parse_tutorial_markdown(content)
    if _tutorial_has_content(markdown):
        return markdown
    _log_unparseable_tutorial(content, usable=False)

    # Issue #1076: parse-failure retry tier — independent of the
    # transient/timeout retry inside call_with_fallback and of retry_policy
    # (auth is never retried).  The model answered, but with prose/markdown
    # that the tutorial schema could not use; ask exactly once more, keeping
    # the Markdown contract (issue #1101).
    try:
        retry_content, _ = _request(
            f"{prompt}\n\n{_STRICT_TUTORIAL_MARKDOWN_SUFFIX}", json_mode=False
        )
    except Exception as exc:
        logger.warning("Tutorial strict Markdown retry failed: %s", exc)
        return max((markdown, parsed), key=_tutorial_result_richness)

    retry_raw = _parse_json_response(retry_content) if retry_content else {}
    # Issue #1114: same ordering as the first answer -- unwrap the envelope
    # before normalization can hide it.
    retry_unwrapped = _unwrap_tutorial_payload(retry_raw)
    retry_envelope = _parse_tutorial_markdown(retry_unwrapped) if retry_unwrapped else {}
    retried = _normalize_tutorial_keys(retry_raw)
    retry_markdown = _parse_tutorial_markdown(retry_content) if retry_content else {}
    for candidate in (retry_envelope, retried, retry_markdown):
        if candidate and _tutorial_has_content(candidate):
            return candidate
    _log_unparseable_tutorial(retry_content, usable=False)

    from autoinfo.llm import looks_truncated_json as _looks_truncated_json

    if _looks_truncated_json(content):
        _record_parse_failure_tier(_PARSE_FAILURE_TIER_TRUNCATED)
    else:
        _record_parse_failure_tier()
    # Neither reply was complete.  Keep the richest partial result so the
    # deterministic completeness fill starts from real content.
    return max(
        (markdown, retried, retry_markdown, salvaged, parsed),
        key=_tutorial_result_richness,
    )


def _build_tutorial_json_prompt(
    target_audience: str,
    audience_desc: str,
    entry_summaries: str,
    custom_instructions: str,
    *,
    lang_learning: bool = False,
    target_language: str = "",
    gloss_language: str = "",
) -> str:
    """Build the structured-JSON tutorial prompt (agent-native format path).

    For language-learning domains (*lang_learning* + *target_language*),
    the schema gains ``vocabulary`` and ``grammar`` arrays and the content is
    required to be written in the target language (backup #59/#61).  A
    no-fabricated-causal-attribution constraint is always appended (#62).
    """
    from autoinfo.output import URL_VERBATIM_CONSTRAINT
    from autoinfo.output.entries import _lang_display_name as _lang_display_name

    prompt = (
        f"You are a tutorial designer creating content for a {target_audience} "
        f"audience ({audience_desc}). "
        "Given the following knowledge base entries, structure them into a "
        "coherent learning path. "
        "Return a JSON object with the following fields:\n"
        '  - "title": tutorial title (string)\n'
        '  - "duration": estimated reading/completion time (string, e.g. "45 minutes")\n'
        '  - "prerequisites": comma-separated prerequisites (string)\n'
        '  - "objectives": array of 3-5 learning objective strings, each a '
        "learning-verb goal (Understand / Analyze / Apply / Evaluate), NEVER "
        "a verbatim copy of a KB entry title\n"
        '  - "content": array of section objects, each with:\n'
        '      - "heading": section heading\n'
        '      - "body": 2-4 paragraph section content\n'
        '      - "code_example": optional code/example snippet (string or null)\n'
        '      - "code_language": language for the code snippet (string or null)\n'
        '      - "key_takeaway": one-line takeaway (string or null)\n'
        '  - "exercises": array of exercise objects, each with:\n'
        '      - "title": exercise title\n'
        '      - "description": exercise description\n'
        '      - "hint": optional hint (string or null)\n'
        '      - "solution": optional solution (string or null)\n'
        '  - "summary": 2-3 sentence summary of the tutorial\n'
        '  - "further_reading": array of reference strings\n\n'
        f"KB Entries:\n{entry_summaries}\n\n"
        'In every "content" section body, follow each key claim with an '
        'inline citation to its source entry, e.g. "(Source: <source_url>)". '
        "Only cite URLs present in the KB Entries list. " + URL_VERBATIM_CONSTRAINT + "\n"
        "Return all fields in a single JSON object. Adapt depth, terminology, "
        f"and examples specifically for a {target_audience} audience."
    )
    if lang_learning and target_language:
        lang_label = _lang_display_name(target_language)
        # Issue #162: gloss translations in the learner's language.
        gloss_label = _lang_display_name(gloss_language) if gloss_language else "English"
        prompt += (
            f"\n\nThis is a LANGUAGE-LEARNING tutorial for {lang_label}. "
            "Write the tutorial as a language course, not a news summary:\n"
            '- "objectives" MUST be language-ability goals for learners of '
            f'{lang_label} (e.g. "Understand how to report on current '
            'events in the target language"), NOT copies of the KB entry titles.\n'
            f'- "content" sections MUST be written IN {lang_label} '
            "(target-language prose adapted to a graded learner level), not "
            "an English retelling.\n"
            '- add two extra keys to the JSON: "vocabulary" (array of objects '
            'with "word" (in target language), "pos" (part of speech), '
            f'"translation" (MUST be in {gloss_label}, never another language), '
            '"example" (a sentence in the target language)) '
            'and "grammar" (array of objects with "point" (grammar rule name), '
            '"explanation", "example" (target-language example)).\n'
            f'- "exercises" MUST be {lang_label} exercises (fill-in-the-blank, '
            f"translation, sentence construction in {lang_label}), not "
            "English comprehension questions. Provide EXACTLY 4 exercises; "
            "each has a short title and a full question body (never embed the "
            "answer in the question).\n"
        )
    prompt += (
        "\nDo NOT repeat the same audience-framing closing sentence across "
        "content sections (e.g. 'For students...' or 'This is an important "
        "distinction for students'); vary how each section closes.\n"
        "\nDo NOT add causal attributions, motivations, or explanations (e.g. "
        "'due to COVID-19 concerns', 'likely because of') that the source "
        "entries do not explicitly state. Only restate causes actually present "
        "in the source material."
    )
    if custom_instructions:
        prompt += f"\n\nAdditional instructions: {custom_instructions}"
    return prompt


def _build_tutorial_markdown_prompt(
    target_audience: str,
    audience_desc: str,
    entry_summaries: str,
    custom_instructions: str,
    *,
    lang_learning: bool = False,
    target_language: str = "",
    gloss_language: str = "",
) -> str:
    """Build the flat-markdown tutorial prompt (robust markdown render path).

    Plain markdown with fixed heading markers is far more reliably emitted by
    the default model than the nested tutorial JSON schema, and the response is
    parsed by heading instead of ``json.loads``.

    For language-learning domains (*lang_learning* + *target_language*), the
    required structure gains ``## Vocabulary`` and ``## Grammar`` sections and
    the body/exercises must be written in the target language (backup #59/#61).
    A no-fabricated-causal-attribution constraint is always appended (#62).
    """
    from autoinfo.output import URL_VERBATIM_CONSTRAINT
    from autoinfo.output.entries import _lang_display_name as _lang_display_name

    prompt = (
        f"You are a tutorial designer creating content for a {target_audience} "
        f"audience ({audience_desc}). "
        "Given the following knowledge base entries, structure them into a "
        "coherent learning path. "
        "Return plain Markdown with this exact structure:\n\n"
        "# <tutorial title>\n"
        "Duration: <estimated reading/completion time, e.g. '45 minutes'>\n"
        "Prerequisites: <comma-separated prerequisites or 'None'>\n\n"
        "## Learning Objectives\n"
        "- <objective 1>\n"
        "- <objective 2>\n"
        "- <objective 3>\n\n"
        "## Content\n"
        "### <section heading 1>\n"
        "<2-4 paragraphs of section content>\n"
        "### <section heading 2>\n"
        "<2-4 paragraphs of section content>\n\n"
        "## Exercises\n"
        "- <exercise 1>\n"
        "- <exercise 2>\n\n"
        "## Summary\n"
        "<2-3 sentence summary>\n\n"
        "## Further Reading\n"
        "- <reference 1>\n"
        "- <reference 2>\n\n"
        "In every content paragraph, follow each key claim with an inline "
        'citation to its source entry, e.g. "(Source: <source_url>)". Only '
        "cite URLs present in the KB Entries list. " + URL_VERBATIM_CONSTRAINT + "\n\n"
        "Use exactly the heading names above. Do NOT wrap your answer in a "
        "code fence or emit JSON.\n\n"
        f"KB Entries:\n{entry_summaries}\n\n"
        "Adapt depth, terminology, and examples specifically for a "
        f"{target_audience} audience."
    )
    if lang_learning and target_language:
        lang_label = _lang_display_name(target_language)
        # Issue #162: vocabulary glosses must be in the learner's gloss
        # language (default English) — never the model's arbitrary pick
        # (observed: Korean glosses in an english-learning tutorial).
        gloss_label = _lang_display_name(gloss_language) if gloss_language else "English"
        prompt += (
            f"\n\nThis is a LANGUAGE-LEARNING tutorial for {lang_label}. "
            "Write the tutorial as a language course, not a news summary:\n"
            f"- Learning Objectives MUST be language-ability goals for learners "
            f'of {lang_label} (e.g. "Understand how to report on current '
            'events in the target language"), NOT copies of the KB article titles.\n'
            f"- The tutorial body MUST be written in the target language "
            f"({lang_label}); target-language prose adapted to a graded "
            "learner level, not an English retelling. Only technical terms may "
            "stay in the source language.\n"
            f"- Add a '## Vocabulary' section listing 6-10 target-language words "
            f"from the entries, each bullet: '<word> — <part of speech> — "
            f"<translation in {gloss_label}> — <example sentence in the target "
            f"language>'.  The translation MUST be written in {gloss_label}, "
            "never in another language.\n"
            "- Add a '## Grammar' section listing 2-3 grammar points relevant "
            "to the content, each bullet: '<grammar point> — <rule> — "
            "<example in the target language>'.\n"
            f"- Exercises MUST be written in the target language "
            f"(fill-in-the-blank, translation, sentence construction in "
            f"{lang_label}), not English comprehension questions.\n"
            # Issue #163: constrain the exercise format and count so the
            # model never emits bare '### Exercise N:' titles with no body,
            # inline answers, or an unbounded list that truncates the tail.
            "- Write EXACTLY 4 exercises. Each exercise is: a short "
            "'### Exercise N:' title (number + one-word type, e.g. "
            "'### Exercise 1: Fill-in-the-blank') followed by the FULL "
            "question text on its own line (fill-in-the-blank uses ______ "
            "for the gap; rewriting gives the original sentence). Do NOT "
            "embed the answer in the question.\n"
            "- After all 4 exercises, add a '#### Answer Key' section "
            "listing the answer for each exercise by number. Never put an "
            "answer inside a question.\n"
        )
    prompt += (
        "\nDo NOT repeat the same audience-framing closing sentence across "
        "content sections (e.g. 'For students...' or 'This is an important "
        "distinction for students'); vary how each section closes.\n"
        "\nDo NOT add causal attributions, motivations, or explanations (e.g. "
        "'due to COVID-19 concerns', 'likely because of') that the source "
        "entries do not explicitly state. Only restate causes actually present "
        "in the source material."
    )
    if custom_instructions:
        prompt += f"\n\nAdditional instructions: {custom_instructions}"
    return prompt


# Issue #1098: the model emits the same tutorial sections with different
# heading shapes.  Accept every ATX level (``#``-``######``) and a full-line
# bold heading, and normalize trailing colon/period punctuation (ASCII/CJK).
# Same rules as the report-side ``_heading_text`` (#1082), kept local because
# the two products parse different section schemas.
_ATX_HEADING_RE = re.compile(r"^#{1,6}\s+(.+)$")
_BOLD_HEADING_RE = re.compile(r"^\*\*([^*]+)\*\*$")
_HEADING_SCAN_PATTERN = r"^#{1,6}\s+.+|^\*\*[^*]+\*\*$"


def _heading_text(line: str) -> str | None:
    """Return the normalized section name carried by a heading *line*.

    Accepts ATX headings at any level (``#`` through ``######``) and a
    full-line bold heading (``**Executive Summary**``).  Trailing colon or
    period punctuation (ASCII or CJK) is stripped so ``## Learning Objectives:``
    matches the same section as ``## Learning Objectives`` (issue #1098).
    """
    candidate = line.rstrip(":：.。 ")
    match = _ATX_HEADING_RE.match(candidate) or _BOLD_HEADING_RE.match(candidate)
    if match is None:
        return None
    return match.group(1).strip().rstrip(":：.。 ").strip().lower()


def _atx_heading_level(line: str) -> int:
    """ATX level (1-6) of *line*, or 0 when it is not an ATX heading."""
    if _ATX_HEADING_RE.match(line) is None:
        return 0
    return len(line) - len(line.lstrip("#"))


def _canon(text: str) -> str:
    """Lower-case *text* and keep ASCII letters only (issue #1104).

    ``## Core Content``, ``## core-content`` and ``## Core_content`` all
    normalize to ``corecontent`` so section names can be matched by family
    instead of by exact enumeration.
    """
    return re.sub(r"[^a-z]", "", text.lower())


# Issue #1104: the model's section vocabulary is open (``## Core Content``,
# ``## Lesson``, ``## Takeaways``, ``## Practice`` …), so a heading belongs to
# the first semantic family it contains instead of matching an exact name.
# More specific aliases come before broader ones (``furtherreading`` before
# ``reading``, ``corecontent`` before ``content``) and broad families come
# last, so ``## Further Reading`` can never be classified as content.
_TUTORIAL_SECTION_FAMILIES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("objectives", ("objective", "goal", "learningoutcome")),
    ("further_reading", ("furtherreading", "reading", "resource", "reference")),
    ("summary", ("summary", "wrapup", "conclusion", "takeaway")),
    ("exercises", ("exercise", "practice", "activity", "quiz")),
    ("vocabulary", ("vocabulary", "wordlist")),
    ("grammar", ("grammar",)),
    ("content", ("corecontent", "content", "lesson", "material", "body")),
)


def _tutorial_section_family(heading: str) -> str | None:
    """Return the semantic family of a markdown section *heading*.

    ``None`` means the heading is unrecognized; callers keep the currently
    open section instead of dropping the body that follows (issue #1104).
    """
    canon = _canon(heading)
    if not canon:
        return None
    for family, aliases in _TUTORIAL_SECTION_FAMILIES:
        if any(alias in canon for alias in aliases):
            return family
    return None


# Issue #1107: the model occasionally answers the markdown tutorial prompt
# with a JSON envelope whose single prose field carries the whole tutorial
# (``{"markdown": "## Learning Objectives\n…"}``).  Key names are compared in
# normalized form (case/separators ignored) and only a long (or already
# markdown-shaped) string counts as a body, so an ordinary tutorial JSON object
# is never mistaken for an envelope.
_TUTORIAL_PAYLOAD_KEYS = frozenset(
    {"markdown", "tutorial", "tutorialmarkdown", "content", "body", "text", "response"}
)
_TUTORIAL_PAYLOAD_MIN_CHARS = 200


def _looks_like_markdown(text: str) -> bool:
    """True when *text* carries markdown structure (a heading on its own line)."""
    return "\n" in text and re.search(_HEADING_SCAN_PATTERN, text, re.M) is not None


def _unwrap_tutorial_payload(raw: str | dict[str, Any]) -> str:
    """Return the markdown hidden inside a JSON envelope, or ``""``.

    Issue #1107: a JSON answer whose only real payload is one long prose field
    is not a tutorial schema, and parsing it as markdown loses every section.
    Accepts either the raw answer string or an already-decoded mapping; when
    several body-carrying fields qualify, the longest one wins.  A body field
    counts when it is long (>= 200 chars) or already shaped like markdown, so a
    short but complete tutorial is still unwrapped.  ``""`` means "no envelope"
    and callers keep the original input.
    """
    payload: Any = raw
    if isinstance(raw, str):
        try:
            payload = json.loads(raw)
        except ValueError:
            return ""
    if not isinstance(payload, dict):
        return ""
    candidates = [
        value
        for key, value in payload.items()
        if isinstance(value, str)
        and re.sub(r"[^a-z]", "", str(key).lower()) in _TUTORIAL_PAYLOAD_KEYS
        and (
            len(value) >= _TUTORIAL_PAYLOAD_MIN_CHARS
            or _looks_like_markdown(value)
        )
    ]
    return max(candidates, key=len) if candidates else ""


def _json_prefix_state(text: str) -> tuple[bool, list[str]]:
    """Return ``(in_string, open_bracket_stack)`` after scanning *text*.

    Only bracket structure outside strings is tracked; an escaped character
    never opens or closes anything (issue #1111).
    """
    in_string = False
    escaped = False
    stack: list[str] = []
    for ch in text:
        if escaped:
            escaped = False
            continue
        if in_string:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch in "{[":
            stack.append(ch)
        elif ch in "}]" and stack:
            stack.pop()
    return in_string, stack


def _json_cut_candidates(text: str) -> list[int]:
    """Indices just past a structural delimiter (``,`` ``]`` ``}``) outside strings.

    A prefix ending at one of these points contains only complete elements, so
    appending the missing closers can turn it into valid JSON (issue #1111).
    """
    candidates: list[int] = []
    in_string = False
    escaped = False
    for index, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if in_string:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch in ",]}":
            candidates.append(index + 1)
    return candidates


def _close_json_prefix(prefix: str) -> str | None:
    """Close an unterminated JSON *prefix* by appending the missing brackets.

    Returns ``None`` when the prefix ends inside a string (an incomplete value
    is discarded by the caller instead of being quoted shut) or when nothing
    structural is left (issue #1111).
    """
    text = prefix.rstrip()
    in_string, _stack = _json_prefix_state(text)
    if in_string:
        return None
    while text and text[-1] in ",:":
        text = text[:-1].rstrip()
    if not text:
        return None
    in_string, stack = _json_prefix_state(text)
    if in_string:
        return None
    closers = "".join("]" if opener == "[" else "}" for opener in reversed(stack))
    return text + closers


def _salvage_truncated_json(content: str) -> dict[str, Any]:
    """Recover the complete part of a JSON answer cut off mid-stream (#1111).

    Tries the answer as-is first (only the closers are missing), then trims the
    tail one complete element at a time -- at most
    :data:`_TRUNCATED_SALVAGE_ATTEMPTS` attempts -- until the prefix parses.
    Returns ``{}`` when no prefix parses.
    """
    if not content:
        return {}
    start = content.find("{")
    if start == -1:
        return {}
    text = content[start:].rstrip()
    candidates = list(dict.fromkeys([len(text), *reversed(_json_cut_candidates(text))]))
    for cut in candidates[:_TRUNCATED_SALVAGE_ATTEMPTS]:
        candidate = _close_json_prefix(text[:cut])
        if candidate is None:
            continue
        try:
            parsed = json.loads(candidate)
        except ValueError:
            continue
        if isinstance(parsed, dict) and parsed:
            return parsed
    return {}


def _parse_tutorial_json_mapping(content: str) -> dict[str, Any]:
    """Return the tutorial mapping carried by a JSON answer, or ``{}``.

    A complete object goes through :func:`json.loads`; a truncated one is
    salvaged from its last complete element (issue #1111).
    """
    text = content.strip()
    if not text.startswith("{"):
        return {}
    try:
        parsed = json.loads(text)
    except ValueError:
        parsed = None
    if isinstance(parsed, dict):
        return parsed
    return _salvage_truncated_json(text)


def _as_list(value: Any) -> list[Any]:
    """Coerce a schema field to a list without splitting a string into chars."""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _tutorial_schema_from_mapping(mapping: dict[str, Any]) -> dict[str, Any]:
    """Project a (possibly natural-keyed) JSON tutorial onto the parse schema."""
    normalized = _normalize_tutorial_keys(mapping)
    return {
        "title": str(normalized.get("title") or ""),
        "duration": str(normalized.get("duration") or ""),
        "prerequisites": str(normalized.get("prerequisites") or ""),
        "objectives": _as_list(normalized.get("objectives")),
        "content": _normalize_tutorial_sections(normalized.get("content")),
        "exercises": _as_list(normalized.get("exercises")),
        "summary": str(normalized.get("summary") or ""),
        "further_reading": _as_list(normalized.get("further_reading")),
        "vocabulary": _as_list(normalized.get("vocabulary")),
        "grammar": _as_list(normalized.get("grammar")),
    }


def _parse_tutorial_markdown(content: str) -> dict[str, Any]:
    """Parse a markdown tutorial response into the tutorial context schema.

    Handles the structure requested by ``_build_tutorial_markdown_prompt``:
    ``# title``, optional ``Duration:`` / ``Prerequisites:`` lines,
    ``## Learning Objectives`` bullets, ``## Content`` with ``### <heading>``
    subsections, ``## Exercises`` bullets or ``### Exercise N:`` headings,
    ``## Summary`` paragraph and ``## Further Reading`` bullets.  Returns
    ``{}`` when *content* is empty.
    """
    if not content:
        return {}
    unwrapped = _unwrap_tutorial_payload(content)
    if unwrapped:
        content = unwrapped
    else:
        # Issue #1111: a JSON answer (complete or truncated) is projected onto
        # the same schema instead of being parsed as markdown prose.
        json_mapping = _parse_tutorial_json_mapping(content)
        if json_mapping:
            return _tutorial_schema_from_mapping(json_mapping)
    result: dict[str, Any] = {
        "title": "",
        "duration": "",
        "prerequisites": "",
        "objectives": [],
        "content": [],
        "exercises": [],
        "summary": "",
        "further_reading": [],
        "vocabulary": [],
        "grammar": [],
    }
    current_section = ""
    content_heading = ""
    content_body: list[str] = []
    exercise_title = ""
    exercise_body: list[str] = []

    def flush_content() -> None:
        nonlocal content_heading, content_body
        body = "\n\n".join(line.strip() for line in content_body).strip()
        if content_heading or body:
            result["content"].append(
                {
                    # Issue #1098: bare prose under "## Content" (no ###
                    # subsection) is still content, never a dropped paragraph.
                    "heading": content_heading or "Overview",
                    "body": body,
                }
            )
            content_heading = ""
            content_body = []

    def flush_exercise() -> None:
        nonlocal exercise_title, exercise_body
        if exercise_title:
            result["exercises"].append(
                {
                    "title": exercise_title,
                    "description": "\n\n".join(line.strip() for line in exercise_body).strip(),
                }
            )
            exercise_title = ""
            exercise_body = []

    def is_bullet(text: str) -> bool:
        return bool(re.match(r"^(?:[-*]|\d+[.)])\s+\S", text))

    def bullet_text(text: str) -> str:
        return re.sub(r"^(?:[-*]|\d+[.)])\s+", "", text).strip()

    for raw in content.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if line.startswith("# ") and not line.startswith("## "):
            result["title"] = stripped.lstrip("#").strip()
            continue
        if not current_section and (
            stripped.lower().startswith("duration:")
            or stripped.lower().startswith("prerequisites:")
        ):
            key, _, value = stripped.partition(":")
            result[key.strip().lower()] = value.strip()
            continue

        # Issue #1098: normalize every heading shape the model may emit
        # (ATX h1-h6, full-line bold, trailing colon/period) before deciding
        # whether it opens a section or a nested subsection.
        heading = _heading_text(stripped)
        level = _atx_heading_level(stripped)

        if current_section == "content" and level == 3:
            flush_content()
            content_heading = stripped.lstrip("#").strip()
            content_body = []
            continue
        if current_section == "content" and level >= 4:
            # Deeper headings stay inside the current content subsection
            # (the pre-#1098 parser appended them to its body).
            if content_heading and stripped:
                content_body.append(stripped)
            continue
        if current_section == "exercises":
            if level >= 3:
                if level == 3:
                    flush_exercise()
                    exercise_heading = stripped.lstrip("#").strip()
                    exercise_title = (
                        re.sub(
                            r"^Exercise\s*(\d+)?\s*[:.)-]?\s*",
                            "",
                            exercise_heading,
                            flags=re.IGNORECASE,
                        ).strip()
                        or exercise_heading
                    )
                    exercise_body = []
                elif exercise_title:
                    # ``#### Answer Key`` and deeper are exercise body, not a
                    # new top-level section.
                    exercise_body.append(stripped)
                continue
            if is_bullet(stripped):
                flush_exercise()
                item = bullet_text(stripped)
                if item:
                    result["exercises"].append({"title": item, "description": ""})
                continue
            if exercise_title and stripped and heading is None:
                exercise_body.append(stripped)
                continue
        if heading is not None:
            family = _tutorial_section_family(heading)
            if family is None:
                # Issue #1104: an unrecognized heading must never swallow the
                # prose that follows it.  Keep writing into the section that is
                # already open (content is the safest default when none is).
                if current_section == "content":
                    if stripped:
                        if not content_heading:
                            content_heading = "Overview"
                        content_body.append(stripped)
                elif current_section == "exercises":
                    if exercise_title:
                        exercise_body.append(stripped)
                elif not current_section:
                    current_section = "content"
                    if stripped:
                        content_heading = "Overview"
                        content_body.append(stripped)
                continue
            flush_content()
            flush_exercise()
            current_section = family
            continue
        if current_section == "objectives":
            if is_bullet(stripped):
                item = bullet_text(stripped)
                if item:
                    result["objectives"].append(item)
            continue
        if current_section == "content":
            if stripped:
                if not content_heading:
                    # Bare prose directly under "## Content": keep it as an
                    # "Overview" section instead of dropping it.
                    content_heading = "Overview"
                content_body.append(stripped)
            continue
        if current_section == "summary":
            if stripped:
                result["summary"] = (result["summary"] + " " + stripped).strip()
            continue
        if current_section == "further_reading":
            if is_bullet(stripped):
                item = bullet_text(stripped)
                if item:
                    result["further_reading"].append(item)
            elif stripped and not line.startswith(("---", "***")):
                result["further_reading"].append(stripped)
            continue
        if current_section == "vocabulary":
            if is_bullet(stripped):
                item = bullet_text(stripped)
                if item:
                    result["vocabulary"].append(item)
            continue
        if current_section == "grammar":
            if is_bullet(stripped):
                item = bullet_text(stripped)
                if item:
                    result["grammar"].append(item)
            continue
    flush_content()
    flush_exercise()
    return result


# Issue #1098: the model sometimes answers with natural key names instead of
# the canonical tutorial schema (``learning_objectives``, ``learningObjectives``,
# ``Learning-Objectives``, ``learning objectives`` …).  Keys are compared in a
# normalized form instead of being enumerated as aliases: lower-case, then drop
# every non-alphanumeric character.  Backfill only when the canonical key is
# missing/empty; an existing canonical value is never overwritten.
_TUTORIAL_KEY_ALIASES: dict[str, tuple[str, ...]] = {
    "title": ("title", "tutorialtitle", "lessontitle"),
    "objectives": (
        "objectives",
        "learningobjectives",
        "learninggoals",
        "learningoutcomes",
        "objectiveslist",
        "goals",
    ),
    "content": ("content", "sections", "contentsections", "body", "lessons"),
    "summary": ("summary", "learningsummary", "wrapup", "conclusion"),
    "exercises": ("exercises", "practice", "activities"),
    "further_reading": ("furtherreading", "references", "sources"),
}


def _canonical_tutorial_key(key: str) -> str:
    """Case/separator-insensitive form of a tutorial schema *key*.

    ``learning_objectives``, ``learningObjectives``, ``Learning-Objectives``
    and ``learning objectives`` all normalize to ``learningobjectives``
    (issue #1098).
    """
    return re.sub(r"[^a-z0-9]", "", key.lower())


def _normalize_tutorial_sections(value: Any) -> list[dict[str, str]]:
    """Normalize every ``content``/``sections`` shape to ``{heading, body}``.

    Accepted item shapes: ``{heading, paragraphs: [...]}``,
    ``{heading, body}``, ``{heading, content}`` (string or list) and
    ``{title, text}``.  A list of strings becomes a single ``Overview``
    section and a bare string is treated as one section body (issue #1111).
    """
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    if value and all(isinstance(item, str) for item in value):
        joined = "\n\n".join(item.strip() for item in value if item.strip())
        return [{"heading": "Overview", "body": joined}] if joined else []
    sections: list[dict[str, str]] = []
    for item in value:
        if isinstance(item, str):
            if item.strip():
                sections.append({"heading": "Overview", "body": item.strip()})
            continue
        if not isinstance(item, dict):
            continue
        heading = item.get("heading") or item.get("title") or ""
        body: Any = item.get("body")
        if body is None:
            body = item.get("paragraphs")
        if body is None:
            body = item.get("content")
        if body is None:
            body = item.get("text")
        if isinstance(body, list):
            body = "\n\n".join(
                str(paragraph).strip() for paragraph in body if str(paragraph).strip()
            )
        sections.append(
            {
                "heading": str(heading or "Overview").strip(),
                "body": str(body or "").strip(),
            }
        )
    return sections


def _normalize_tutorial_keys(result: dict[str, Any]) -> dict[str, Any]:
    """Return *result* with natural key names backfilled to canonical names.

    Keys are matched through :func:`_canonical_tutorial_key`, so casing and
    separators (underscore, hyphen, spaces) do not matter.  The input mapping
    is not mutated and unknown keys are preserved.  A canonical key that
    already carries a value wins over every alias; when several aliases are
    present the first non-empty one in declared order is used (issue #1098).
    """
    normalized = dict(result)
    by_canonical: dict[str, Any] = {}
    for key, value in result.items():
        canonical = _canonical_tutorial_key(str(key))
        if canonical not in by_canonical or not by_canonical[canonical]:
            by_canonical[canonical] = value
    for canonical, aliases in _TUTORIAL_KEY_ALIASES.items():
        if normalized.get(canonical):
            continue
        for alias in aliases:
            value = by_canonical.get(alias)
            if value:
                normalized[canonical] = value
                break
    # Issue #1111: the model emits sections as {heading, paragraphs},
    # {heading, content}, {title, text} … -- normalize every shape to the
    # {heading, body} contract the renderer and completeness fill expect.
    if normalized.get("content"):
        normalized["content"] = _normalize_tutorial_sections(normalized["content"])
    return normalized


#: Issue #1114: a content body shorter than this is a shell unless the answer
#: carries the full legacy objectives + content + summary trio.
_TUTORIAL_MIN_CONTENT_CHARS = 500


def _tutorial_has_content(result: dict[str, Any]) -> bool:
    """True when a tutorial LLM result is more than a shell.

    The legacy complete shape (objectives + content + summary) is always
    accepted.  Issue #1114: a substantial tutorial that omits one heading --
    e.g. a complete 10 KB tutorial with no ``## Summary`` -- is not a shell
    either, so a content body of at least 500 characters plus one structural
    section (objectives / summary / exercises) also counts.  ``{"content":
    "todo"}`` and an empty content list stay unusable.
    """
    normalized = _normalize_tutorial_keys(result)
    sections = normalized.get("content") or []
    objectives = bool(normalized.get("objectives"))
    summary = bool((normalized.get("summary") or "").strip())
    exercises = bool(normalized.get("exercises"))
    if objectives and sections and summary:
        return True
    body_chars = sum(
        len(section.get("body") or "")
        for section in sections
        if isinstance(section, dict)
    )
    return body_chars >= _TUTORIAL_MIN_CONTENT_CHARS and (
        objectives or summary or exercises
    )


# Issue #1107: keep the newest unusable answers on disk, drop the rest.
_UNUSABLE_TUTORIAL_KEEP = 5


def _persist_unusable_tutorial(raw: str) -> str | None:
    """Write an unusable synthesis answer under ``~/.autoinfo/logs``.

    Diagnosing a fallback used to require burning another LLM call because the
    warning kept only 300 characters.  The full answer is persisted instead,
    only the newest :data:`_UNUSABLE_TUTORIAL_KEEP` files are kept, and the
    path is returned for the log line.  Any failure returns ``None`` and is
    never allowed to affect generation (issue #1107).
    """
    try:
        log_dir = Path.home() / ".autoinfo" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        path = log_dir / f"tutorial-unusable-{timestamp}.md"
        path.write_text(raw, encoding="utf-8")
        existing = sorted(
            log_dir.glob("tutorial-unusable-*.md"),
            key=lambda item: item.stat().st_mtime,
            reverse=True,
        )
        for stale in existing[_UNUSABLE_TUTORIAL_KEEP:]:
            stale.unlink(missing_ok=True)
        return str(path)
    except OSError:
        logger.debug("Could not persist unusable tutorial output", exc_info=True)
        return None


def _log_unparseable_tutorial(raw: str, *, usable: bool) -> None:
    """Issue #1098: keep an unusable synthesis answer diagnosable.

    Mirrors the #1082 report-side warning: the log payload is bounded (300
    chars of the answer, at most 10 headings), never the whole response.
    Issue #1107: the full answer is also persisted and its path logged, so a
    later investigation never has to re-run the model.
    """
    if not raw.strip() or usable:
        return
    saved = _persist_unusable_tutorial(raw)
    logger.warning(
        "Tutorial synthesis returned no parseable structure "
        "(len(raw)=%d, raw[:300]=%r, headings=%r, saved=%s)",
        len(raw),
        raw[:300],
        re.findall(_HEADING_SCAN_PATTERN, raw, re.M)[:10],
        saved or "<not saved>",
    )


def _first_sentence(text: str) -> str:
    """The first sentence of *text*, whitespace-collapsed (issue #1251)."""
    collapsed = re.sub(r"\s+", " ", str(text or "")).strip()
    if not collapsed:
        return ""
    match = re.search(r"(?<=[.!?\u3002\uff01\uff1f])\s", collapsed)
    return (collapsed[: match.start()] if match else collapsed).strip()


#: Issue #1251: the KB-derived exercise fallback asked the SAME question for
#: every entry ("What is the key finding in '<title>'?" / "Summarize the main
#: finding … in one or two sentences."), so a lesson shipped five exercises that
#: differed only by title.  Rotate through distinct task shapes so each exercise
#: asks something different, and anchor each one to a concrete detail from the
#: entry (its summary's first sentence).
_EXERCISE_TASKS: tuple[tuple[str, str], ...] = (
    (
        "What is the key finding in '{title}'?",
        "Summarize the main finding of '{title}' in one or two sentences.",
    ),
    (
        "Why does '{title}' matter?",
        "Explain in two or three sentences why the development in '{title}' is "
        "significant, citing one concrete detail from the entry.",
    ),
    (
        "Who or what is central to '{title}'?",
        "Name the people, organisations or places the entry '{title}' is about, "
        "and state what each is reported to have done.",
    ),
    (
        "How does '{title}' connect to the rest of this lesson?",
        "Relate '{title}' to at least one other section of this tutorial, using "
        "a specific point from each.",
    ),
    (
        "What could follow from '{title}'?",
        "Describe one plausible consequence of the development in '{title}', "
        "grounded in a fact the entry states.",
    ),
)


def _derived_exercise(
    index: int,
    title: str,
    summary: str,
    *,
    lang_learning: bool,
    lang_label: str,
) -> dict[str, str]:
    """One differentiated, content-anchored exercise for an entry (#1251).

    Language-learning domains keep the target-language writing task; every
    other domain rotates through :data:`_EXERCISE_TASKS` and appends the
    entry's own first sentence as the question's context.
    """
    if lang_learning:
        words = len(summary.split())
        return {
            "title": f"Write a {words}-word summary",
            "description": (
                f"Read '{title}' and write a short summary in {lang_label}. "
                "Use at least 3 words or phrases from the article."
            ),
        }
    task_title, task_body = _EXERCISE_TASKS[index % len(_EXERCISE_TASKS)]
    description = task_body.format(title=title)
    hook = _first_sentence(summary)
    if hook and hook not in description:
        description = f"{description} From the article: \"{hook}\""
    return {"title": task_title.format(title=title), "description": description}


def _entry_derived_sections(
    entries: list[dict[str, Any]],
    *,
    lang_learning: bool = False,
    target_language: str = "",
) -> tuple[list[str], list[dict[str, str]], list[dict[str, str]], list[str]]:
    """Derive objectives/content/exercises/further-reading from KB entries.

    For language-learning domains (*lang_learning* + *target_language*), the
    KB-derived fallback exercises become target-language writing practice
    instead of English "key finding" questions (backup #59).
    """
    objectives: list[str] = []
    content: list[dict[str, str]] = []
    exercises: list[dict[str, str]] = []
    further_reading: list[str] = []
    for index, entry in enumerate(entries):
        # Issue #85: never surface the internal "Entry N" numbering as a
        # user-facing heading when a title is missing — use a neutral label.
        title = entry.get("title") or "Untitled entry"
        summary = entry.get("summary") or "(no summary available)"
        if len(objectives) < 5:
            # Issue #92: learning-verb phrasing — never a verbatim copy of
            # the KB entry title (a title is not a learning objective).
            objectives.append(f"Understand the key findings in '{title}'")
        body = summary
        url = entry.get("source_url")
        if url:
            body += f" (Source: {url})"
        content.append({"heading": title, "body": body})
        lang_label = target_language or "the target language"
        exercises.append(
            _derived_exercise(
                index,
                str(title),
                summary,
                lang_learning=lang_learning,
                lang_label=lang_label,
            )
        )
        if url and url not in further_reading:
            further_reading.append(url)
    return objectives[:5], content, exercises, further_reading[:20]


# Issue #1227: an entry whose only appearance in the tutorial Content is a
# disclaimer that it carries no substantive detail ("no substantive policy
# specifics", "no substantive interview content") must not spawn an exercise.
_NO_SUBSTANTIVE_DETAIL_RE = re.compile(
    r"no substantive|not substantive|without (?:any )?substantive|"
    r"no (?:real|further|additional) (?:detail|content|findings)|"
    r"contains? no .{0,24}(?:content|detail|findings)",
    re.IGNORECASE,
)
_ENTRY_URL_RE = re.compile(r"https?://[^\s)>\]]+")


def _normalized_entry_title(title: str) -> str:
    """Case/whitespace-normalized entry title for coverage matching."""
    return re.sub(r"\s+", " ", title.strip().lower())


def _content_covered_entries(
    content: list[dict[str, Any]], entries: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Entries substantively covered by the tutorial Content (issue #1227).

    The KB-derived exercise fallback used to iterate EVERY entry while the
    Content covered only the entries the lesson actually cited — a 333-entry
    domain rendered 333 exercises for a 10-entry lesson, and exercises asked
    about entries whose Content explicitly said they carried no substantive
    detail.  An entry counts as covered when a Content section cites its source
    URL (or repeats its title) in a passage that is NOT a "no substantive
    detail" disclaimer.  Falls back to the full *entries* list when the Content
    carries no URL/title signal (e.g. the deterministic KB-derived content,
    whose headings ARE the entry titles).
    """
    if not entries or not content:
        return list(entries)
    url_substantive: dict[str, bool] = {}
    title_substantive: dict[str, bool] = {}
    for section in content:
        body = str(section.get("body") or "")
        heading = str(section.get("heading") or "")
        substantive = not _NO_SUBSTANTIVE_DETAIL_RE.search(body)
        for url in _ENTRY_URL_RE.findall(body):
            clean_url = url.rstrip(".,;:")
            url_substantive[clean_url] = url_substantive.get(clean_url, False) or substantive
        norm_heading = _normalized_entry_title(heading)
        if norm_heading:
            title_substantive[norm_heading] = (
                title_substantive.get(norm_heading, False) or substantive
            )
    covered: list[dict[str, Any]] = []
    for entry in entries:
        url = str(entry.get("source_url") or "").strip()
        title = _normalized_entry_title(str(entry.get("title") or ""))
        if (url and url_substantive.get(url)) or title_substantive.get(title):
            covered.append(entry)
    return covered or list(entries)


#: Issue #1292: reading pace for the Duration header.  Latin-script prose is
#: counted in alphanumeric words, CJK prose in characters (a CJK character
#: carries roughly a word's worth of meaning, read at ~2.5x the word rate).
_LATIN_WORD_RE = re.compile(r"[A-Za-z0-9]+")
_CJK_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_WORDS_PER_MINUTE = 200
_CJK_CHARS_PER_MINUTE = 500


def _derive_tutorial_duration(
    exercises: list[dict[str, str]], content_text: str = ""
) -> str:
    """Deterministic tutorial duration: exercise volume + reading time (#1227/#1292).

    The LLM estimated "40 minutes" for a lesson that shipped 333 exercises;
    the header must reflect the work the reader actually has to do, so the
    duration is derived from the final exercise count (1 minute per exercise)
    plus the time to READ the Content (200 words/minute, 500 CJK
    characters/minute), floor 1.  Deterministic, no LLM.

    Issue #1292: the exercise-only formula reported "10 minutes" for a lesson
    carrying 2046 words of Content — the reading time was missing entirely.
    *content_text* is the rendered Content prose (headings + bodies); the
    default ``""`` keeps the historical exercise-only reading.
    """
    minutes = len(exercises)
    if content_text:
        words = len(_LATIN_WORD_RE.findall(content_text))
        if words:
            minutes += math.ceil(words / _WORDS_PER_MINUTE)
        cjk = len(_CJK_CHAR_RE.findall(content_text))
        if cjk:
            minutes += math.ceil(cjk / _CJK_CHARS_PER_MINUTE)
    return f"{max(1, minutes)} minutes"


def _validated_exercises(
    llm_exercises: list[Any], fallback: list[dict[str, str]]
) -> list[dict[str, str]]:
    """Return the LLM exercises minus empty-bodied shells, else the fallback.

    Issue #163/#164: the flat-markdown parse can produce ``{title, ''}``
    entries (the model emitted a bare ``### Exercise N:`` heading with no
    body).  Drop entries whose description is empty/whitespace-only; when
    fewer than 2 real exercises survive, use the deterministic KB-derived
    *fallback* so the tutorial never ships a hollow exercise section.
    """
    if not llm_exercises:
        return list(fallback)
    valid: list[dict[str, str]] = []
    for item in llm_exercises:
        if isinstance(item, dict):
            title = str(item.get("title") or item.get("question") or "").strip()
            desc = str(item.get("description") or "").strip()
            if title and desc:
                valid.append({"title": title, "description": desc})
        elif isinstance(item, str) and item.strip():
            valid.append({"title": item.strip(), "description": ""})
    if len(valid) >= 2:
        return valid
    return list(fallback)


def _content_text(content: list[dict[str, Any]]) -> str:
    """All prose of the tutorial Content sections (headings + bodies)."""
    parts: list[str] = []
    for section in content:
        if isinstance(section, dict):
            for key in ("heading", "body", "key_takeaway"):
                value = section.get(key)
                if isinstance(value, str) and value.strip():
                    parts.append(value)
    return " ".join(parts)


#: Issue #1251: an objective that promises a subject area the Content never
#: covers is an unmet promise ("Identify connections between Christmas cultural
#: history and broader themes in education, engineering, and the arts" for a
#: lesson whose Content covers engineering and the arts but no education).  A
#: bounded gazetteer of common subject areas (the same approach as the #1237
#: country gazetteer) keeps the check precise; a word outside the table is
#: simply not checked.
_OBJECTIVE_SUBJECT_AREAS: frozenset[str] = frozenset(
    {
        "education",
        "engineering",
        "arts",
        "science",
        "sciences",
        "business",
        "health",
        "medicine",
        "law",
        "politics",
        "economics",
        "history",
        "culture",
        "music",
        "technology",
        "mathematics",
        "literature",
        "philosophy",
        "psychology",
        "sociology",
        "geography",
        "environment",
    }
)


def _grounded_objectives(
    objectives: list[Any], content: list[dict[str, Any]]
) -> list[str]:
    """Drop objectives that promise a subject area the Content never covers (#1251).

    Deterministic, no LLM.  An objective whose named subject areas all appear
    in the Content is kept verbatim; an objective promising an uncovered area
    is removed (never rewritten into a new promise).
    """
    if not objectives:
        return []
    content_lower = _content_text(content).lower()
    kept: list[str] = []
    for objective in objectives:
        text = str(objective)
        if not text.strip():
            continue
        promised = {
            word
            for word in _OBJECTIVE_SUBJECT_AREAS
            if re.search(rf"\b{re.escape(word)}\b", text.lower())
        }
        if any(
            not re.search(rf"\b{re.escape(word)}\b", content_lower)
            for word in promised
        ):
            logger.info(
                "Tutorial objectives (issue #1251): dropped an objective that "
                "promises a subject area the Content does not cover: %s",
                text[:120],
            )
            continue
        kept.append(text)
    return kept


#: Issue #1292: function words that carry no subject matter.  A Content
#: heading's *salient* words are what an objective must name for the section
#: to count as covered; these are dropped before the overlap test so a heading
#: like "The Reinvention of Christmas" is judged on its topic words.
_OBJECTIVE_STOPWORDS: frozenset[str] = frozenset(
    {
        "about",
        "above",
        "after",
        "again",
        "against",
        "all",
        "also",
        "among",
        "another",
        "any",
        "are",
        "because",
        "been",
        "before",
        "being",
        "below",
        "between",
        "both",
        "but",
        "can",
        "could",
        "did",
        "does",
        "doing",
        "down",
        "during",
        "each",
        "few",
        "for",
        "from",
        "further",
        "had",
        "has",
        "have",
        "having",
        "her",
        "here",
        "hers",
        "him",
        "his",
        "how",
        "into",
        "its",
        "itself",
        "just",
        "more",
        "most",
        "my",
        "nor",
        "not",
        "now",
        "off",
        "once",
        "only",
        "or",
        "other",
        "our",
        "out",
        "over",
        "own",
        "same",
        "should",
        "some",
        "such",
        "than",
        "that",
        "the",
        "their",
        "them",
        "then",
        "there",
        "these",
        "they",
        "this",
        "those",
        "through",
        "too",
        "under",
        "until",
        "very",
        "was",
        "were",
        "what",
        "when",
        "where",
        "which",
        "while",
        "who",
        "whom",
        "why",
        "will",
        "with",
        "would",
        "you",
        "your",
    }
)


def _salient_heading_words(text: str) -> set[str]:
    """Lower-cased, stopword-free, >=4-char words of a heading or objective."""
    return {
        word
        for word in re.findall(r"[a-z0-9]+", text.lower())
        if len(word) >= 4 and word not in _OBJECTIVE_STOPWORDS
    }


def _ensure_objective_coverage(
    objectives: list[Any], content: list[dict[str, Any]]
) -> list[str]:
    """Append an objective for every Content section no objective covers (#1292).

    Observed lesson: three Content sections, one objective.  #1251's
    :func:`_grounded_objectives` drops an objective that promises a subject
    area the Content never covers, but nothing adds one back for a section
    nothing promises — the Learning Objectives list silently under-describes
    the lesson.  A section counts as covered when >=50% of its heading's
    salient words appear in some objective; an uncovered heading gets the same
    derived phrasing the KB fallback uses (``Understand the key findings in
    '<heading>'``).  Existing objectives are kept verbatim, never duplicated,
    and a fully covered lesson is returned unchanged.  Deterministic, no LLM.
    """
    out = [str(objective) for objective in objectives if str(objective).strip()]
    if not content:
        return out
    added: list[str] = []
    for section in content:
        if not isinstance(section, dict):
            continue
        heading = str(section.get("heading") or "").strip()
        salient = _salient_heading_words(heading)
        if not salient:
            continue
        lowered = [objective.lower() for objective in out]
        covered = any(
            sum(
                1
                for word in salient
                if re.search(rf"\b{re.escape(word)}\b", objective_lower)
            )
            / len(salient)
            >= 0.5
            for objective_lower in lowered
        )
        if covered:
            continue
        proposed = f"Understand the key findings in '{heading}'"
        if any(existing.lower() == proposed.lower() for existing in out):
            continue
        out.append(proposed)
        added.append(heading)
    if added:
        logger.info(
            "Tutorial objectives (issue #1292): appended %d objective(s) for "
            "Content sections no objective covered: %s",
            len(added),
            "; ".join(heading[:60] for heading in added),
        )
    return out


def _align_further_reading(
    further_reading: list[Any],
    content: list[dict[str, Any]],
    exercises: list[dict[str, Any]],
    summary: str,
    entries: list[dict[str, Any]],
) -> list[str]:
    """Ensure Further Reading covers the sources the lesson actually cites (#1251).

    The observed lesson listed 2 Further Reading items while its Sources listed
    5.  The LLM-authored list is kept and any cited source it omits is appended
    (``"<title> — <url>"``), so the two lists agree.  Deterministic, no LLM.
    """
    from autoinfo.output import _collect_urls_in_value  # noqa: PLC0415

    existing = [str(item) for item in further_reading if str(item).strip()]
    cited = _collect_urls_in_value([content, exercises, summary])
    if not cited:
        return existing
    cited_entries: dict[str, dict[str, Any]] = {}
    for entry in entries:
        url = str(entry.get("source_url") or "").strip()
        if url and url in cited:
            cited_entries.setdefault(url, entry)
    if not cited_entries:
        return existing
    joined = " ".join(existing)
    joined_lower = joined.lower()
    out = list(existing)
    for url, entry in cited_entries.items():
        if url in joined:
            continue
        title = str(entry.get("title") or "").strip()
        # A hand-written reading item often names the work without its URL, so
        # match on the title too — never append a duplicate of an item that is
        # already listed.
        title_core = title.split(":")[0].strip().lower()
        if title and (
            title.lower() in joined_lower
            or (len(title_core) >= 12 and title_core in joined_lower)
        ):
            continue
        out.append(f"{title} \u2014 {url}" if title else url)
    return out


def _tutorial_closer_frame(sentence: str) -> str | None:
    """Return the repeated audience-framing frame of *sentence*, else ``None``.

    Issue #1258: consecutive tutorial sections ended with the same
    instructional frame ("For students...", "This is an important distinction
    for students").  All student-framing variants share one frame so a mixed
    set of paraphrases ("For students...", "helps students see...", "important
    distinction for students") is still de-duplicated to a single occurrence.
    """
    lowered = sentence.strip().lower()
    if len(lowered) < 10:
        return None
    if "important distinction for students" in lowered:
        return "student_audience"
    if lowered.startswith("for students"):
        return "student_audience"
    if re.search(r"\bhelps? students?\b", lowered):
        return "student_audience"
    if re.search(r"\bfor (?:the )?students?\b", lowered):
        return "student_audience"
    return None


def _dedupe_tutorial_closers(content: Any) -> Any:
    """Drop repeated audience-framing closing sentences across sections (#1258).

    Keeps the first occurrence of each frame; later sections lose only the
    repeated closing sentence, keeping their remaining prose and paragraph
    breaks.  Deterministic, tutorial-only.
    """
    if not isinstance(content, list):
        return content
    seen: set[str] = set()
    changed = False
    result: list[Any] = []
    for section in content:
        if not isinstance(section, dict):
            result.append(section)
            continue
        body = section.get("body")
        if not isinstance(body, str) or not body.strip():
            result.append(section)
            continue
        new_paragraphs: list[str] = []
        for paragraph in re.split(r"\n\s*\n", body):
            if not paragraph.strip():
                continue
            sentences = [
                sentence
                for sentence in re.split(r"(?<=[.!?])\s+", paragraph.strip())
                if sentence.strip()
            ]
            kept: list[str] = []
            for sentence in sentences:
                frame = _tutorial_closer_frame(sentence)
                if frame is not None:
                    if frame in seen:
                        changed = True
                        continue
                    seen.add(frame)
                kept.append(sentence)
            if kept:
                new_paragraphs.append(" ".join(kept))
        new_body = "\n\n".join(new_paragraphs).strip()
        if new_body != body:
            changed = True
            result.append({**section, "body": new_body})
        else:
            result.append(section)
    return result if changed else content


def _ensure_tutorial_complete(
    llm_result: dict[str, Any],
    domain: str,
    entries: list[dict[str, Any]],
    target_audience: str,
    *,
    lang_learning: bool = False,
    target_language: str = "",
    gloss_language: str = "",
) -> dict[str, Any]:
    """Guarantee the markdown tutorial never renders the all-empty template.

    Keeps every usable field from *llm_result* (title, duration, objectives,
    content, …) and fills any missing or empty section from the KB entries,
    so a domain that HAS entries always produces a complete tutorial.
    """
    from autoinfo.output.entries import _domain_display_name as _domain_display_name

    # Issue #1098: accept natural key names (learning_objectives/sections/…)
    # before deciding which sections still need a KB-derived fill.
    llm_result = _normalize_tutorial_keys(llm_result)

    objectives, content, exercises, further_reading = _entry_derived_sections(
        entries,
        lang_learning=lang_learning,
        target_language=target_language,
    )
    title = llm_result.get("title") or ""
    # Issue #92: an LLM that returns a digest/report-style title ("Weekly
    # Digest — <domain>") must not mislabel a Tutorial product — override
    # with the Tutorial semantic title.
    if not title or any(
        marker in title.lower() for marker in ("weekly digest", "digest —", "report —")
    ):
        title = f"{_domain_display_name(domain)} — Tutorial"

    # Issue #92: an LLM that copies KB entry titles verbatim as objectives
    # ("Learning Objectives 照抄文章标题") is not teaching — replace the
    # objectives with the derived learning-verb phrasing when >= 2 of them
    # are bare entry-title copies.
    llm_objectives = llm_result.get("objectives") or []
    entry_titles = {str(e.get("title") or "").strip() for e in entries}
    title_copies = sum(1 for o in llm_objectives if str(o).strip() in entry_titles)
    if title_copies >= 2:
        llm_objectives = objectives

    # Issue #92: language-learning domains need a real teaching structure.
    # When the LLM returns no vocabulary/grammar, derive a deterministic
    # vocabulary list from the target-language summaries (distinctive >=4
    # char words, capped) and a grammar point from the first summary's
    # sentence structure — so a lang tutorial is never a bare article dump.
    llm_vocabulary = llm_result.get("vocabulary") or []
    llm_grammar = llm_result.get("grammar") or []
    if lang_learning and not llm_vocabulary:
        seen: set[str] = set()
        for e in entries:
            for token in re.findall(r"[A-Za-zÀ-ÿ'’]{4,}", str(e.get("summary") or "")):
                low = token.lower()
                if low in seen:
                    continue
                seen.add(low)
                llm_vocabulary.append(f"{token} — key vocabulary from the article")
                if len(llm_vocabulary) >= 5:
                    break
            if len(llm_vocabulary) >= 5:
                break
    if lang_learning and not llm_grammar:
        first_summary = next((str(e.get("summary") or "") for e in entries if e.get("summary")), "")
        if first_summary:
            llm_grammar.append(
                f'Sentence structure — follow the clause order in "{first_summary.strip()[:60]}"'
            )
    # Issue #92: treat placeholder prerequisites ("None", "TBD") as empty so a
    # shell LLM result is filled deterministically.  Duration is NOT taken from
    # the LLM (issue #1227) — it is derived below from the final exercise
    # volume, because the model estimated "40 minutes" for a 333-exercise lesson.
    raw_prereq = str(llm_result.get("prerequisites") or "").strip()
    if raw_prereq.lower() in ("tbd", "none", "", "n/a"):
        prerequisites = "None (no prior experience required)"
    else:
        prerequisites = raw_prereq
    # Issue #1227: the exercise fallback must ask only about the entries the
    # Content actually covers (a 333-entry domain previously rendered 333
    # exercises for a 10-entry lesson, including entries whose Content said
    # they carried no substantive detail).
    final_content = _dedupe_tutorial_closers(llm_result.get("content") or content)
    covered_entries = _content_covered_entries(final_content, entries)
    if len(covered_entries) != len(entries):
        _, _, exercises, _ = _entry_derived_sections(
            covered_entries,
            lang_learning=lang_learning,
            target_language=target_language,
        )
    # Issue #163/#164: the flat-markdown parse can yield "### Exercise N:"
    # shells whose description is empty (the model emitted only a title —
    # observed with ark-code-latest: 21 titles / 1 non-empty, 13 titles /
    # 5 non-empty).  Drop empty-bodied exercises; if fewer than 2 real
    # exercises survive, fall back to the deterministic KB-derived set so
    # the tutorial never ships a hollow exercise section.
    final_exercises = _validated_exercises(llm_result.get("exercises") or [], exercises)
    # Issue #1251: an objective that promises a subject area the Content never
    # covers is an unmet promise — drop it (the deterministic derived set is the
    # fallback, so the section never empties).
    final_objectives = _grounded_objectives(llm_objectives or objectives, final_content)
    if not final_objectives:
        final_objectives = objectives
    # Issue #1292: grounding can leave a Content section with no objective at
    # all (three sections, one objective) — append the derived phrasing for
    # every section nothing promises, keeping the existing objectives verbatim.
    final_objectives = _ensure_objective_coverage(final_objectives, final_content)
    final_summary = llm_result.get("summary") or (
        f"This tutorial walks through {len(entries)} knowledge base "
        f"entries in the {domain} domain, covering the key findings "
        f"for a {target_audience} audience."
    )
    return {
        "title": title,
        "duration": _derive_tutorial_duration(
            final_exercises, _content_text(final_content)
        ),
        "prerequisites": prerequisites,
        "objectives": final_objectives,
        "content": final_content,
        "exercises": final_exercises,
        "summary": final_summary,
        # Issue #1251: Further Reading must cover the sources the lesson cites.
        "further_reading": _align_further_reading(
            llm_result.get("further_reading") or further_reading,
            final_content,
            final_exercises,
            final_summary,
            entries,
        ),
        "vocabulary": llm_vocabulary,
        "grammar": llm_grammar,
    }


def _render_tutorial_template(context: dict[str, Any]) -> str:
    """Render the tutorial data through ``tutorial.md.j2``."""
    from autoinfo.output.templating import _get_jinja_env as _get_jinja_env

    env = _get_jinja_env()
    template = env.get_template("tutorial.md.j2")
    return template.render(**context)
