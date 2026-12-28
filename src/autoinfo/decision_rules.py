"""Runtime registry for subjective decision rules (D3).

Rule clauses and their tunable parameters live in
``autoinfo/data/decision_rules.yaml`` so changing a threshold or time window
does not require a Python code change.  ``AUTOINFO_DECISION_RULES_DIR`` may
point at an alternate directory for tests/experiments.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

_RULES_FILENAME = "decision_rules.yaml"

_CACHE: dict[Path, dict[str, dict[str, Any]]] = {}

_REQUIRED_PARAMS: dict[str, tuple[str, ...]] = {
    "AI-H3-1": ("fuzzy_title_threshold", "window_days"),
}


class DecisionRuleError(KeyError):
    """Raised when the decision-rule registry is missing a rule or parameter."""


def _rules_path() -> Path:
    override = os.environ.get("AUTOINFO_DECISION_RULES_DIR")
    base = Path(override) if override else Path(__file__).resolve().parent / "data"
    return (base / _RULES_FILENAME).resolve()


def _load_registry() -> dict[str, dict[str, Any]]:
    path = _rules_path()
    cached = _CACHE.get(path)
    if cached is not None:
        return cached
    if not path.is_file():
        raise DecisionRuleError(f"decision rule registry not found: {path}")
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise DecisionRuleError(f"decision rule registry is not a mapping: {path}")
    registry: dict[str, dict[str, Any]] = {}
    for rule_id, rule in raw.items():
        if not isinstance(rule_id, str) or not isinstance(rule, dict):
            raise DecisionRuleError(f"malformed decision rule entry: {rule_id!r}")
        registry[rule_id] = rule
    _CACHE[path] = registry
    return registry


def load_rule(rule_id: str) -> dict[str, Any]:
    """Return the full definition of *rule_id* from the runtime registry."""
    registry = _load_registry()
    rule = registry.get(rule_id)
    if rule is None:
        raise DecisionRuleError(f"decision rule not found: {rule_id}")
    params = rule.get("params")
    if not isinstance(params, dict) or not params:
        raise DecisionRuleError(f"decision rule missing params: {rule_id}")
    for required in _REQUIRED_PARAMS.get(rule_id, ()):
        if required not in params:
            raise DecisionRuleError(
                f"decision rule {rule_id} missing required param: {required}"
            )
    return rule


def clear_cache() -> None:
    """Drop the in-memory registry cache (used by tests/experiments)."""
    _CACHE.clear()
