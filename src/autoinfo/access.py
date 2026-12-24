"""Freemium access gating (G15) + single-article entitlement (E12).

Pure local-data-model checks: tier/status come from ``autoinfo.user_store``
and article entitlements from ``autoinfo.consumption``.  No payment provider
is contacted — the paid-subscription surface was archived (#1206).
"""

from __future__ import annotations

import logging
from typing import Any

from autoinfo.models import UserProfile

logger = logging.getLogger(__name__)


def resolve_user_id(user_id: str | None = None) -> str:
    """Resolve the effective end-user id.

    Precedence (highest to lowest):
    1. Explicit ``user_id`` argument
    2. Config ``multi_user.default_user_id``
    3. Hard-coded fallback ``"default"`` (single-user mode)
    """
    if user_id:
        return user_id
    try:
        from autoinfo.config import get_config_path, load_config

        path = get_config_path()
        if path:
            cfg = load_config(path)
            if getattr(cfg, "multi_user", None) and cfg.multi_user.default_user_id:
                return cfg.multi_user.default_user_id
    except Exception:
        pass
    return "default"


def _load_user_profile(end_user_id: str) -> UserProfile | None:
    """Load a UserProfile from the user store, if available."""
    try:
        from autoinfo.user_store import get_profile

        return get_profile(end_user_id)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Freemium access gating (G15) + single-article entitlement (E12)
# ---------------------------------------------------------------------------


def _check_article_entitlement(user_id: str, article_id: str) -> bool:
    """Check whether *user_id* owns single-article access to *article_id*.

    Convenience wrapper around ``ConsumptionStore.check_article_access``
    that catches storage errors silently and returns ``False`` on failure.
    """
    try:
        from autoinfo.consumption import ConsumptionStore

        return ConsumptionStore().check_article_access(user_id, article_id)
    except Exception:
        logger.debug(
            "Article entitlement check failed for user=%s article=%s",
            user_id,
            article_id,
            exc_info=True,
        )
        return False


def check_access(
    end_user_id: str,
    access_level: str = "free",
    *,
    article_id: str = "",
) -> dict[str, Any]:
    """Check whether *end_user_id* has access to content at *access_level*.

    Implements the freemium gating logic (G15) plus single-article
    entitlement (E12):

    - ``"free"`` — always allowed.
    - ``"premium"`` — requires a premium-or-higher ``UserProfile.tier``.
      Falls back to the article entitlement check when *article_id* is
      supplied.
    - ``"enterprise"`` — requires enterprise-tier access (plan/tier
      indicates enterprise billing tier).
    - ``article_id`` (keyword-only) — when supplied, precedes all other
      checks: single-article purchasers are always allowed regardless of
      tier, for the specified article only.

    Parameters
    ----------
    end_user_id:
        AutoInfo end-user identifier.
    access_level:
        Required access level: ``"free"``, ``"premium"``, or ``"enterprise"``.
    article_id:
        Optional article identifier for single-article entitlement check
        (E12).  When supplied and the user has purchased this article,
        access is granted immediately.

    Returns
    -------
    dict with keys:
        - ``allowed`` (bool) — whether access is granted.
        - ``reason`` (str) — human-readable explanation.
        - ``access_level`` (str) — requested access level.
        - ``end_user_id`` (str) — user ID checked.
        - ``upgrade_prompt`` (str | None) — upgrade prompt text when blocked
          (None when allowed).
        - ``profile_status`` (str) — user's current profile status.
        - ``plan`` (str) — user's current plan/tier.
        - ``article_id`` (str | None) — article ID when article path was used.
    """
    # --- Single-article entitlement fast path (E12) ---------------------
    if article_id and _check_article_entitlement(end_user_id, article_id):
        return {
            "allowed": True,
            "reason": (
                f"User has purchased single-article access to '{article_id}' "
                f"(article entitlement fast path)."
            ),
            "access_level": access_level,
            "end_user_id": end_user_id,
            "upgrade_prompt": None,
            "profile_status": "any",
            "plan": "article_purchase",
            "article_id": article_id,
        }
    # Free content is always allowed — no lookup needed
    if access_level == "free":
        return {
            "allowed": True,
            "reason": "Free content is available to all users.",
            "access_level": access_level,
            "end_user_id": end_user_id,
            "upgrade_prompt": None,
            "profile_status": "any",
            "plan": "any",
            "article_id": None,
        }

    # --- Tier fast path: UserProfile.tier is the local authority ----------
    tier_map: dict[str, int] = {"free": 0, "premium": 1, "enterprise": 2}
    required_tier_num = tier_map.get(access_level, 0)

    profile = _load_user_profile(end_user_id)
    profile_status = "unknown"
    plan = "free"
    if profile is not None:
        plan = getattr(profile, "tier", "free") or "free"
        profile_status = getattr(profile, "status", "unknown") or "unknown"
        user_tier_num = tier_map.get(plan, 0)
        if user_tier_num >= required_tier_num:
            return {
                "allowed": True,
                "reason": (
                    f"User tier '{plan}' grants access to "
                    f"'{access_level}' content (tier fast path)."
                ),
                "access_level": access_level,
                "end_user_id": end_user_id,
                "upgrade_prompt": None,
                "profile_status": profile_status,
                "plan": plan,
                "article_id": None,
            }

    # --- Premium: requires a premium-tier profile -------------------------
    if access_level == "premium":
        return {
            "allowed": False,
            "reason": (
                f"User profile status is '{profile_status}' with tier "
                f"'{plan}'. An active premium subscription is required to "
                f"access premium content."
            ),
            "access_level": access_level,
            "end_user_id": end_user_id,
            "upgrade_prompt": (
                "🔒 This is premium content. Upgrade to a paid subscription "
                "to unlock premium digests, reports, and features. "
                "Visit your account settings to upgrade."
            ),
            "profile_status": profile_status,
            "plan": plan,
            "article_id": None,
        }

    # --- Enterprise: requires enterprise-tier plan -------------------------
    if access_level == "enterprise":
        return {
            "allowed": False,
            "reason": (
                f"User plan is '{plan}', profile status '{profile_status}'. "
                f"An enterprise subscription is required for enterprise "
                f"content."
            ),
            "access_level": access_level,
            "end_user_id": end_user_id,
            "upgrade_prompt": (
                "🔒 This is enterprise content. Contact sales to upgrade "
                "to an enterprise plan with custom data, white-labeling, "
                "and priority support."
            ),
            "profile_status": profile_status,
            "plan": plan,
            "article_id": None,
        }

    # Unknown access_level — default to blocked
    return {
        "allowed": False,
        "reason": f"Unknown access level: {access_level!r}.",
        "access_level": access_level,
        "end_user_id": end_user_id,
        "upgrade_prompt": None,
        "profile_status": profile_status,
        "plan": plan,
        "article_id": None,
    }
