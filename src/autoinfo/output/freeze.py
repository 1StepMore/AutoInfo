"""B3 freeze manifest for the output products (issue #1184).

Phase B3 decided to freeze template generation instead of removing it:

- Template generation is frozen: no new output types, styles, or templates.
- Render/packaging is kept: that is the part that must survive.
- The L2 migration comparison did not pass (``NO-GO``), so no code is removed.

This module is a plain, read-only manifest used by tests and by the next L2
comparison. It changes no behavior.
"""

from __future__ import annotations

FROZEN_TEMPLATE_GENERATION: dict[str, str] = {
    "__init__.py": (
        "generation orchestration: generate_digest/generate_report/"
        "generate_tutorial/generate_presentation/localize_content/simplify_text"
    ),
    "report.py": "report product synthesis (template context + LLM)",
    "tutorial.py": "tutorial product generation",
    "presentation.py": "presentation product generation",
    "localize.py": "product localization (post-translation of generated products)",
    "seo.py": "sitemap / structured-data generation for KB entries",
    "grouping.py": "theme grouping helpers used by generation",
}

KEEP_RENDER_PACKAGING: dict[str, str] = {
    "render.py": "markdown rendering",
    "templating.py": "template loading and context plumbing",
    "export.py": "product export and packaging",
    "contracts.py": "output contracts",
    "ebook.py": "ebook packaging",
    "audio.py": "audio packaging",
    "video.py": "video packaging",
    "run_report.py": "run report output",
    "entries.py": "entry views",
    "sources.py": "source views",
    "gates.py": "output gates",
    "free_tier.py": "free-tier output",
    "fault_inject.py": "fault injection for tests",
    "audience.py": "audience handling",
}

L2_COMPARISON: dict[str, object] = {
    "type": "premium-briefing",
    "source": "07-PhaseB2/h1b-strict/result.md (agent-native价值复核-20261221)",
    "prompt_arm": {"quality": "Q1-Q6 pass", "seconds": 29.37, "tokens": 6887},
    "template_arm": {
        "quality": "Q1 fail (missing references/action_required fields)",
        "seconds": 17.59,
        "tokens": 4991,
    },
    "verdict": "NO-GO",
    "reason": (
        "quality prompt>=template but net burden higher (1.67x latency, 1.38x tokens); "
        "do not shrink template code"
    ),
}

__all__ = [
    "FROZEN_TEMPLATE_GENERATION",
    "KEEP_RENDER_PACKAGING",
    "L2_COMPARISON",
]
