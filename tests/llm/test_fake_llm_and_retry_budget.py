"""Offline fake LLM switch + bounded retry budget (issue #1008).

Locks three behaviors:

1. ``AUTOINFO_FAKE_LLM=1`` short-circuits every LLM call at
   :func:`autoinfo.llm.call_with_fallback` — no litellm import, no network,
   deterministic non-empty JSON that extraction can parse.
2. A connection failure (``InternalServerError: Connection error``) is not
   retried even though it carries HTTP 500.
3. Retry backoff shares one wall-clock budget, so a long backoff chain stops
   at the deadline instead of sleeping through all attempts.
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from autoinfo.config import Config, LLMConfig
from autoinfo.llm import (
    LLMExtractor,
    _is_retryable_error,
    call_with_fallback,
)
from autoinfo.models import Item


class StubHTTPError(RuntimeError):
    """Mirrors a LiteLLM HTTPException — carries ``status_code``."""

    def __init__(self, status_code: int, message: str = "") -> None:
        self.status_code = status_code
        super().__init__(message or f"HTTP {status_code}")


def _config() -> Config:
    return Config(
        llm=LLMConfig(
            provider="stub-provider",
            model="stub-model",
            base_url="https://stub.invalid",
            api_key="stub-key",
        )
    )


def _ok_response() -> MagicMock:
    return MagicMock(choices=[MagicMock(message=MagicMock(content="ok"))])


def _recorded_sleep() -> tuple[list[float], MagicMock]:
    sleep_log: list[float] = []

    def recording_sleep(delay: float) -> None:
        sleep_log.append(delay)

    return sleep_log, MagicMock(side_effect=recording_sleep)


# ---------------------------------------------------------------------------
# (1) AUTOINFO_FAKE_LLM=1
# ---------------------------------------------------------------------------


class TestFakeLlmSwitch:
    def test_short_circuits_before_litellm_and_returns_non_empty_json(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUTOINFO_FAKE_LLM", "1")
        mock_lm = MagicMock()
        mock_lm.completion.side_effect = AssertionError("network call in fake mode")

        with patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm) as get:
            response = call_with_fallback(
                messages=[{"role": "user", "content": "hi"}],
                config=_config(),
            )

        get.assert_not_called()
        mock_lm.completion.assert_not_called()
        content = response.choices[0].message.content
        assert content.strip()
        payload = json.loads(content)
        assert payload["tl_dr"].strip()
        assert payload["relevance_score"] == 100

    def test_extractor_yields_non_empty_fields(
        self,
        monkeypatch: pytest.MonkeyPatch,
        sample_item: Item,
    ) -> None:
        """The whole extractor path (prompt + parse) works with no model."""
        monkeypatch.setenv("AUTOINFO_FAKE_LLM", "1")

        with patch.object(
            LLMExtractor,
            "_get_litellm",
            side_effect=AssertionError("litellm must not be reached in fake mode"),
        ):
            result = LLMExtractor(config=_config()).extract(sample_item)

        assert result.item_id == sample_item.id
        assert result.tl_dr.strip()
        assert result.key_points
        assert result.entities

    def test_switch_is_explicit(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Without the env var the real completion path is still used."""
        monkeypatch.delenv("AUTOINFO_FAKE_LLM", raising=False)
        mock_lm = MagicMock()
        mock_lm.completion.return_value = _ok_response()

        with patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm):
            response = call_with_fallback(
                messages=[{"role": "user", "content": "hi"}],
                config=_config(),
            )

        assert mock_lm.completion.call_count == 1
        assert response.choices[0].message.content == "ok"


# ---------------------------------------------------------------------------
# (2) connection error fail-fast
# ---------------------------------------------------------------------------


