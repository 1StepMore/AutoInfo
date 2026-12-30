"""Tests for the factual review pass (issue #1295, M8.3 A).

The pass is fail-open and mechanical: it may only re-insert a qualifier the
source hedged with, never rewrite a sentence or change a number/URL.  These
tests pin the four things that make that true — the replacement is applied when
the quote is locatable, an unlocatable quote becomes an unresolved warning, the
numeric/URL guard still rejects a rewrite, and infrastructure failure leaves the
text byte-identical.

The LLM is always mocked through ``autoinfo.output.call_with_fallback`` (the hub
attribute the pass imports at call time); no test here touches the network.
"""

from __future__ import annotations

import json
from typing import Any

import pytest

from autoinfo.output.factual_review import _source_block, apply_factual_review

_ENTRY = {
    "title": "Finland says it shot down a Russian missile",
    "summary": "Finland believes it shot down a Russian missile over the Baltic.",
}

_TEXT = "## Takeaway\n\nFinland shot down a Russian missile over the Baltic Sea.\n"


def _reply(issues: list[dict[str, str]]) -> str:
    return json.dumps({"issues": issues})


def _entries() -> list[dict[str, Any]]:
    return [dict(_ENTRY)]


@pytest.fixture(autouse=True)
def _content_gate_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the pass independent of a developer's ambient gate settings."""
    monkeypatch.delenv("AUTOINFO_FACTUAL_GATE", raising=False)


# ---------------------------------------------------------------------------
# 1. The replacement is applied when the quote is locatable
# ---------------------------------------------------------------------------


def test_quote_hit_restores_the_qualifier(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    calls: list[dict[str, Any]] = []

    def fake_call(messages: Any, **kwargs: Any) -> str:
        calls.append(kwargs)
        return _reply(
            [
                {
                    "quote": "Finland shot down a Russian missile",
                    "replacement": "Finland believed it shot down a Russian missile",
                    "problem": "hedge dropped",
                }
            ]
        )

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fake_call)
    reviewed, unresolved = apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en"
    )

    assert "Finland believed it shot down a Russian missile" in reviewed
    assert "Finland shot down a Russian missile" not in reviewed
    assert unresolved == []
    assert len(calls) == 1
    assert calls[0]["task"] == "factual_review"
    assert calls[0]["json_mode"] is True


def test_source_block_reaches_the_prompt(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    prompts: list[str] = []

    def fake_call(messages: Any, **kwargs: Any) -> str:
        prompts.append(messages[0]["content"])
        return _reply([])

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fake_call)
    apply_factual_review(_TEXT, _entries(), product_type="DIGEST", language="en")

    assert len(prompts) == 1
    assert "Finland believes it shot down a Russian missile" in prompts[0]
    assert _TEXT.strip() in prompts[0]
    assert "DIGEST" in prompts[0]


def test_empty_replacement_is_skipped(monkeypatch: pytest.MonkeyPatch) -> None:
    """``""`` is the model's "cannot fix safely" — nothing is deleted."""
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback",
        lambda messages, **kw: _reply(
            [
                {
                    "quote": "Finland shot down a Russian missile",
                    "replacement": "",
                    "problem": "unsourced assertion",
                }
            ]
        ),
    )

    reviewed, unresolved = apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en"
    )
    assert reviewed == _TEXT
    assert unresolved == []


# ---------------------------------------------------------------------------
# 2. An unlocatable quote is reported, not applied
# ---------------------------------------------------------------------------


def test_quote_missing_from_text_is_unresolved(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback",
        lambda messages, **kw: _reply(
            [
                {
                    "quote": "A sentence the model invented.",
                    "replacement": "A sentence with a qualifier.",
                    "problem": "hedge dropped",
                }
            ]
        ),
    )

    reviewed, unresolved = apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en"
    )
    assert reviewed == _TEXT
    assert len(unresolved) == 1
    assert "factual quote not found" in unresolved[0]
    assert "A sentence the model invented." in unresolved[0]


# ---------------------------------------------------------------------------
# 3. The numeric / URL guard still rejects a rewrite
# ---------------------------------------------------------------------------


def test_replacement_changing_a_number_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    text = "## Takeaway\n\nThe trial enrolled 120 patients in 2019.\n"
    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback",
        lambda messages, **kw: _reply(
            [
                {
                    "quote": "The trial enrolled 120 patients in 2019.",
                    "replacement": "The trial enrolled 150 patients in 2019.",
                    "problem": "number changed",
                }
            ]
        ),
    )

    reviewed, unresolved = apply_factual_review(
        text, _entries(), product_type="DIGEST", language="en"
    )
    assert reviewed == text
    assert any("numeric set changed" in item for item in unresolved)


def test_replacement_changing_a_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    text = "## Takeaway\n\nDetails at https://example.com/a/b.\n"
    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback",
        lambda messages, **kw: _reply(
            [
                {
                    "quote": "Details at https://example.com/a/b.",
                    "replacement": "Details at https://example.com/a/c.",
                    "problem": "url changed",
                }
            ]
        ),
    )

    reviewed, unresolved = apply_factual_review(
        text, _entries(), product_type="DIGEST", language="en"
    )
    assert reviewed == text
    assert any("URL set changed" in item for item in unresolved)


