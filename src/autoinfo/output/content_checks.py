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
        if item[0].isascii() and item[0].islower() and not _has_separator_early(item):
            quote = item if len(item) <= 160 else item[:160]
            issues.append(
                ContentIssue(
                    "fragment",
                    "item starts with a lowercase latin letter (possible sentence fragment)",
                    quote,
                )
            )
            continue
        if len(item) >= 25:
            tail = item.rstrip().rstrip("*_\"')]”’")
            if tail and tail[-1] not in _TERMINAL_CHARS:
                quote = item if len(item) <= 160 else item[:160]
                issues.append(
                    ContentIssue(
                        "fragment",
                        "item has no terminal punctuation (possible truncation)",
                        quote,
                    )
                )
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


def _cross_item_url_issues(text: str) -> list[ContentIssue]:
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
    issues.extend(_cross_item_url_issues(text))
    issues.extend(_further_reading_issues(text))
    return issues
