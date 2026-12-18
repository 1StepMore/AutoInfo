"""Issue #1076: JSON contract + one strict parse-failure retry.

The model can answer successfully with prose/markdown when JSON was asked
for.  That is not a transient error (retry_policy does not apply) and not a
truncation (#928): it gets exactly ONE retry with a stricter contract, and
the exhausted tier is recorded in the KB-fallback provenance.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from autoinfo.output import (
    _STRICT_JSON_SUFFIX,
    _call_llm_for_digest,
    _call_llm_for_tutorial,
    _generate_executive_summary,
    _kb_fallback_reason,
    _tutorial_has_content,
    llm_provenance,
    mark_kb_fallback,
    reset_llm_provenance,
)


def _response(content: str) -> MagicMock:
    resp = MagicMock()
    resp.choices = [MagicMock()]
    resp.choices[0].message.content = content
    resp.choices[0].finish_reason = "stop"
    return resp


def _patch_call(side_effect: list[Any]) -> Any:
    return patch("autoinfo.output.call_with_fallback", side_effect=side_effect)


@pytest.fixture(autouse=True)
def _isolated_home(tmp_path: object, monkeypatch: pytest.MonkeyPatch) -> None:
    """Issue #1118: unusable tutorial answers persist under ``Path.home()``.

    Redirect HOME/USERPROFILE so this module never writes into the real
    ``~/.autoinfo/logs`` (where the newest-5 real diagnostics would be
    crowded out by test fixtures).
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))


def test_markdown_then_json_triggers_exactly_one_strict_retry() -> None:
    """A non-JSON answer is retried once with the strict suffix; JSON wins."""
    with (
        patch("autoinfo.output.get_config_path", return_value=None),
        _patch_call(
            [
                _response("# From Demo to Real Demand\n\n## Learning Objectives\n- one"),
                _response('{"executive_summary": "ok"}'),
            ]
        ) as calls,
    ):
        result = _call_llm_for_digest("prompt")

    assert result == {"executive_summary": "ok"}
    assert calls.call_count == 2
    first, second = calls.call_args_list
    assert first.kwargs["json_mode"] is True
    assert second.kwargs["json_mode"] is True
    assert second.kwargs["messages"][1]["content"].endswith(_STRICT_JSON_SUFFIX)
    assert not first.kwargs["messages"][1]["content"].endswith(_STRICT_JSON_SUFFIX)


def test_two_non_json_answers_fall_back_with_no_json_after_retry() -> None:
    """Both answers are prose -> fallback provenance names the exhausted tier."""
    reset_llm_provenance()
    try:
        with (
            patch("autoinfo.output.get_config_path", return_value=None),
            _patch_call([_response("# heading only"), _response("still prose")]),
        ):
            assert _call_llm_for_digest("prompt") == {}

        mark_kb_fallback(_kb_fallback_reason("report_synthesis_empty"))
        assert llm_provenance()["kb_fallback_reasons"] == [
            "report_synthesis_empty:no_json_after_retry"
        ]
    finally:
        reset_llm_provenance()


def test_json_mode_rejection_retries_once_without_the_parameter() -> None:
    """A provider 400 on response_format degrades silently to a plain call."""
    rejection = RuntimeError("400: response_format is not supported by this model")
    with (
        patch("autoinfo.output.get_config_path", return_value=None),
        _patch_call([rejection, _response('{"executive_summary": "ok"}')]) as calls,
    ):
        result = _call_llm_for_digest("prompt")

    assert result == {"executive_summary": "ok"}
    assert calls.call_count == 2
    assert calls.call_args_list[0].kwargs["json_mode"] is True
    assert calls.call_args_list[1].kwargs["json_mode"] is False


def test_authentication_error_is_never_retried_for_json_mode() -> None:
    """Auth failures surface immediately (retry_policy: auth never retried)."""
    auth_error = type("AuthenticationError", (Exception,), {})("missing api key")
    with (
        patch("autoinfo.output.get_config_path", return_value=None),
        _patch_call([auth_error, _response('{"executive_summary": "ok"}')]) as calls,
    ):
        assert _call_llm_for_digest("prompt") == {}

    assert calls.call_count == 1


# ---------------------------------------------------------------------------
# Tutorial: markdown is a legitimate contract, retry only when unusable
# ---------------------------------------------------------------------------

_USABLE_MARKDOWN_TUTORIAL = """# Tutorial

## Learning Objectives
- Explain the pipeline

## Content
### Part 1
Body text for part one.

## Summary
Wrap up in one sentence.
"""


def test_tutorial_usable_markdown_is_accepted_without_retry() -> None:
    """A complete Markdown tutorial is a success — never spend the retry."""
    with (
        patch("autoinfo.output.get_config_path", return_value=None),
        _patch_call([_response(_USABLE_MARKDOWN_TUTORIAL)]) as calls,
    ):
        result = _call_llm_for_tutorial("prompt")

    assert calls.call_count == 1
    assert result["objectives"] == ["Explain the pipeline"]
    assert result["content"] and result["summary"]


