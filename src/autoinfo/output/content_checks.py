"""Deterministic content checks for rendered products (M5.4 B).

Pure, offline checks that spot the residues the blind6 audit found in
generated products: unreplaced placeholders, untranslated English blocks in a
Portuguese/Chinese product, truncated sentence fragments, duplicated tutorial
questions, and one URL attributed to two different entries.

Every check is deliberately conservative (low false-positive bias, "prefer a
miss over a false hit") and every finding carries a verbatim ``quote`` taken
from the input text so a reviewer pass can locate and replace it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ContentIssue:
    kind: str
    detail: str
    quote: str


_PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("TODO marker", re.compile(r"\bTODO\b")),
    ("TBD marker", re.compile(r"\bTBD\b")),
    ("Lorem ipsum filler", re.compile(r"Lorem\s+ipsum", re.IGNORECASE)),
    ("unrendered template token", re.compile(r"\{\{[^{}\n]{1,120}\}\}")),
    ("unrendered template token", re.compile(r"\{[a-z_][a-z0-9_]{0,40}\}")),
)

_EN_STOPWORDS: frozenset[str] = frozenset(
    {
        "the", "of", "and", "is", "that", "for", "with", "to", "in", "a", "an",
        "on", "at", "by", "it", "as", "be", "or", "from", "this", "these",
        "those", "are", "was", "were", "has", "have", "had", "will", "would",
        "can", "could", "should", "not", "but", "they", "their", "its", "which",
        "who", "what", "when", "where", "how", "why", "than", "into", "over",
        "after", "before", "also", "more", "most", "such", "there", "been",
        "being", "about", "between", "through", "during", "while", "if", "then",
        "so", "up", "out", "no", "we", "you", "he", "she", "his", "her", "our",
        "new", "one", "two", "all", "any", "each", "other", "some", "very",
        "just", "only", "own", "same", "now", "like", "get", "make", "made",
        "take", "see", "know", "think", "come", "go", "say", "said", "use",
        "used", "find", "give", "tell", "work", "call", "called", "try", "ask",
        "need", "become", "leave", "put", "mean", "keep", "still", "even",
    }
)

_EN_STOPWORDS_PT: frozenset[str] = frozenset(
    {
        "de", "do", "da", "dos", "das", "não", "nao", "para", "que", "em",
        "com", "por", "uma", "um", "os", "as", "ao", "aos", "se", "mais",
        "o", "a", "e", "é", "são", "sao", "no", "na", "nos", "nas", "pelo",
        "pela", "mas", "como", "foi", "ser", "ter", "seu", "sua",
    }
)

_PLACEHOLDER_LEAK_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"placeholder", re.IGNORECASE),
    re.compile(r"remove this", re.IGNORECASE),
    re.compile(r"TODO:", re.IGNORECASE),
    re.compile(r"Lorem ipsum", re.IGNORECASE),
)

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
_LATIN_WORD = re.compile(r"[A-Za-z']+")
_HEADING_RE = re.compile(r"^#{1,6}\s+")
_FENCE_RE = re.compile(r"^\s*```")
_LIST_PREFIX_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_META_LINE_RE = re.compile(r"^\*\*[^*]+\*\*\s*[:：]")
_META_KEY_RE = re.compile(r"^\*\*([^*]+)\*\*\s*[:：]\s*(.*)$")
_META_TEXT_PREFIXES = ("summary", "key")
_NON_WORD_PUNCT_RE = re.compile(r"[^\w\s]")
_TERMINAL_CHARS = "。！？.!?…:："


def _significant_length(text: str) -> int:
    return len(_NON_WORD_PUNCT_RE.sub("", text))


def _drop_unmatched_quotes(text: str, open_ch: str, close_ch: str) -> str:
    """Drop the marks of one quote pair that have no partner in *text*."""
    if open_ch == close_ch:
        positions = [i for i, ch in enumerate(text) if ch == open_ch]
        if len(positions) % 2 == 0:
            return text
        cut = positions[-1]
        return text[:cut] + text[cut + 1 :]
    out: list[str] = []
    open_positions: list[int] = []
    for ch in text:
        if ch == open_ch:
            open_positions.append(len(out))
            out.append(ch)
        elif ch == close_ch:
            if open_positions:
                open_positions.pop()
                out.append(ch)
            # an unmatched closing mark is dropped
        else:
            out.append(ch)
    for pos in reversed(open_positions):
        del out[pos]
    return "".join(out)


def balance_quotes(text: str) -> str:
    """Remove unbalanced quotation marks from *text* (issue #1307).

    A title or summary carrying an opening quote with no matching close (or a
    stray close) renders unbalanced; the deterministic gate reports it but the
    LLM reviewer may abstain.  Removes the unmatched marks so every remaining
    quotation mark is paired.  Other characters are untouched, so a balanced
    string is returned verbatim.
    """
    result = text
    for open_ch, close_ch in (
        ("\u201c", "\u201d"),  # curly double quotes
        ("\u00ab", "\u00bb"),  # guillemets
        ('"', '"'),  # straight double quote (symmetric)
    ):
        result = _drop_unmatched_quotes(result, open_ch, close_ch)
    return result


def _placeholder_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    seen: set[tuple[str, str]] = set()
    for label, pattern in _PLACEHOLDER_PATTERNS:
        for match in pattern.finditer(text):
            quote = match.group(0)
            key = (label, quote)
            if key in seen:
                continue
            seen.add(key)
            start = max(0, match.start() - 30)
            end = min(len(text), match.end() + 30)
            detail = f"{label} {quote!r} near: {text[start:end].strip()!r}"
            issues.append(ContentIssue("placeholder", detail, quote))
    return issues


def _looks_english(sentence: str) -> bool:
    words = _LATIN_WORD.findall(sentence.lower())
    if len(words) < 4:
        return False
    ascii_alpha = sum(1 for ch in sentence if ch.isascii() and ch.isalpha())
    other_alpha = sum(1 for ch in sentence if ch.isalpha() and not ch.isascii())
    if other_alpha > ascii_alpha * 0.15:
        return False
    en_count = sum(1 for w in words if w in _EN_STOPWORDS)
    stop_ratio = en_count / len(words)
    if stop_ratio > 0.5:
        return True
    pt_count = sum(1 for w in words if w in _EN_STOPWORDS_PT)
    return stop_ratio > 0.2 and en_count > pt_count


def _placeholder_leak_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        for pattern in _PLACEHOLDER_LEAK_PATTERNS:
            match = pattern.search(line)
            if not match:
                continue
            quote = line if len(line) <= 160 else line[:160]
            issues.append(
                ContentIssue(
                    "placeholder_leak",
                    f"placeholder/instruction phrase {match.group(0)!r} in line",
                    quote,
                )
            )
            break
    return issues


def _untranslated_issues(text: str, language: str) -> list[ContentIssue]:
    lang = language.strip().lower()
    if not (lang.startswith("pt") or lang.startswith("zh")):
        return []
    issues: list[ContentIssue] = []
    reported_quotes: set[str] = set()
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block:
            continue
        sentences = [s.strip() for s in _SENTENCE_SPLIT.split(block) if s.strip()]
        run: list[str] = []
        for sentence in sentences + [""]:
            if sentence and _looks_english(sentence):
                run.append(sentence)
                continue
            if len(run) >= 2:
                joined = " ".join(run)
                if len(joined) >= 60:
                    reported_quotes.add(joined)
                    issues.append(
                        ContentIssue(
                            "untranslated",
                            f"English block in {lang} product ({len(run)} sentences, "
                            f"{len(joined)} chars)",
                            joined,
                        )
                    )
            run = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or len(line) < 40:
            continue
        if _HEADING_RE.match(line):
            continue
        meta_text: str | None = None
        if _META_LINE_RE.match(line):
            meta_match = _META_KEY_RE.match(line)
            label = meta_match.group(1).strip().lower() if meta_match else ""
            if not label.startswith(_META_TEXT_PREFIXES):
                continue
            meta_text = meta_match.group(2).strip() if meta_match else ""
        if "http://" in line or "https://" in line:
            continue
        item = meta_text if meta_text is not None else _strip_item_prefix(line)
        if not item or len(item) < 40:
            continue
        sentences = [s.strip() for s in _SENTENCE_SPLIT.split(item) if s.strip()]
        meaningful = [
            s for s in sentences if len(_LATIN_WORD.findall(s.lower())) >= 3
        ]
        if not meaningful or not all(_looks_english(s) for s in meaningful):
            continue
        if any(meaningful[0] in quote for quote in reported_quotes):
            continue
        quote = sentences[0] if len(sentences) == 1 else item
        issues.append(
            ContentIssue(
                "untranslated",
                f"English sentence in {lang} product ({len(quote)} chars)",
                quote,
            )
        )
    return issues


def _strip_item_prefix(line: str) -> str:
    return _LIST_PREFIX_RE.sub("", line).strip()


def _has_separator_early(item: str) -> bool:
    head = item[:20]
    return any(ch in head for ch in "\u2014\uff1a:：\"'“”‘’«»")


def fragment_reason(item: str) -> str | None:
    """Why *item* reads as a sentence fragment, or ``None`` when it does not.

    The single definition of "fragment" shared by the deterministic check
    (:func:`_fragment_issues`) and the render-layer repair
    (:func:`autoinfo.output.entries._ground_digest_entry_summaries`, issue
    #1307), so what is reported is exactly what is repaired.
    """
    if item and item[0].isascii() and item[0].islower() and not _has_separator_early(item):
        return "item starts with a lowercase latin letter (possible sentence fragment)"
    if len(item) >= 25:
        tail = item.rstrip().rstrip("*_\"')]”’")
        if tail and tail[-1] not in _TERMINAL_CHARS:
            return "item has no terminal punctuation (possible truncation)"
    return None


def is_fragment_text(text: str) -> bool:
    """True when *text* starts mid-sentence or lacks terminal punctuation."""
    item = text.strip()
    return bool(item) and fragment_reason(item) is not None


def _fragment_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = raw_line.strip()
        if not line or _HEADING_RE.match(line):
            continue
        if line.startswith("|") or re.fullmatch(r"[-*_]{3,}", line):
            continue
        if _is_emphasis_wrapped(line):
            continue
        meta_text: str | None = None
        if _META_LINE_RE.match(line):
            meta_match = _META_KEY_RE.match(line)
            label = meta_match.group(1).strip().lower() if meta_match else ""
            if not label.startswith(_META_TEXT_PREFIXES):
                continue
            meta_text = meta_match.group(2).strip() if meta_match else ""
        if "http://" in line or "https://" in line:
            continue
        item = meta_text if meta_text is not None else _strip_item_prefix(line)
        if not item or item.lower().startswith(("http://", "https://")):
            continue
        if item.startswith("[") and "](" in item:
            continue
        if _significant_length(item) < 25:
            continue
        reason = fragment_reason(item)
        if reason is not None:
            quote = item if len(item) <= 160 else item[:160]
            issues.append(ContentIssue("fragment", reason, quote))
    return issues


def _normalize_question(text: str) -> str:
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", text.lower())


def _duplicate_question_issues(text: str, product_type: str) -> list[ContentIssue]:
    if product_type.strip().upper() != "TUTORIAL":
        return []
    issues: list[ContentIssue] = []
    seen: dict[str, str] = {}
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = raw_line.strip()
        stem = ""
        heading = re.match(r"^###\s+(.+)$", line)
        question = re.match(r"^(?:\u95ee\s*[：:]|Q\s*[：:])\s*(.+)$", line)
        if heading:
            stem = heading.group(1).strip()
        elif question:
            stem = question.group(1).strip()
        if not stem:
            continue
        norm = _normalize_question(stem)
        if not norm:
            continue
        if norm in seen:
            issues.append(
                ContentIssue(
                    "duplicate_question",
                    f"duplicate question stem; first seen as {seen[norm]!r}",
                    stem,
                )
            )
        else:
            seen[norm] = stem
    return issues


_DANGLING_WORDS = (
    "of", "with", "the", "and", "or", "to", "in", "for", "on", "by",
    "that", "at", "from",
)
_DANGLING_TAIL_RE = re.compile(
    r"\b(?:" + "|".join(_DANGLING_WORDS) + r")\s*\.(?=[\s\"')\]”’*_]|$)",
    re.IGNORECASE,
)


def _dangling_tail_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = raw_line.strip()
        if not line:
            continue
        for match in _DANGLING_TAIL_RE.finditer(line):
            start = 0
            for boundary in re.finditer(r"(?<=[.!?])\s+", line[: match.start()]):
                start = boundary.end()
            sentence = line[start : match.end()].strip()
            sentence = sentence.lstrip("-*+0123456789.) ").strip()
            if not sentence:
                continue
            quote = sentence if len(sentence) <= 160 else sentence[:160]
            if quote in seen:
                continue
            seen.add(quote)
            word = match.group(0).rstrip(". \t\"'*_").strip()
            issues.append(
                ContentIssue(
                    "dangling_tail",
                    f"sentence ends on a dangling function word {word!r}",
                    quote,
                )
            )
    return issues


_EXEC_SECTION_RE = re.compile(r"^##\s+(.+)$")
_EXEC_SOURCE_URL_RE = re.compile(r"\(Source:\s*(https?://[^\s)]+)\)")
_EXEC_HEADING = "executive summary"
_TAKEAWAYS_HEADING = "key takeaways"


def _exec_summary_url_issues(text: str) -> list[ContentIssue]:
    sections: dict[str, str] = {}
    current: str | None = None
    chunks: list[str] = []
    for raw_line in text.splitlines():
        heading = _EXEC_SECTION_RE.match(raw_line.strip())
        if heading:
            if current is not None:
                sections[current] = "\n".join(chunks)
            current = _normalize_question(heading.group(1))
            chunks = []
            continue
        if current is not None:
            chunks.append(raw_line)
    if current is not None:
        sections[current] = "\n".join(chunks)

    exec_body = sections.get(_normalize_question(_EXEC_HEADING))
    takeaway_body = sections.get(_normalize_question(_TAKEAWAYS_HEADING))
    if exec_body is None or takeaway_body is None:
        return []
    takeaway_urls = {
        _trim_url(m.group(0)) for m in _URL_RE.finditer(takeaway_body)
    }
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    for match in _EXEC_SOURCE_URL_RE.finditer(exec_body):
        url = _trim_url(match.group(1))
        if not url or url in takeaway_urls or url in seen:
            continue
        seen.add(url)
        issues.append(
            ContentIssue(
                "exec_url_mismatch",
                "Executive Summary cites a URL that no Key Takeaway mentions",
                url,
            )
        )
    return issues


_URL_RE = re.compile(r"https?://[^\s<>\"'()\[\]{}]+")
_REFERENCE_HEADINGS = {
    "references", "reference", "sources", "source", "\u53c2\u8003",
    "\u53c2\u8003\u8d44\u6599", "\u6765\u6e90", "\u5f15\u7528",
}


def _trim_url(url: str) -> str:
    return url.rstrip(".,;:!?)]}>＂’")


def _cross_item_url_issues(text: str, product_type: str) -> list[ContentIssue]:
    # A TUTORIAL legitimately cites the same URL in Further Reading and Sources,
    # so cross-item reuse is expected there rather than a defect.
    if product_type.strip().upper() == "TUTORIAL":
        return []
    url_items: dict[str, list[str]] = {}
    current_item: str | None = None
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = raw_line.strip()
        h2 = re.match(r"^##\s+(.+)$", line)
        if h2:
            heading = h2.group(1).strip()
            if _normalize_question(heading) in {
                _normalize_question(h) for h in _REFERENCE_HEADINGS
            }:
                current_item = None
            else:
                current_item = f"## {heading}"
            continue
        bullet = re.match(r"^-\s+\*\*(.+)$", line)
        if bullet:
            current_item = f"- **{bullet.group(1)[:80]}"
            continue
        if current_item is None:
            continue
        for match in _URL_RE.finditer(line):
            url = _trim_url(match.group(0))
            if not url:
                continue
            items = url_items.setdefault(url, [])
            if current_item not in items:
                items.append(current_item)
    issues: list[ContentIssue] = []
    for url, items in url_items.items():
        if len(items) >= 2:
            issues.append(
                ContentIssue(
                    "cross_item_url",
                    f"same URL appears under {len(items)} different items: {items}",
                    url,
                )
            )
    return issues


def _reference_missing_issues(text: str) -> list[ContentIssue]:
    reference_norm = {_normalize_question(h) for h in _REFERENCE_HEADINGS}
    reference_urls: set[str] = set()
    source_urls: list[str] = []
    seen_source: set[str] = set()
    in_references = False
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = raw_line.strip()
        h2 = _EXEC_SECTION_RE.match(line)
        if h2:
            in_references = _normalize_question(h2.group(1).strip()) in reference_norm
            continue
        if in_references:
            for match in _URL_RE.finditer(line):
                url = _trim_url(match.group(0))
                if url:
                    reference_urls.add(url)
            continue
        for match in _EXEC_SOURCE_URL_RE.finditer(line):
            url = _trim_url(match.group(1))
            if url and url not in seen_source:
                seen_source.add(url)
                source_urls.append(url)
    issues: list[ContentIssue] = []
    for url in source_urls:
        if url not in reference_urls:
            issues.append(
                ContentIssue(
                    "reference_missing",
                    "body cites a (Source: URL) missing from the References section",
                    url,
                )
            )
    return issues


_FURTHER_READING_HEADING = "further reading"
_FURTHER_SOURCE_CITATION_RE = re.compile(
    r"[（(]\s*(?:source|来源|出处|引自|参考)\s*[:：][^)）]*[)）]",
    re.IGNORECASE,
)


def _further_reading_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    in_section = False
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = raw_line.strip()
        h2 = _EXEC_SECTION_RE.match(line)
        if h2:
            in_section = (
                _normalize_question(h2.group(1).strip())
                == _normalize_question(_FURTHER_READING_HEADING)
            )
            continue
        if not in_section or not _LIST_PREFIX_RE.match(line):
            continue
        item = _strip_item_prefix(line)
        if not item:
            continue
        if (
            "http://" in line
            or "https://" in line
            or _FURTHER_SOURCE_CITATION_RE.search(line)
        ):
            continue
        quote = line if len(line) <= 160 else line[:160]
        issues.append(
            ContentIssue(
                "further_reading_no_source",
                "Further Reading bullet carries no URL or parenthesized source",
                quote,
            )
        )
    return issues


# --- Floor-layer deterministic checks (issue #1289) ------------------------
#
# Conservative, offline checks for the mechanical residues a blind review found
# in generated products: empty markup, unbalanced quotes, dangling prepositions,
# entries missing a field their peers carry, mixed synonym labels, body URLs
# absent from References (and mismatched reference titles), name variants,
# verbatim repeated sentences, and stacked-suffix invented words.  Every finding
# keeps a verbatim ``quote`` taken from the input.


def _content_lines(text: str) -> list[str]:
    """Return the lines of *text* with fenced code blocks removed."""
    lines: list[str] = []
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        lines.append(raw_line)
    return lines


_WORD_RE = re.compile(r"\w+", re.UNICODE)
_EMPHASIS_WRAPPED_RE = re.compile(r"^\*{1,2}[^*\n]+?\*{1,2}$")


def _is_emphasis_wrapped(text: str) -> bool:
    """True when *text* is a single span fully wrapped in ``*``/``**``."""
    return bool(_EMPHASIS_WRAPPED_RE.match(text))


# 1. empty_markup -----------------------------------------------------------
_EMPTY_BOLD_RE = re.compile(r"\*\*[ \t]*\*\*")
_REPEATED_STARS_RE = re.compile(r"\*{4,}")
_EMPTY_BOLD_BEFORE = frozenset(" \t([{")
_EMPTY_BOLD_AFTER = frozenset(" \t)]},.;:!?\u3002")


def _is_empty_bold_span(raw_line: str, match: re.Match[str]) -> bool:
    """True when the ``** **`` match is a standalone empty bold, not the seam
    between two adjacent bold spans (e.g. ``**Risk:** **Next**``)."""
    before = raw_line[match.start() - 1] if match.start() > 0 else ""
    after = raw_line[match.end()] if match.end() < len(raw_line) else ""
    if before and before not in _EMPTY_BOLD_BEFORE:
        return False
    if after and after not in _EMPTY_BOLD_AFTER:
        return False
    return True


def _empty_markup_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    for raw_line in _content_lines(text):
        hit = _REPEATED_STARS_RE.search(raw_line) is not None
        if not hit:
            hit = any(
                _is_empty_bold_span(raw_line, match)
                for match in _EMPTY_BOLD_RE.finditer(raw_line)
            )
        if not hit:
            continue
        line = raw_line.strip()
        if not line:
            continue
        quote = line if len(line) <= 120 else line[:120]
        if quote in seen:
            continue
        seen.add(quote)
        issues.append(
            ContentIssue(
                "empty_markup",
                "empty bold / placeholder markup (empty ** or 4+ consecutive *)",
                quote,
            )
        )
    return issues


# 2. unbalanced_quote -------------------------------------------------------
_HTML_TAG_LINE_RE = re.compile(r"^\s*<[/!]?[a-zA-Z][^>]*>")


def _unbalanced_quote_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    for raw_line in _content_lines(text):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("|"):
            continue
        if "http://" in line or "https://" in line:
            continue
        if _HTML_TAG_LINE_RE.match(line):
            continue
        if (
            line.count('"') % 2 == 0
            and line.count("\u201c") == line.count("\u201d")
            and line.count("\u00ab") == line.count("\u00bb")
        ):
            continue
        quote = line if len(line) <= 120 else line[:120]
        if quote in seen:
            continue
        seen.add(quote)
        issues.append(
            ContentIssue(
                "unbalanced_quote",
                "line carries an unbalanced quotation mark",
                quote,
            )
        )
    return issues


# 3. dangling_preposition ---------------------------------------------------
_PT_PREPOSITIONS: tuple[str, ...] = (
    "a", "ao", "aos", "com", "contra", "de", "do", "da", "dos", "das", "em",
    "entre", "na", "nas", "no", "nos", "para", "pela", "pelo", "por", "sem",
    "sobre", "at\u00e9", "sob",
)
_EN_PREPOSITIONS: tuple[str, ...] = (
    "of", "with", "to", "in", "for", "on", "by", "from", "at", "against",
    "into", "between", "about", "over", "under",
)
_PREPOSITION_RE = re.compile(
    r"\b("
    + "|".join(
        re.escape(p)
        for p in sorted(
            set(_PT_PREPOSITIONS) | set(_EN_PREPOSITIONS), key=len, reverse=True
        )
    )
    + r")\s*,",
    re.IGNORECASE,
)
_FUNCTION_WORDS: frozenset[str] = _EN_STOPWORDS | _EN_STOPWORDS_PT | frozenset(
    {"e", "ou", "mas", "que", "se", "como", "porque", "nor", "yet", "whereas"}
)


def _dangling_preposition_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    for raw_line in _content_lines(text):
        line = raw_line.strip()
        if not line:
            continue
        for sentence in _SENTENCE_SPLIT.split(line):
            sentence = sentence.strip()
            if not sentence:
                continue
            for match in _PREPOSITION_RE.finditer(sentence):
                rest = sentence[match.end():]
                words = _WORD_RE.findall(rest)
                if len(words) < 2 or words[0].lower() in _FUNCTION_WORDS:
                    continue
                quote = sentence if len(sentence) <= 160 else sentence[:160]
                if quote in seen:
                    continue
                seen.add(quote)
                issues.append(
                    ContentIssue(
                        "dangling_preposition",
                        f"preposition {match.group(1)!r} is followed by a comma "
                        "with no object",
                        quote,
                    )
                )
                break
    return issues


# 4. entry_missing_field ----------------------------------------------------
_ENTRY_PRODUCT_TYPES = frozenset({"DIGEST", "REPORT"})
_NUMBERED_ENTRY_RE = re.compile(r"^###\s+(\d+)\.\s*(.*)$", re.MULTILINE)


def _entry_blocks(text: str) -> list[tuple[str, str]]:
    """Return ``(heading_line, block_text)`` for every ``### N.`` entry."""
    lines = text.splitlines()
    starts: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        if _NUMBERED_ENTRY_RE.match(line):
            starts.append((idx, line.strip()))
    blocks: list[tuple[str, str]] = []
    for pos, (idx, heading) in enumerate(starts):
        end = starts[pos + 1][0] if pos + 1 < len(starts) else len(lines)
        for j in range(idx + 1, end):
            if re.match(r"^##\s", lines[j]):
                end = j
                break
        blocks.append((heading, "\n".join(lines[idx:end])))
    return blocks


def _has_substantive_body(block: str) -> bool:
    for raw_line in block.splitlines()[1:]:
        line = raw_line.strip()
        if _significant_length(line) < 80:
            continue
        if line.startswith("[") and "](" in line:
            continue
        return True
    return False


def _entry_missing_field_issues(text: str, product_type: str) -> list[ContentIssue]:
    if product_type.strip().upper() not in _ENTRY_PRODUCT_TYPES:
        return []
    blocks = _entry_blocks(text)
    if not blocks:
        return []
    summary_ok: list[bool] = []
    source_ok: list[bool] = []
    url_ok: list[bool] = []
    for _, block in blocks:
        has_summary = bool(
            re.search(r"\*\*(?:summary|resumo)\*\*", block, re.IGNORECASE)
        )
        summary_ok.append(has_summary or _has_substantive_body(block))
        source_ok.append(
            bool(re.search(r"\*\*(?:source|fonte)\*\*", block, re.IGNORECASE))
        )
        url_ok.append("http://" in block or "https://" in block)
    issues: list[ContentIssue] = []
    total = len(blocks)
    checks = (
        (
            summary_ok,
            "entry has neither a **Summary**/**Resumo** field nor a "
            "substantive body paragraph",
        ),
        (source_ok, "entry is missing the **Source**/**Fonte** field"),
        (url_ok, "entry carries no URL"),
    )
    for flags, detail in checks:
        if sum(flags) * 2 < total:
            continue
        for (heading, _), ok in zip(blocks, flags):
            if not ok:
                issues.append(ContentIssue("entry_missing_field", detail, heading))
    return issues


# 5. label_mixing -----------------------------------------------------------
_LABEL_GROUPS: tuple[
    tuple[str, tuple[tuple[str, re.Pattern[str]], ...]], ...
] = (
    (
        "summary",
        (
            ("summary", re.compile(r"\*\*summary\*\*", re.IGNORECASE)),
            ("resumo", re.compile(r"\*\*resumo\*\*", re.IGNORECASE)),
        ),
    ),
    (
        "source",
        (
            ("source", re.compile(r"\*\*source\*\*", re.IGNORECASE)),
            ("fonte", re.compile(r"\*\*fonte\*\*", re.IGNORECASE)),
        ),
    ),
    (
        "view source",
        (
            ("view source", re.compile(r"\[view source\]", re.IGNORECASE)),
            ("ver fonte", re.compile(r"\[ver fonte\]", re.IGNORECASE)),
        ),
    ),
)


def _label_mixing_issues(text: str) -> list[ContentIssue]:
    lines = _content_lines(text)
    issues: list[ContentIssue] = []
    for canonical, variants in _LABEL_GROUPS:
        counts = {
            key: sum(len(pattern.findall(line)) for line in lines)
            for key, pattern in variants
        }
        present = {key: count for key, count in counts.items() if count > 0}
        if len(present) < 2:
            continue
        majority_count = max(present.values())
        majority = {key for key, count in present.items() if count == majority_count}
        if len(majority) == len(present):
            # No clear majority (all forms tie): stay conservative.
            continue
        seen: set[str] = set()
        for key, pattern in variants:
            if key in majority:
                continue
            for line in lines:
                if not pattern.search(line):
                    continue
                stripped = line.strip()
                quote = stripped if len(stripped) <= 120 else stripped[:120]
                if quote in seen:
                    continue
                seen.add(quote)
                issues.append(
                    ContentIssue(
                        "label_mixing",
                        f"non-canonical label form {key!r} mixed with {canonical!r}",
                        quote,
                    )
                )
    return issues


# 6. reference_mismatch -----------------------------------------------------
_MD_LINK_URL_RE = re.compile(r"\[[^\]\n]*\]\(\s*(https?://[^)\s]+)\s*\)")
_PAREN_SOURCE_URL_RE = re.compile(
    r"[（(]\s*(?:source|fonte)\s*[:：]\s*(https?://[^)）\s]+)[)）]",
    re.IGNORECASE,
)
_NUMBERED_REF_RE = re.compile(r"^(\d+)\.\s+\*\*(.+?)\*\*")
_REFERENCE_NORM = {_normalize_question(h) for h in _REFERENCE_HEADINGS}


def _normalize_label(text: str) -> str:
    lowered = text.lower()
    spaced = re.sub(r"[^\w\s]", " ", lowered, flags=re.UNICODE)
    return re.sub(r"\s+", " ", spaced).strip()


def _titles_related(a: str, b: str) -> bool:
    na, nb = _normalize_label(a), _normalize_label(b)
    if not na or not nb:
        return True
    return na in nb or nb in na


def _reference_title_mismatch_issues(text: str) -> list[ContentIssue]:
    entries: dict[int, str] = {}
    for match in _NUMBERED_ENTRY_RE.finditer(text):
        number = int(match.group(1))
        title = match.group(2).strip()
        bold = re.match(r"\*\*(.+?)\*\*", title)
        if bold:
            title = bold.group(1).strip()
        entries[number] = title
    refs: dict[int, str] = {}
    in_references = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        heading = _EXEC_SECTION_RE.match(line)
        if heading:
            in_references = (
                _normalize_question(heading.group(1).strip()) in _REFERENCE_NORM
            )
            continue
        if not in_references:
            continue
        ref_match = _NUMBERED_REF_RE.match(line)
        if ref_match:
            refs[int(ref_match.group(1))] = ref_match.group(2).strip()
    if not entries or not refs or len(entries) != len(refs):
        return []
    common = sorted(set(entries) & set(refs))
    if not common:
        return []
    issues: list[ContentIssue] = []
    for number in common:
        entry_title = entries[number]
        ref_title = refs[number]
        if _titles_related(entry_title, ref_title):
            continue
        quote = ref_title if len(ref_title) <= 120 else ref_title[:120]
        issues.append(
            ContentIssue(
                "reference_mismatch",
                f"References entry {number} title {ref_title!r} does not match "
                f"entry {number} title {entry_title!r}",
                quote,
            )
        )
    return issues


def _reference_mismatch_issues(text: str) -> list[ContentIssue]:
    ref_urls: set[str] = set()
    body_urls: list[str] = []
    in_references = False
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = raw_line.strip()
        heading = _EXEC_SECTION_RE.match(line)
        if heading:
            in_references = (
                _normalize_question(heading.group(1).strip()) in _REFERENCE_NORM
            )
            continue
        if in_references:
            for match in _URL_RE.finditer(line):
                url = _trim_url(match.group(0))
                if url:
                    ref_urls.add(url)
            continue
        for match in _MD_LINK_URL_RE.finditer(line):
            body_urls.append(_trim_url(match.group(1)))
        for match in _PAREN_SOURCE_URL_RE.finditer(line):
            body_urls.append(_trim_url(match.group(1)))
    if not ref_urls:
        return []
    issues: list[ContentIssue] = []
    seen_urls: set[str] = set()
    for url in body_urls:
        if not url or url in ref_urls or url in seen_urls:
            continue
        seen_urls.add(url)
        issues.append(
            ContentIssue(
                "reference_mismatch",
                "body URL is not listed in the References section",
                url,
            )
        )
    issues.extend(_reference_title_mismatch_issues(text))
    return issues


# 7. name_variant -----------------------------------------------------------
_BOLD_NAME_RE = re.compile(r"\*\*([^*\n]+?)\*\*")
_ITALIC_NAME_RE = re.compile(r"(?<!\*)\*(?!\*)([^*\n]+?)\*(?!\*)")
_CURLY_NAME_RE = re.compile(r"\u201c([^\u201d\n]+?)\u201d")
_STRAIGHT_NAME_RE = re.compile(r'"([^"\n]+?)"')
_NAME_PATTERNS = (_BOLD_NAME_RE, _ITALIC_NAME_RE, _CURLY_NAME_RE, _STRAIGHT_NAME_RE)
_QUOTE_EDGES = "\"\u201c\u201d\u00ab\u00bb'\u2018\u2019"


def _normalize_name(text: str) -> str:
    lowered = text.lower()
    stripped = re.sub(r"['\u2019]s\b", "", lowered)
    spaced = re.sub(r"[^\w\s]", " ", stripped, flags=re.UNICODE)
    return re.sub(r"\s+", " ", spaced).strip()


def _name_variant_issues(text: str) -> list[ContentIssue]:
    groups: dict[str, list[str]] = {}
    for raw_line in _content_lines(text):
        for pattern in _NAME_PATTERNS:
            for match in pattern.finditer(raw_line):
                candidate = match.group(1).strip().strip(_QUOTE_EDGES).strip()
                if not candidate:
                    continue
                normalized = _normalize_name(candidate)
                if len(normalized) < 8 or len(_WORD_RE.findall(normalized)) < 2:
                    continue
                forms = groups.setdefault(normalized, [])
                if candidate not in forms:
                    forms.append(candidate)
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    for normalized, forms in groups.items():
        if len(forms) < 2:
            continue
        for form in forms:
            if form in seen:
                continue
            seen.add(form)
            issues.append(
                ContentIssue(
                    "name_variant",
                    f"name appears in {len(forms)} forms sharing "
                    f"normalized {normalized!r}",
                    form,
                )
            )
    return issues


# 8. repeated_sentence ------------------------------------------------------
def _normalize_sentence(text: str) -> str:
    lowered = text.lower()
    stripped = re.sub(r"[^\w\s]", "", lowered, flags=re.UNICODE)
    return re.sub(r"\s+", " ", stripped).strip()


def _repeated_sentence_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    first: dict[str, str] = {}
    reported: set[str] = set()
    for raw_sentence in _SENTENCE_SPLIT.split(text):
        sentence = raw_sentence.strip()
        if not sentence:
            continue
        normalized = _normalize_sentence(sentence)
        if len(normalized) < 60:
            continue
        if normalized in first:
            if normalized in reported:
                continue
            reported.add(normalized)
            quote = first[normalized]
            issues.append(
                ContentIssue(
                    "repeated_sentence",
                    "sentence repeats an earlier sentence (templated phrasing)",
                    quote if len(quote) <= 160 else quote[:160],
                )
            )
        else:
            first[normalized] = sentence
    return issues


# 9. invented_word ----------------------------------------------------------
_INVENTED_WORD_RE = re.compile(r"\w+ar(?:izando|izada|izados)\b", re.UNICODE)


def _invented_word_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    for raw_line in _content_lines(text):
        for match in _INVENTED_WORD_RE.finditer(raw_line):
            word = match.group(0)
            if word in seen:
                continue
            seen.add(word)
            issues.append(
                ContentIssue(
                    "invented_word",
                    "stacked-suffix invented word (possible corruption)",
                    word,
                )
            )
    return issues


# 10. pt_misspelling (issue #1330) ------------------------------------------
#
# Portuguese morphology traps the LLM reviewer keeps shipping into published
# products ("probição" for "proibição", "ex-diretorda" for "ex-diretora",
# "deteu" for "deteve").  There is no Portuguese spell-checker in the runtime,
# so this is a deliberately MINIMAL curated table of observed misspellings —
# never a general dictionary, never a regex carrying sample text.  Matching is
# whole-word and case-insensitive; the repair in ``output.text_repairs`` is the
# exact inverse (case-preserving substitution).
_PT_MISSPELLINGS: tuple[tuple[str, str], ...] = (
    ("probição", "proibição"),
    ("diretorda", "diretora"),
    ("deteu", "deteve"),
)


def _pt_misspelling_patterns() -> tuple[tuple[re.Pattern[str], str], ...]:
    return tuple(
        (re.compile(rf"(?<!\w){re.escape(wrong)}(?!\w)", re.IGNORECASE), right)
        for wrong, right in _PT_MISSPELLINGS
    )


_PT_MISSPELLING_PATTERNS = _pt_misspelling_patterns()


def _pt_misspelling_issues(text: str, language: str) -> list[ContentIssue]:
    if not language.strip().lower().startswith("pt"):
        return []
    issues: list[ContentIssue] = []
    seen: set[str] = set()
    for pattern, right in _PT_MISSPELLING_PATTERNS:
        for match in pattern.finditer(text):
            word = match.group(0)
            if word in seen:
                continue
            seen.add(word)
            issues.append(
                ContentIssue(
                    "pt_misspelling",
                    f"known Portuguese misspelling {word!r} (expected {right!r})",
                    word,
                )
            )
    return issues


# 11. title_inconsistency (issue #1330) -------------------------------------
#
# The same office/role rendered with two different gender forms ("Ministro da
# Saúde" vs "Ministra da Saúde") reads as an entity-inconsistency defect.
# There is no named-entity table in the runtime, so the scope is deliberately
# narrow: gendered titles are compared only when the SAME role complement
# (the two word tokens that follow the title) recurs.  A title used for two
# genuinely different people ("Ministro cubano dos Negócios Estrangeiros" vs
# "Ministra da Saúde") carries different complements and is left alone.
_GENDERED_TITLE_PAIRS: tuple[tuple[str, str], ...] = (
    ("ministro", "ministra"),
    ("diretor", "diretora"),
    ("secretário", "secretária"),
    ("secretario", "secretaria"),
    ("presidente", "presidenta"),
    ("governador", "governadora"),
    ("coordenador", "coordenadora"),
)

_TITLE_BASE: dict[str, str] = {}
for _masc, _fem in _GENDERED_TITLE_PAIRS:
    _TITLE_BASE[_masc] = _masc
    _TITLE_BASE[_fem] = _masc

_TITLE_CONTEXT_RE = re.compile(
    r"\b(?P<title>"
    + "|".join(sorted(_TITLE_BASE, key=len, reverse=True))
    + r")\b(?P<context>(?:\s+[^\W\d_]+){0,2})",
    re.IGNORECASE | re.UNICODE,
)


def _title_form_groups(text: str) -> dict[tuple[str, str], dict[str, tuple[int, str]]]:
    """Map ``(base, role-complement)`` -> ``{lowered form: (count, sample)}``.

    Lines carrying a URL are skipped: a slug such as ``…-de-diretor-municipal…``
    is not a title mention, and scanning it would invent a gender conflict.
    """
    groups: dict[tuple[str, str], dict[str, tuple[int, str]]] = {}
    in_fence = False
    for raw_line in text.splitlines():
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence or "http://" in raw_line or "https://" in raw_line:
            continue
        for match in _TITLE_CONTEXT_RE.finditer(raw_line):
            title = match.group("title").lower()
            base = _TITLE_BASE.get(title)
            if base is None:
                continue
            role = re.sub(r"\s+", " ", match.group("context")).strip().lower()
            forms = groups.setdefault((base, role), {})
            count, _sample = forms.get(title, (0, match.group("title")))
            forms[title] = (count + 1, _sample)
    return groups


def _title_inconsistency_issues(text: str) -> list[ContentIssue]:
    issues: list[ContentIssue] = []
    for (base, role), forms in _title_form_groups(text).items():
        if len(forms) < 2:
            continue
        ordered = sorted(forms.items(), key=lambda kv: (-kv[1][0], kv[0]))
        canonical = ordered[0][1][1]
        for _form, (_count, sample) in ordered[1:]:
            issues.append(
                ContentIssue(
                    "title_inconsistency",
                    f"entity title {sample!r} uses a different gender form than "
                    f"{canonical!r} for the same role complement {role!r}",
                    sample,
                )
            )
    return issues


# 12. further_reading_source_name (issue #1330) -----------------------------
#
# A tutorial's Further Reading may name its source; that name must be the one
# the product's own Sources section (or the body) already states.  Observed:
# "Inside Higher Education — ongoing coverage…" pointing at an insidehighered.com
# article the Sources section lists as "The 2027 In-and-Out List".  The name is
# neither related to the Sources title nor grounded anywhere else in the body.
_FURTHER_NAME_SPLIT_RE = re.compile(r"\s+[—–-]\s+|:\s|,")


def _further_item_name(item: str) -> str:
    """The leading source name a Further Reading bullet attributes."""
    stripped = item.strip().lstrip("*_ ").strip()
    match = _FURTHER_NAME_SPLIT_RE.search(stripped)
    name = stripped[: match.start()] if match else stripped
    return name.strip().strip("*_ \"'“”‘’").strip()


def further_reading_source_mismatches(
    text: str,
) -> list[tuple[str, str, str]]:
    """Return ``(bullet_line, ungrounded_name, grounded_title)`` triples.

    Only bullets whose URL appears in the product's own Sources section are
    examined (there is nothing authoritative to compare against otherwise).
    A name that is related to the Sources title for its URL, or that already
    appears elsewhere in the body, is considered grounded and left alone.
    """
    lines = text.splitlines()
    sources: dict[str, str] = {}
    further_indices: list[int] = []
    section: str | None = None
    in_fence = False
    for idx, raw in enumerate(lines):
        if _FENCE_RE.match(raw):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        stripped = raw.strip()
        heading = _EXEC_SECTION_RE.match(stripped)
        if heading:
            norm = _normalize_question(heading.group(1).strip())
            if norm == _normalize_question(_FURTHER_READING_HEADING):
                section = "further"
            elif norm in _REFERENCE_NORM:
                section = "sources"
            else:
                section = None
            continue
        if section == "sources":
            ref_match = _NUMBERED_REF_RE.match(stripped)
            if ref_match:
                url_match = _URL_RE.search(stripped)
                if url_match:
                    sources[_trim_url(url_match.group(0))] = ref_match.group(2).strip()
        elif section == "further":
            if _LIST_PREFIX_RE.match(stripped):
                further_indices.append(idx)
    if not further_indices:
        return []
    fr_index_set = set(further_indices)
    grounded_body = "\n".join(
        line for idx, line in enumerate(lines) if idx not in fr_index_set
    ).lower()
    mismatches: list[tuple[str, str, str]] = []
    for idx in further_indices:
        raw = lines[idx]
        url_match = _URL_RE.search(raw)
        if not url_match:
            continue
        title = sources.get(_trim_url(url_match.group(0)))
        if not title:
            continue
        name = _further_item_name(_strip_item_prefix(raw.strip()))
        if not name:
            continue
        if _titles_related(name, title):
            continue
        if name.lower() in grounded_body:
            continue
        mismatches.append((raw, name, title))
    return mismatches


def _further_reading_source_name_issues(
    text: str, product_type: str
) -> list[ContentIssue]:
    if product_type.strip().upper() != "TUTORIAL":
        return []
    return [
        ContentIssue(
            "further_reading_source_name",
            f"Further Reading names its source {name!r}, which the product's own "
            f"Sources section does not state (listed as {title!r})",
            name,
        )
        for _raw, name, title in further_reading_source_mismatches(text)
    ]


def deterministic_issues(
    text: str, *, product_type: str, language: str = ""
) -> list[ContentIssue]:
    """Return all deterministic content issues found in *text*."""
    if not text:
        return []
    issues: list[ContentIssue] = []
    issues.extend(_placeholder_issues(text))
    issues.extend(_placeholder_leak_issues(text))
    issues.extend(_untranslated_issues(text, language))
    issues.extend(_fragment_issues(text))
    issues.extend(_dangling_tail_issues(text))
    issues.extend(_exec_summary_url_issues(text))
    issues.extend(_reference_missing_issues(text))
    issues.extend(_duplicate_question_issues(text, product_type))
    issues.extend(_cross_item_url_issues(text, product_type))
    issues.extend(_further_reading_issues(text))
    issues.extend(_empty_markup_issues(text))
    issues.extend(_unbalanced_quote_issues(text))
    issues.extend(_dangling_preposition_issues(text))
    issues.extend(_entry_missing_field_issues(text, product_type))
    issues.extend(_label_mixing_issues(text))
    issues.extend(_reference_mismatch_issues(text))
    issues.extend(_name_variant_issues(text))
    issues.extend(_repeated_sentence_issues(text))
    issues.extend(_invented_word_issues(text))
    issues.extend(_pt_misspelling_issues(text, language))
    issues.extend(_title_inconsistency_issues(text))
    issues.extend(_further_reading_source_name_issues(text, product_type))
    return issues
