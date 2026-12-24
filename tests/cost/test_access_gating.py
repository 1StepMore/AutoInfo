"""Freemium access gating (access.py) + article entitlement (consumption.py).

Replacement coverage for the deleted Stripe-era tests (#1206): the payment
surface is gone, but ``check_access`` (tier fast path, premium/enterprise
gates) and the single-article entitlement store remain.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from autoinfo.access import check_access, resolve_user_id
from autoinfo.consumption import ConsumptionEvent, ConsumptionStore


def _profile(tier: str = "free", status: str = "active") -> object:
    return type(
        "_FakeProfile",
        (),
        {
            "tier": tier,
            "status": status,
            "stripe_customer_id": "",
            "stripe_subscription_id": "",
        },
    )()


@pytest.fixture
def temp_consumption_db(tmp_path):
    db_path = tmp_path / "consumption.db"
    with patch("autoinfo.consumption._get_db_path", return_value=db_path):
        yield tmp_path


class TestCheckAccess:
    def test_free_always_allowed_without_lookup(self) -> None:
        with patch("autoinfo.access._load_user_profile") as mock_load:
            result = check_access("u1", "free")
        assert result["allowed"] is True
        assert "Free content" in result["reason"]
        mock_load.assert_not_called()

    @patch("autoinfo.access._load_user_profile")
    def test_free_user_denied_premium(self, mock_load: MagicMock) -> None:
        mock_load.return_value = _profile(tier="free")
        result = check_access("user_free", "premium")
        assert result["allowed"] is False
        assert result["upgrade_prompt"]

    @patch("autoinfo.access._load_user_profile")
    def test_premium_user_accesses_premium(self, mock_load: MagicMock) -> None:
        mock_load.return_value = _profile(tier="premium")
        result = check_access("user_premium", "premium")
        assert result["allowed"] is True
        assert result["plan"] == "premium"
        assert "tier fast path" in result["reason"]

    @patch("autoinfo.access._load_user_profile")
    def test_enterprise_user_accesses_enterprise(self, mock_load: MagicMock) -> None:
        mock_load.return_value = _profile(tier="enterprise")
        result = check_access("user_ent", "enterprise")
        assert result["allowed"] is True
        assert result["plan"] == "enterprise"

    @patch("autoinfo.access._load_user_profile")
    def test_premium_user_accesses_free(self, mock_load: MagicMock) -> None:
        mock_load.return_value = _profile(tier="premium")
        result = check_access("user_premium", "free")
        assert result["allowed"] is True
        assert "Free content" in result["reason"]

    @patch("autoinfo.access._load_user_profile")
    def test_enterprise_user_accesses_premium(self, mock_load: MagicMock) -> None:
        mock_load.return_value = _profile(tier="enterprise")
        result = check_access("user_ent", "premium")
        assert result["allowed"] is True

    @patch("autoinfo.access._load_user_profile")
    def test_premium_user_denied_enterprise(self, mock_load: MagicMock) -> None:
        mock_load.return_value = _profile(tier="premium")
        result = check_access("user_premium", "enterprise")
        assert result["allowed"] is False
        assert result["upgrade_prompt"]

    @patch("autoinfo.access._load_user_profile")
    def test_free_user_denied_enterprise(self, mock_load: MagicMock) -> None:
        mock_load.return_value = _profile(tier="free")
        result = check_access("user_free", "enterprise")
        assert result["allowed"] is False

    @patch("autoinfo.access._load_user_profile")
    def test_no_profile_denies_premium(self, mock_load: MagicMock) -> None:
        mock_load.return_value = None
        result = check_access("ghost", "premium")
        assert result["allowed"] is False
        assert result["profile_status"] == "unknown"
        assert result["plan"] == "free"

    @patch("autoinfo.access._load_user_profile")
    def test_no_profile_denies_enterprise(self, mock_load: MagicMock) -> None:
        mock_load.return_value = None
        result = check_access("ghost", "enterprise")
        assert result["allowed"] is False

    @patch("autoinfo.access._load_user_profile")
    def test_unknown_access_level_blocked_without_profile(self, mock_load: MagicMock) -> None:
        # Unknown levels map to tier 0 in the fast path, so only a missing
        # profile reaches the explicit "Unknown access level" denial.
        mock_load.return_value = None
        result = check_access("u", "platinum")
        assert result["allowed"] is False
        assert "Unknown access level" in result["reason"]

    @patch("autoinfo.access._load_user_profile")
    def test_article_entitlement_fast_path(self, mock_load: MagicMock, temp_consumption_db) -> None:
        store = ConsumptionStore()
        store.grant_article_access(user_id="user_buyer", article_id="art_99", payment_intent_id="pi_99")
        result = check_access("user_buyer", "premium", article_id="art_99")
        assert result["allowed"] is True
        assert "article entitlement fast path" in result["reason"]
        assert result["plan"] == "article_purchase"
        assert result["article_id"] == "art_99"

    @patch("autoinfo.access._load_user_profile")
    def test_article_miss_falls_through_to_tier(self, mock_load: MagicMock, temp_consumption_db) -> None:
        mock_load.return_value = _profile(tier="free", status="trial")
        result = check_access("user_nonbuyer", "premium", article_id="art_none")
        assert result["allowed"] is False
        assert result["profile_status"] == "trial"

    def test_article_entitlement_lookup_error_returns_false(self) -> None:
        from autoinfo.access import _check_article_entitlement

        with patch("autoinfo.consumption.ConsumptionStore") as mock_store:
            mock_store.return_value.check_article_access.side_effect = RuntimeError("boom")
            assert _check_article_entitlement("u", "a") is False

    def test_load_user_profile_swallows_store_errors(self) -> None:
        from autoinfo.access import _load_user_profile

        with patch("autoinfo.user_store.get_profile", side_effect=RuntimeError("db down")):
            assert _load_user_profile("u") is None


class TestResolveUserId:
    def test_explicit_user_id_wins(self) -> None:
        assert resolve_user_id("alice") == "alice"

    def test_falls_back_to_default_without_config(self) -> None:
        with patch("autoinfo.config.get_config_path", side_effect=RuntimeError("no cfg")):
            assert resolve_user_id() == "default"

    def test_uses_multi_user_default_when_configured(self) -> None:
        cfg = type("Cfg", (), {"multi_user": type("MU", (), {"default_user_id": "bob"})()})()
        with (
            patch("autoinfo.config.get_config_path", return_value="/tmp/x.yaml"),
            patch("autoinfo.config.load_config", return_value=cfg),
        ):
            assert resolve_user_id() == "bob"


class TestArticleEntitlementStore:
    def test_grant_and_check_hit(self, temp_consumption_db) -> None:
        store = ConsumptionStore()
        res = store.grant_article_access("user_a", "art_1", "pi_1")
        assert res["granted"] is True
        assert res["reason"] == "granted"
        assert store.check_article_access("user_a", "art_1") is True
        assert store.check_article_access("user_a", "art_other") is False

    def test_duplicate_grant_is_idempotent(self, temp_consumption_db) -> None:
        store = ConsumptionStore()
        assert store.grant_article_access("user_dup", "art_d", "pi_1")["granted"] is True
        second = store.grant_article_access("user_dup", "art_d", "pi_2")
        assert second["granted"] is False
        assert second["reason"] == "already_entitled"
        assert len(store.list_article_entitlements("user_dup")) == 1

    def test_list_article_entitlements(self, temp_consumption_db) -> None:
        store = ConsumptionStore()
        store.grant_article_access("user_list", "art_a", "pi_a")
        store.grant_article_access("user_list", "art_b", "pi_b")
        store.grant_article_access("user_other", "art_c", "pi_c")
        rows = store.list_article_entitlements("user_list")
        assert {r["article_id"] for r in rows} == {"art_a", "art_b"}


class TestConsumptionEvents:
    def test_event_defaults_and_roundtrip(self) -> None:
        ev = ConsumptionEvent(user_id="u1", product_type="article", product_id="a1")
        assert ev.event_id
        assert ev.timestamp
        assert ev.to_dict()["event_id"] == ev.event_id
        again = ConsumptionEvent.from_dict({"user_id": "u1", "product_type": "article", "unknown_key": 1})
        assert again.user_id == "u1"
        assert again.product_id == ""

    def test_record_event_and_list(self, temp_consumption_db) -> None:
        store = ConsumptionStore()
        store.record_event(user_id="u2", product_type="digest", product_id="d1")
        events = store.list_events("u2", limit=10)
        assert len(events) == 1
        assert events[0]["user_id"] == "u2"
        assert events[0]["metadata"] == {}
        all_events = store.list_all_events(limit=10)
        assert any(e["user_id"] == "u2" for e in all_events)

    def test_row_to_dict_handles_bad_metadata(self) -> None:
        from autoinfo.consumption import _row_to_dict

        class _Row(dict):
            pass

        row = _Row(user_id="u", metadata="not json")
        assert _row_to_dict(row)["metadata"] == {}
