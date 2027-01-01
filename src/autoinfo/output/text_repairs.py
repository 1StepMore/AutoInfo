"""Deterministic text repairs for rendered products (issue #1330).

Pure, offline fixes for the floor-layer residues the M8 blind review found in
generated products: bullet items that are not complete sentences, unbalanced
quotation marks, mixed source labels, curated Portuguese misspellings,
inconsistent gendered entity titles, and a Further Reading source name the
product's own Sources section does not state.

Each repair is the exact inverse of the deterministic check in
:mod:`autoinfo.output.content_checks` that reports the defect — what is
reported is what is repaired — so a repaired product re-checks clean.  The
repairs are deliberately conservative: they never touch fenced code, never
rewrite a URL, and only rewrite a bullet/meta value when the matching check
would have flagged it.  No LLM is involved; the repair runs even without an
API key.
"""

from __future__ import annotations

import re
from collections import Counter

from autoinfo.output.content_checks import (
    _FENCE_RE,
    _HEADING_RE,
    _HTML_TAG_LINE_RE,
    _LABEL_GROUPS,
    _LIST_PREFIX_RE,
    _META_KEY_RE,
    _META_LINE_RE,
    _META_TEXT_PREFIXES,
    _PT_MISSPELLING_PATTERNS,
    _TERMINAL_CHARS,
    _TITLE_BASE,
    _TITLE_CONTEXT_RE,
    _has_separator_early,
    _significant_length,
    _title_form_groups,
    balance_quotes,
    further_reading_source_mismatches,
)

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_META_SPLIT_RE = re.compile(r"^(\*\*[^*]+\*\*\s*[:：]\s*)(.*)$")
_EMPHASIS_WRAPPED_RE = re.compile(r"^\*{1,2}[^*\n]+?\*{1,2}$")


def _match_case(original: str, target: str) -> str:
    """Return *target* cased like *original* (only the first letter matters)."""
    if original[:1].isupper():
        return target[:1].upper() + target[1:]
    return target.lower()


def _fence_flags(lines: list[str]) -> list[bool]:
    """True for each line that sits inside a fenced code block."""
    flags: list[bool] = []
    in_fence = False
    for line in lines:
        if _FENCE_RE.match(line):
            flags.append(True)
            in_fence = not in_fence
            continue
        flags.append(in_fence)
    return flags


# --- 1. bullet / meta-value sentence completion (#1330, class 1) ------------


def _terminator_for(text: str) -> str:
    return "\u3002" if len(_CJK_RE.findall(text)) >= 3 else "."


def repair_item_sentence(item: str) -> str:
    """Capitalize a lowercase latin start and ensure terminal punctuation.

    Mirrors ``content_checks.fragment_reason`` exactly: a value shorter than
    the check's significance floor is returned untouched, and so is a start
    that already reads as a complete clause (an early separator).
    """
    if not item or _significant_length(item) < 25:
        return item
    repaired = item
    if (
        repaired[0].isascii()
        and repaired[0].islower()
        and not _has_separator_early(repaired)
    ):
        repaired = repaired[0].upper() + repaired[1:]
    tail = repaired.rstrip().rstrip("*_\"')]”’")
    if tail and tail[-1] not in _TERMINAL_CHARS:
        repaired = repaired.rstrip() + _terminator_for(repaired)
    return repaired


def repair_fragment_sentences(text: str) -> str:
    """Make list items and meta values complete sentences."""
    out: list[str] = []
    in_fence = False
    for raw_line in text.split("\n"):
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            out.append(raw_line)
            continue
        if in_fence:
            out.append(raw_line)
            continue
        line = raw_line.strip()
        if not line or _HEADING_RE.match(line):
            out.append(raw_line)
            continue
        if line.startswith("|") or re.fullmatch(r"[-*_]{3,}", line):
            out.append(raw_line)
            continue
        if "http://" in line or "https://" in line:
            out.append(raw_line)
            continue
        if _EMPHASIS_WRAPPED_RE.match(line):
            out.append(raw_line)
            continue
        if _META_LINE_RE.match(line):
            meta_match = _META_KEY_RE.match(line)
            label = meta_match.group(1).strip().lower() if meta_match else ""
            if not label.startswith(_META_TEXT_PREFIXES):
                out.append(raw_line)
                continue
            split = _META_SPLIT_RE.match(raw_line)
            if split and split.group(2).strip():
                out.append(split.group(1) + repair_item_sentence(split.group(2)))
            else:
                out.append(raw_line)
            continue
        list_match = _LIST_PREFIX_RE.match(raw_line)
        if list_match:
            body = raw_line[list_match.end():]
            if body.strip().startswith("[") and "](" in body:
                out.append(raw_line)
                continue
            out.append(raw_line[: list_match.end()] + repair_item_sentence(body))
            continue
        out.append(raw_line)
    return "\n".join(out)


# --- 2. unbalanced quotation marks (#1330, class 2) -------------------------


