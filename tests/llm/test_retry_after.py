"""Provider-specified retry waits (issue #1194).

Rate-limited providers often say how long to wait before retrying
("Please retry in 10 seconds", "请 10 秒后重试", or a numeric ``Retry-After``
header).  The retry loop must honor that hint -- capped at
``RETRY_AFTER_MAX_SECONDS`` -- instead of the blind exponential backoff,
while the shared retry budget keeps its existing hard stop.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from autoinfo.config import Config, LLMConfig
from autoinfo.llm import (
    RETRY_AFTER_MAX_SECONDS,
    LLMExtractor,
    _retry_after_seconds,
    call_with_fallback,
)


class StubHTTPError(RuntimeError):
    """Mirrors a LiteLLM HTTPException -- carries ``status_code``."""

    def __init__(self, status_code: int, message: str = "") -> None:
        self.status_code = status_code
        super().__init__(message or f"HTTP {status_code}")


class StubResponse:
    """Minimal ``exc.response`` shape: only ``headers`` matters here."""

    def __init__(self, headers: dict[str, str]) -> None:
        self.headers = headers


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


def _call_once_with_error(exc: Exception) -> tuple[list[float], MagicMock]:
    """First completion raises *exc*, the retry succeeds; return the sleeps."""
    mock_lm = MagicMock()
    mock_lm.completion.side_effect = [exc, _ok_response()]
    sleep_log, sleep_mock = _recorded_sleep()

    with (
        patch.object(LLMExtractor, "_get_litellm", return_value=mock_lm),
        patch("time.sleep", sleep_mock),
    ):
        call_with_fallback(
            messages=[{"role": "user", "content": "hi"}],
            config=_config(),
        )

    return sleep_log, mock_lm


# ---------------------------------------------------------------------------
# Unit: _retry_after_seconds parsing
# ---------------------------------------------------------------------------


class TestRetryAfterSeconds:
    def test_numeric_retry_after_header(self) -> None:
        exc = StubHTTPError(429, "rate limited")
        exc.response = StubResponse({"Retry-After": "7"})
        assert _retry_after_seconds(exc) == pytest.approx(7.0)

    def test_header_key_is_case_insensitive(self) -> None:
        exc = StubHTTPError(429, "rate limited")
        exc.response = StubResponse({"retry-after": "3"})
        assert _retry_after_seconds(exc) == pytest.approx(3.0)

    def test_http_date_header_is_not_usable(self) -> None:
        exc = StubHTTPError(429, "rate limited")
        exc.response = StubResponse({"Retry-After": "Wed, 21 Oct 2015 07:28:00 GMT"})
        assert _retry_after_seconds(exc) is None

    def test_english_text_hint(self) -> None:
        exc = StubHTTPError(429, "Please retry in 10 seconds before trying again")
        assert _retry_after_seconds(exc) == pytest.approx(10.0)

    def test_chinese_text_hint(self) -> None:
        exc = StubHTTPError(429, "请求过于频繁，请 10 秒后重试")
        assert _retry_after_seconds(exc) == pytest.approx(10.0)

    def test_header_wins_over_text(self) -> None:
        exc = StubHTTPError(429, "Please retry in 10 seconds")
        exc.response = StubResponse({"retry-after": "3"})
        assert _retry_after_seconds(exc) == pytest.approx(3.0)

    def test_no_hint_returns_none(self) -> None:
        assert _retry_after_seconds(StubHTTPError(429, "slow down")) is None

    def test_non_positive_hints_return_none(self) -> None:
        assert _retry_after_seconds(StubHTTPError(429, "retry in 0 seconds")) is None
        exc = StubHTTPError(429, "rate limited")
        exc.response = StubResponse({"retry-after": "0"})
        assert _retry_after_seconds(exc) is None


# ---------------------------------------------------------------------------
# Integration: the retry loop sleeps the provider-specified wait
# ---------------------------------------------------------------------------


class TestRetryAfterHonored:
    def test_429_text_suggestion_is_slept(self) -> None:
        exc = StubHTTPError(
            429,
            "Rate limit reached. Please retry in 10 seconds. 请 10 秒后重试。",
        )
        sleep_log, mock_lm = _call_once_with_error(exc)

        assert mock_lm.completion.call_count == 2, "one retry after the 429"
        assert sleep_log == [pytest.approx(10.0)]

    def test_header_suggestion_is_slept(self) -> None:
        exc = StubHTTPError(429, "rate limited")
        exc.response = StubResponse({"retry-after": "7"})
        sleep_log, mock_lm = _call_once_with_error(exc)

        assert mock_lm.completion.call_count == 2
        assert sleep_log == [pytest.approx(7.0)]

    def test_no_hint_keeps_original_backoff(self) -> None:
        with patch("autoinfo.llm._backoff_delay", return_value=3.5):
            sleep_log, _ = _call_once_with_error(StubHTTPError(429, "rate limited"))

        assert sleep_log == [pytest.approx(3.5)]

    def test_suggestion_is_capped(self) -> None:
        exc = StubHTTPError(429, "Please retry in 500 seconds")
        sleep_log, _ = _call_once_with_error(exc)

        assert sleep_log == [pytest.approx(RETRY_AFTER_MAX_SECONDS)]

    def test_budget_still_cuts_a_long_provider_wait(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("AUTOINFO_LLM_RETRY_BUDGET", "1")
        mock_lm = MagicMock()
        mock_lm.completion.side_effect = StubHTTPError(429, "Please retry in 50 seconds")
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

        assert mock_lm.completion.call_count == 1, "budget cut the retry"
        assert sleep_log == [], "no sleep past the retry budget"
