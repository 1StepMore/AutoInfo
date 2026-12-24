"""User-store profile/trial coverage restored after the Stripe test removal (#1206).

The deleted ``tests/cost/test_stripe.py`` carried the only tests that touched
``update_profile`` / ``list_profiles`` / ``activate_trial`` /
``check_trial_expiry``.  These exercise the same paths without any payment
provider.
"""

from __future__ import annotations

import pytest

from autoinfo import user_store


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(user_store, "_get_db_path", lambda: tmp_path / "users.db")
    user_store.init_db()
    yield tmp_path


def test_update_profile_changes_fields(db) -> None:
    user_store.create_profile("u1", "Alice", "a@example.com")
    updated = user_store.update_profile(
        "u1", name="Alice B", email="b@example.com", status="active", tier="premium"
    )
    assert updated is not None
    assert updated.name == "Alice B"
    assert updated.status == "active"
    assert updated.tier == "premium"


def test_update_profile_missing_user_returns_none(db) -> None:
    assert user_store.update_profile("ghost", name="x") is None


def test_delete_profile_and_list(db) -> None:
    user_store.create_profile("u1", "Alice")
    user_store.create_profile("u2", "Bob")
    assert {p.user_id for p in user_store.list_profiles()} == {"u1", "u2"}
    assert user_store.delete_profile("u1") is True
    assert user_store.delete_profile("u1") is False
    assert [p.user_id for p in user_store.list_profiles()] == ["u2"]


def test_activate_trial_sets_status_and_window(db) -> None:
    user_store.create_profile("u1", "Alice", status="inactive")
    res = user_store.activate_trial("u1", days=7)
    assert res["success"] is True
    assert res["status"] == "trial"
    assert res["trial_days"] == 7


def test_activate_trial_missing_user(db) -> None:
    res = user_store.activate_trial("ghost")
    assert res["error_code"] == "NotFound"


def test_check_trial_expiry_active(db) -> None:
    user_store.create_profile("u1", "Alice")
    user_store.activate_trial("u1", days=14)
    res = user_store.check_trial_expiry("u1")
    assert res["status"] == "active"
    assert res["days_remaining"] > 0


def test_check_trial_expiry_expired(db, monkeypatch) -> None:
    import autoinfo.user_store as us

    user_store.create_profile("u1", "Alice")
    user_store.activate_trial("u1", days=1)
    # Force the trial window into the past.
    with us._connect() as conn:
        conn.execute(
            "UPDATE user_profiles SET trial_started_at = ? WHERE user_id = ?",
            ("2020-01-01T00:00:00+00:00", "u1"),
        )
    res = user_store.check_trial_expiry("u1")
    assert res["status"] == "expired"


def test_check_trial_expiry_missing_user(db) -> None:
    res = user_store.check_trial_expiry("ghost")
    assert res["error_code"] == "NotFound"


def test_stripe_customer_legacy_columns(db) -> None:
    """Legacy columns survive the payment-surface removal (data compatibility)."""
    user_store.create_profile("u1", "Alice")
    assert user_store.get_stripe_customer_id("u1") is None
    user_store.set_stripe_customer_id("u1", "cus_123")
    assert user_store.get_stripe_customer_id("u1") == "cus_123"
    assert user_store.list_stripe_customer_ids() == {"u1": "cus_123"}
    with pytest.raises(ValueError):
        user_store.set_stripe_customer_id("ghost", "cus_x")