def repair_unbalanced_quotes(text: str) -> str:
    """Balance quotation marks line by line (never touches a URL line)."""
    out: list[str] = []
    in_fence = False
    for raw_line in text.split("\n"):
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            out.append(raw_line)
            continue
        if in_fence:
            out.append(raw_line)
            continue
        line = raw_line.strip()
        if not line or line.startswith("|"):
            out.append(raw_line)
            continue
        if "http://" in line or "https://" in line:
            out.append(raw_line)
            continue
        if _HTML_TAG_LINE_RE.match(line):
            out.append(raw_line)
            continue
        out.append(balance_quotes(raw_line))
    return "\n".join(out)


# --- 3. mixed source labels (#1330, class 3) --------------------------------


def repair_label_mixing(text: str) -> str:
    """Normalize a minority source label to the document's majority form.

    The check reports the minority form only when a clear majority exists; the
    repair rewrites exactly those occurrences, so a document with a genuine
    tie (no majority) is left untouched.
    """
    lines = text.split("\n")
    flags = _fence_flags(lines)
    for _canonical, variants in _LABEL_GROUPS:
        counts = {
            key: sum(
                len(pattern.findall(line))
                for line, in_fence in zip(lines, flags)
                if not in_fence
            )
            for key, pattern in variants
        }
        present = {key: count for key, count in counts.items() if count > 0}
        if len(present) < 2:
            continue
        majority_count = max(present.values())
        majority = {key for key, count in present.items() if count == majority_count}
        if len(majority) == len(present):
            continue
        majority_key = sorted(majority)[0]
        majority_pattern = dict(variants)[majority_key]
        tally: Counter[str] = Counter()
        for line, in_fence in zip(lines, flags):
            if not in_fence:
                for match in majority_pattern.finditer(line):
                    tally[match.group(0)] += 1
        if not tally:
            continue
        canonical_text = tally.most_common(1)[0][0]
        for key, pattern in variants:
            if key in majority:
                continue
            for idx, (line, in_fence) in enumerate(zip(lines, flags)):
                if not in_fence and pattern.search(line):
                    lines[idx] = pattern.sub(canonical_text, line)
    return "\n".join(lines)


# --- 4. curated Portuguese misspellings (#1330, class 4) --------------------


def repair_pt_misspellings(text: str, language: str) -> str:
    """Fix known Portuguese misspellings in a Portuguese product."""
    if not language.strip().lower().startswith("pt"):
        return text
    result = text
    for pattern, right in _PT_MISSPELLING_PATTERNS:
        result = pattern.sub(lambda m: _match_case(m.group(0), right), result)
    return result


# --- 5. inconsistent gendered entity titles (#1330, class 5) ----------------


def repair_entity_titles(text: str) -> str:
    """Normalize a role's gendered title to the document's majority form."""
    majority: dict[tuple[str, str], str] = {}
    for (base, role), forms in _title_form_groups(text).items():
        if len(forms) < 2:
            continue
        ordered = sorted(forms.items(), key=lambda kv: (-kv[1][0], kv[0]))
        majority[(base, role)] = ordered[0][0]
    if not majority:
        return text

    def _fix(match: re.Match[str]) -> str:
        title = match.group("title")
        base = _TITLE_BASE.get(title.lower())
        role = re.sub(r"\s+", " ", match.group("context")).strip().lower()
        target = majority.get((base, role)) if base else None
        if target is None or title.lower() == target:
            return match.group(0)
        return _match_case(title, target) + match.group("context")

    out: list[str] = []
    in_fence = False
    for raw_line in text.split("\n"):
        if _FENCE_RE.match(raw_line):
            in_fence = not in_fence
            out.append(raw_line)
            continue
        if in_fence or "http://" in raw_line or "https://" in raw_line:
            out.append(raw_line)
            continue
        out.append(_TITLE_CONTEXT_RE.sub(_fix, raw_line))
    return "\n".join(out)


# --- 6. Further Reading source name (#1330, class 7) ------------------------


def _rewrite_further_name(line: str, name: str, title: str) -> str:
    idx = line.find(name)
    if idx < 0:
        return line
    return line[:idx] + title + line[idx + len(name):]


def repair_further_reading_source_names(text: str) -> str:
    """Rewrite an ungrounded Further Reading source name to the Sources title."""
    mismatches = further_reading_source_mismatches(text)
    if not mismatches:
        return text
    replacements = {raw: (name, title) for raw, name, title in mismatches}
    out: list[str] = []
    for line in text.split("\n"):
        pair = replacements.get(line)
        if pair is None:
            out.append(line)
        else:
            out.append(_rewrite_further_name(line, pair[0], pair[1]))
    return "\n".join(out)


# --- entry point ------------------------------------------------------------


def deterministic_repair(
    text: str, *, product_type: str = "", language: str = ""
) -> str:
    """Apply every deterministic repair that the product's checks would report.

    Order matters: quotation marks are balanced before sentence completion (so
    a trailing stray quote does not defeat the terminal-punctuation test), and
    labels/titles/spellings are normalized afterwards.
    """
    if not text:
        return text
    result = repair_unbalanced_quotes(text)
    result = repair_fragment_sentences(result)
    result = repair_label_mixing(result)
    result = repair_pt_misspellings(result, language)
    result = repair_entity_titles(result)
    if product_type.strip().upper() == "TUTORIAL":
        result = repair_further_reading_source_names(result)
    return result