# ---------------------------------------------------------------------------
# 4. Fail-open: infrastructure failure never changes the text
# ---------------------------------------------------------------------------


def test_exception_is_swallowed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)

    def raising_call(messages: Any, **kwargs: Any) -> str:
        raise RuntimeError("down")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", raising_call)
    reviewed, unresolved = apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en"
    )
    assert reviewed == _TEXT
    assert unresolved == []


def test_unparseable_json_leaves_text_untouched(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: True)
    monkeypatch.setattr(
        "autoinfo.output.call_with_fallback", lambda messages, **kw: "not json at all"
    )

    reviewed, unresolved = apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en"
    )
    assert reviewed == _TEXT
    assert unresolved == []


def test_missing_key_never_calls_the_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    def fail_if_called(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("LLM must not be called without a key")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fail_if_called)
    assert apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en"
    ) == (_TEXT, [])


# ---------------------------------------------------------------------------
# 5. Cheap exits: the pass is not even attempted
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("value", ["0", "false", "no", "off", "OFF"])
def test_env_disables_the_pass(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("AUTOINFO_FACTUAL_GATE", value)

    def fail_if_called(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("LLM must not be called when the gate is disabled")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fail_if_called)
    assert apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en"
    ) == (_TEXT, [])


def test_empty_entries_never_call_the_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail_if_called(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("LLM must not be called without source entries")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fail_if_called)
    assert apply_factual_review(
        _TEXT, [], product_type="DIGEST", language="en"
    ) == (_TEXT, [])
    assert apply_factual_review(
        _TEXT, None, product_type="DIGEST", language="en"  # type: ignore[arg-type]
    ) == (_TEXT, [])


def test_max_rounds_zero_returns_original(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail_if_called(*args: Any, **kwargs: Any) -> str:
        raise AssertionError("LLM must not be called when max_rounds <= 0")

    monkeypatch.setattr("autoinfo.output.call_with_fallback", fail_if_called)
    assert apply_factual_review(
        _TEXT, _entries(), product_type="DIGEST", language="en", max_rounds=0
    ) == (_TEXT, [])


# ---------------------------------------------------------------------------
# 6. Source block budget
# ---------------------------------------------------------------------------


def test_source_block_caps_each_entry_and_the_total() -> None:
    entries = [
        {"title": f"Entry {i}", "summary": "x" * 1000} for i in range(60)
    ]
    block = _source_block(entries)
    lines = block.split("\n")
    assert len(lines) <= 40
    assert all(len(line) <= 400 for line in lines)
    assert len(block) <= 6000


def test_source_block_skips_entries_without_text() -> None:
    assert _source_block([{"title": "", "summary": ""}, {"title": "T"}]) == "- T"
    assert _source_block([{"summary": "S"}]) == "- S"


# ---------------------------------------------------------------------------
# 7. Integration: ``_apply_content_gate`` runs the pass only with entries
# ---------------------------------------------------------------------------


def test_content_gate_runs_factual_review_when_entries_present(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from autoinfo.output.gates import _apply_content_gate

    monkeypatch.delenv("AUTOINFO_CONTENT_GATE", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)
    seen: list[tuple[str, list[dict[str, Any]], dict[str, Any]]] = []

    def fake_factual(text: str, entries: list[dict[str, Any]], **kwargs: Any) -> tuple[str, list[str]]:
        seen.append((text, entries, kwargs))
        return text, ["factual quote not found: hedge dropped | quote='x'"]

    monkeypatch.setattr("autoinfo.output.factual_review.apply_factual_review", fake_factual)

    entries = _entries()
    out, warnings = _apply_content_gate(
        _TEXT, "markdown", "DIGEST", {"entries": entries, "language": "en"}, None
    )

    assert out == _TEXT
    assert len(seen) == 1
    assert seen[0][1] == entries
    assert seen[0][2]["product_type"] == "DIGEST"
    assert seen[0][2]["language"] == "en"
    assert any("factual review: 1 unresolved issue(s)" in w for w in warnings)


def test_content_gate_skips_factual_review_without_entries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from autoinfo.output.gates import _apply_content_gate

    monkeypatch.delenv("AUTOINFO_CONTENT_GATE", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    def fail_if_called(*args: Any, **kwargs: Any) -> tuple[str, list[str]]:
        raise AssertionError("factual review must not run without entries")

    monkeypatch.setattr("autoinfo.output.factual_review.apply_factual_review", fail_if_called)
    out, warnings = _apply_content_gate(_TEXT, "markdown", "DIGEST", {}, None)

    assert out == _TEXT
    assert warnings == []


def test_content_gate_skips_factual_review_for_raw(monkeypatch: pytest.MonkeyPatch) -> None:
    from autoinfo.output.gates import _apply_content_gate

    monkeypatch.delenv("AUTOINFO_CONTENT_GATE", raising=False)
    monkeypatch.setattr("autoinfo.output._llm_key_available", lambda cfg=None: False)

    def fail_if_called(*args: Any, **kwargs: Any) -> tuple[str, list[str]]:
        raise AssertionError("RAW products never reach the content gate")

    monkeypatch.setattr("autoinfo.output.factual_review.apply_factual_review", fail_if_called)
    out, _ = _apply_content_gate(
        _TEXT, "markdown", "RAW", {"entries": _entries()}, None
    )
    assert out == _TEXT