def test_tutorial_unusable_markdown_then_json_succeeds() -> None:
    """#1101: contract changed from JSON to same-format Markdown.

    Objectives-only markdown is unusable -> exactly one retry, and the retry
    must still ask for the Markdown outline, never a JSON object.
    """
    with (
        patch("autoinfo.output.get_config_path", return_value=None),
        _patch_call(
            [
                _response("# Title\n\n## Learning Objectives\n- one"),
                _response(_USABLE_MARKDOWN_TUTORIAL),
            ]
        ) as calls,
    ):
        result = _call_llm_for_tutorial("prompt")

    assert calls.call_count == 2
    assert _tutorial_has_content(result) is True
    retry_prompt = calls.call_args_list[1].kwargs["messages"][1]["content"]
    assert "JSON object" not in retry_prompt
    assert "json_object" not in retry_prompt


def test_tutorial_two_unusable_answers_record_no_json_after_retry() -> None:
    """Neither answer is usable -> provenance names the exhausted tier."""
    reset_llm_provenance()
    try:
        with (
            patch("autoinfo.output.get_config_path", return_value=None),
            _patch_call(
                [
                    _response("# Title\n\n## Learning Objectives\n- one"),
                    _response("# Title\n\n## Summary\nShort."),
                ]
            ) as calls,
        ):
            _call_llm_for_tutorial("prompt")

        assert calls.call_count == 2
        mark_kb_fallback(_kb_fallback_reason("tutorial_llm_unusable"))
        assert llm_provenance()["kb_fallback_reasons"] == [
            "tutorial_llm_unusable:no_json_after_retry"
        ]
    finally:
        reset_llm_provenance()


# ---------------------------------------------------------------------------
# Report: partial synthesis is incomplete -> one strict JSON retry
# ---------------------------------------------------------------------------

_PARTIAL_REPORT_MD = "## Executive Summary\nOnly a summary, no sections.\n"
_COMPLETE_REPORT_JSON = (
    '{"executive_summary": "Full summary.", '
    '"key_findings": ["Finding one"], '
    '"recommendations": ["Recommendation one"]}'
)


def _report_inputs() -> tuple[list[Any], list[Any]]:
    entries = [
        {
            "entry_id": f"e{i}",
            "title": f"Title {i}",
            "summary": "Summary text",
            "source_url": f"https://example.test/{i}",
            "source_type": "article",
            "relevance_score": 90 - i,
        }
        for i in range(2)
    ]
    return entries, [{"theme": "Theme", "entries": entries}]


def _run_report(side_effect: list[Any]) -> tuple[dict[str, Any], MagicMock]:
    entries, groupings = _report_inputs()
    fake = MagicMock(side_effect=side_effect)
    with (
        patch("autoinfo.output._get_rmb_usd_rate", return_value=7.2),
        patch("autoinfo.output._call_llm_for_report_synthesis", fake),
    ):
        result = _generate_executive_summary(
            MagicMock(),
            entries,
            groupings,
            max_synthesis_attempts=4,
            retry_backoff_seconds=0.0,
            sleep_fn=lambda _seconds: None,
        )
    return result, fake


def test_report_partial_synthesis_retries_once_with_json() -> None:
    """#1101: contract changed from JSON to same-format Markdown.

    Exec-summary-only markdown is incomplete -> exactly one retry, whose
    prompt keeps the Markdown section contract instead of demanding JSON.
    """
    result, fake = _run_report([_PARTIAL_REPORT_MD, _COMPLETE_REPORT_JSON])

    assert fake.call_count == 2
    retry_prompt = fake.call_args_list[1].args[0]
    assert "## Executive Summary" in retry_prompt
    assert "JSON object" not in retry_prompt
    assert "json_object" not in retry_prompt
    assert result["executive_summary"] == "Full summary."
    assert result["key_findings"] == ["Finding one"]
    assert result["recommendations"] == ["Recommendation one"]


def test_report_two_non_json_answers_record_no_json_after_retry() -> None:
    """Both answers unusable -> tier recorded; partial answer is kept."""
    reset_llm_provenance()
    try:
        result, fake = _run_report([_PARTIAL_REPORT_MD, "Sorry, I cannot do that."])

        assert fake.call_count == 2
        # The partial first answer is kept so the report can still use it.
        assert result["executive_summary"]
        mark_kb_fallback(_kb_fallback_reason("report_synthesis_empty"))
        assert llm_provenance()["kb_fallback_reasons"] == [
            "report_synthesis_empty:no_json_after_retry"
        ]
    finally:
        reset_llm_provenance()