class TestConnectionErrorFailFast:
    def test_connection_error_is_not_retryable(self) -> None:
        # LiteLLM reports a dead endpoint as HTTP 500 with this message.
        assert _is_retryable_error(StubHTTPError(500, "Connection error")) is False
        # A genuine transient 5xx keeps the historical retry semantics.
        assert _is_retryable_error(StubHTTPError(503)) is True
        assert _is_retryable_error(StubHTTPError(429)) is True

    def test_no_retry_or_sleep_for_connection_error(self) -> None:
        mock_lm = MagicMock()
        mock_lm.completion.side_effect = StubHTTPError(500, "Connection error")
        sleep_log, sleep_mock = _recorded_sleep()

        with (
            patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm),
            patch("time.sleep", sleep_mock),
        ):
            with pytest.raises(RuntimeError, match="All LLM models"):
                call_with_fallback(
                    messages=[{"role": "user", "content": "hi"}],
                    config=_config(),
                )

        assert mock_lm.completion.call_count == 1, "connection error must fail fast"
        assert sleep_log == [], "no backoff sleep for an unreachable endpoint"


# ---------------------------------------------------------------------------
# (3) total retry budget
# ---------------------------------------------------------------------------


class TestRetryBudget:
    def test_budget_stops_before_a_long_backoff(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUTOINFO_LLM_RETRY_BUDGET", "1")
        mock_lm = MagicMock()
        mock_lm.completion.side_effect = StubHTTPError(503)
        sleep_log, sleep_mock = _recorded_sleep()

        with (
            patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm),
            patch("time.sleep", sleep_mock),
            # First retry fits the budget; the second would blow past it.
            patch("autoinfo.llm._backoff_delay", side_effect=[0.2, 5.0]),
        ):
            with pytest.raises(RuntimeError, match="All LLM models"):
                call_with_fallback(
                    messages=[{"role": "user", "content": "hi"}],
                    config=_config(),
                )

        assert mock_lm.completion.call_count == 2, "budget cut the second retry"
        assert sleep_log == [0.2], "only the in-budget backoff was slept"

    def test_zero_budget_disables_retries(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUTOINFO_LLM_RETRY_BUDGET", "0")
        mock_lm = MagicMock()
        mock_lm.completion.side_effect = StubHTTPError(503)
        sleep_log, sleep_mock = _recorded_sleep()

        with (
            patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm),
            patch("time.sleep", sleep_mock),
        ):
            with pytest.raises(RuntimeError, match="All LLM models"):
                call_with_fallback(
                    messages=[{"role": "user", "content": "hi"}],
                    config=_config(),
                )

        assert mock_lm.completion.call_count == 1
        assert sleep_log == []

    def test_invalid_budget_falls_back_to_default(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from autoinfo.llm import MAX_LLM_RETRY_BUDGET_SECONDS, _retry_budget_seconds

        monkeypatch.setenv("AUTOINFO_LLM_RETRY_BUDGET", "not-a-number")
        assert _retry_budget_seconds() == MAX_LLM_RETRY_BUDGET_SECONDS


# ---------------------------------------------------------------------------
# (4) process pre-flight accepts fake mode
# ---------------------------------------------------------------------------


class TestProcessPreflight:
    def test_fake_mode_counts_as_usable_credential(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A keyless machine must not be blocked before the fake LLM runs."""
        from autoinfo.process import _has_usable_llm_credential

        monkeypatch.delenv("AUTOINFO_LLM_API_KEY", raising=False)
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("AUTOINFO_FAKE_LLM", raising=False)
        # LLMExtractor.__init__ sets <PROVIDER>_API_KEY via setdefault; clear the
        # stub provider too so this test is not order-dependent.
        monkeypatch.delenv("STUB-PROVIDER_API_KEY", raising=False)
        keyless = Config(llm=LLMConfig(provider="stub-provider", model="stub-model"))

        assert _has_usable_llm_credential(keyless) is False
        monkeypatch.setenv("AUTOINFO_FAKE_LLM", "1")
        assert _has_usable_llm_credential(keyless) is True
