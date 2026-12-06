"""Regression tests for issue #1028 — partial ``quality_gates`` config.

Before the fix, ``run_processing`` only applied the default gate template when
``quality_gates`` was completely empty.  Configuring a single gate (say G3)
therefore left every other gate unconfigured, and G4 silently dropped to
``retries=0`` (one attempt, no escalation).

The resolution is now "defaults ← global ← domain": missing gates inherit the
documented defaults while explicit user config — including an explicit
``retries: 0`` — always wins.
"""

from __future__ import annotations

from autoinfo.config import _dict_to_config, default_quality_gates
from autoinfo.process import _resolve_gate_config


def test_partial_g3_config_keeps_defaults_for_other_gates() -> None:
    """Only G3 configured → G4 still gets the default 3 retries."""
    config = _dict_to_config(
        {
            "project": {"name": "partial-gates"},
            "quality_gates": {"G3": {"retries": 1, "threshold": 55}},
        }
    )

    resolved = _resolve_gate_config(config, "medical-research")

    assert resolved["G4-SummaryFactual"].retries == 3
    assert resolved["G4-SummaryFactual"].action == "block"
    assert resolved["G0-SchemaIntegrity"].retries == 0
    # The user's G3 config is preserved untouched.
    assert resolved["G3-RelevanceScoring"].retries == 1
    assert resolved["G3-RelevanceScoring"].threshold == 55


def test_explicit_zero_retries_is_not_overridden_by_default() -> None:
    """An explicit G4 ``retries: 0`` stays 0 — explicit config wins."""
    config = _dict_to_config(
        {
            "project": {"name": "explicit-zero"},
            "quality_gates": {"G4": {"retries": 0, "action": "block"}},
        }
    )

    resolved = _resolve_gate_config(config, "medical-research")

    assert resolved["G4-SummaryFactual"].retries == 0
    # Unconfigured gates still get their defaults.
    assert resolved["G3-RelevanceScoring"].retries == 2


def test_no_quality_gates_yields_full_default_template() -> None:
    """No ``quality_gates`` block → identical to the default template."""
    config = _dict_to_config({"project": {"name": "no-gates"}})

    resolved = _resolve_gate_config(config, "medical-research")

    assert resolved == default_quality_gates()


def test_domain_override_wins_and_other_gates_keep_defaults() -> None:
    """domain > global > default, per gate."""
    config = _dict_to_config(
        {
            "project": {"name": "domain-override"},
            "quality_gates": {
                "G3": {"retries": 1, "threshold": 10},
                "G4": {"retries": 3},
            },
            "domains": [
                {
                    "name": "d1",
                    "active": True,
                    "sources": [],
                    "topics": [],
                    "quality_gates": {
                        "G3": {"threshold": 90},
                        "G5": {"retries": 2},
                    },
                }
            ],
        }
    )

    resolved = _resolve_gate_config(config, "d1")

    # Domain override wins for its own gate.
    assert resolved["G3-RelevanceScoring"].threshold == 90
    assert resolved["G5-TranslationAccuracy"].retries == 2
    # Global value survives where the domain does not override.
    assert resolved["G4-SummaryFactual"].retries == 3
    # Untouched gates keep the defaults.
    assert resolved["G7-EntityFactConsistency"].action == "flag"
    assert resolved["G0-SchemaIntegrity"].retries == 0
