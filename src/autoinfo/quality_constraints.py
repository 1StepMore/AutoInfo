"""Centralized LLM quality constraints (issue #194 spec D).

The no-fabrication / grounding discipline was previously duplicated inline
across several field prompts in ``autoinfo.output`` (digest synthesis,
report synthesis, feature_story).  Duplicated strings drift: one site gains
a hedge requirement, another keeps the old weaker wording, and the #179 /
#191 fixes can't be traced to a single source of truth.

This module is the single source of truth for the quality-constraint
language every product-synthesis prompt appends.  Field prompts reference
these constants so a constraint change lands everywhere at once.

The strings are deliberately spelled out in full — they are LLM-prompt
content, not code — and carry the issue id that introduced each constraint.
"""

from __future__ import annotations

# Issue #179: hard no-fabrication constraint — content must come ONLY from
# the entries.  Info-poor entries otherwise invite the model to invent
# teams/motives/numbers/directions (P0-3/P0-4).  Appended to digest AND
# report synthesis prompts (the two sites that previously each carried a
# private copy of this wording).
NO_FABRICATION_CONSTRAINT: str = (
    "Do NOT invent or add details that the entries do not state \u2014 no "
    "invented team members, motives, numbers, dates, product claims, or "
    "entity descriptions. Write ONLY from content present in the entries; "
    "when the entries do not state something, omit it or say 'not stated "
    "in sources.'"
)

# Issue #191: long-form narrative fields (magazine feature_story) must carry
# the SAME grounding discipline as the column sections — a narrative that
# connects and interprets the entries' STATED facts, never inferential
# assertions presented as fact.  This is the field-level complement to the
# global NO_FABRICATION_CONSTRAINT: it says what grounded long-form MAY do
# (connect, interpret, hedge) where the global constraint says what it may
# not (invent).
FEATURE_STORY_GROUNDING_CONSTRAINT: str = (
    "Ground every paragraph in the specific entries: quote concrete "
    "numbers, dates, and named companies/studies from the source material. "
    "Do NOT assert as fact anything the sources do not state \u2014 "
    "speculation about motives, plans, customer composition, or market "
    "reaction must be clearly hedged ('likely', 'suggests', 'may'), and "
    "where a detail is not in the sources, say so or omit it"
)


# Issue #200: the report synthesis must not RENAME or ABSTRACT source signals
# into new terms.  A reviewer found a financial report paraphrasing source
# signals ("low VIX, inflation shocks, and excessive AI spending") into a NEW
# term "low market breadth" that no entry states.  Every cited signal, factor,
# or reason must trace verbatim to the cited entry's summary or the References
# list.  Appended to BOTH the digest and report synthesis prompts so the
# constraint rides every product synthesis path consistently (complements
# NO_FABRICATION_CONSTRAINT, which forbids inventing details ex nihilo).
SYNTHESIS_SIGNAL_TRACEABILITY_CONSTRAINT: str = (
    "Every named signal, factor, or reason cited in the Executive Summary, "
    "Key Findings, or Recommendations must trace to the cited entry's "
    "summary or the References list. Do NOT rename or abstract source "
    "signals into new terms \u2014 e.g. never rewrite 'low VIX, inflation "
    "shocks, and excessive AI spending' as 'low market breadth'."
)

# Issue #207 (backup): report synthesis must take its cited URLs VERBATIM from
# the KB Entries list.  A financial report once re-slugged a real TechCrunch
# URL (…/launching-new-1-1b-fund/) into a fabricated "…/a16z-brings-growth-
# fund-to-8-5b-days-after-launching-a-new-1-1b-fund/" that returned HTTP 404 —
# quality_gate C5 caught it post-hoc, but the product shipped an untraceable
# URL.  This prompt-level constraint (mirroring the presentation prompt's
# existing #93 wording) is the first line of defense; the render-time URL
# whitelist sanitizer (output._sanitize_report_urls) is the deterministic
# backstop.  Appended to the report and digest synthesis prompts.
URL_VERBATIM_CONSTRAINT: str = (
    "Every (Source: URL) must be a real http(s) URL taken VERBATIM from the "
    "KB Entries list above \u2014 do not alter, re-slug, or invent the URL."
)

# Issue #210: editorial-OPENING surfaces (magazine Editor's Note, report
# Executive Summary opener, column Deep Dive opener) are written in an
# opinionated editorial voice, which invites unhedged market-direction /
# motive assertions ("the smart money is betting on…").  #191 grounded the
# feature_story field specifically; these openers need the SAME hedge
# discipline: an opinion or forward-looking claim is allowed ONLY when it is
# clearly hedged ('likely', 'suggests', 'may', 'could') or attributed to a
# stated source position — never asserted as an unhedged fact.
EDITORIAL_OPENING_HEDGE_CONSTRAINT: str = (
    "This is an editorial opener: an opinionated voice is welcome, but every "
    "market-direction, motive, or forward-looking claim must be clearly "
    "hedged ('likely', 'suggests', 'may', 'could') or attributed to a "
    "position the sources actually state. Do NOT assert an unhedged "
    "market/motive judgment as fact \u2014 if the direction is not stated in "
    "the entries, say so or omit it."
)

# Issue #445: the no-fabrication constraints above forbid inventing details but
# never name the failure mode the AC5 review actually found \u2014 the synthesis
# INTRODUCING AN ENTITY the entries never mention (a review found a chip that
# no source described, asserted in two mutually inconsistent ways across one
# product).  This constraint states the rule in the model's own vocabulary:
# every organisation, product, person and place it names must already be
# present in a supplied entry, and a sentence that cannot be sourced that way
# must be deleted rather than reworded.  The deterministic backstop is
# ``autoinfo.grounding`` (``_ground_synthesis_citations``); a prompt-only fix
# left the defect reachable, so both ride together.
SYNTHESIS_ENTITY_GROUNDING_CONSTRAINT: str = (
    "Every organisation, product, person, place or named work you mention "
    "must already appear in one of the supplied entries \u2014 in its Title, "
    "Summary, Tags or Content. If you cannot point to the entry that names "
    "it, DELETE the sentence; do not reword it into a hedged version. If a "
    "sentence cites (Source: URL), that entry's own text must be what the "
    "sentence is about \u2014 never attach a claim to an unrelated source."
)

# Issue #1226: the Executive Summary and the Key Findings are produced in ONE
# synthesis pass from the same entries, and a source that reports the SAME
# result under BOTH an adjusted and an unadjusted analysis can be conflated
# across the two fields.  Observed: the Executive Summary said ethnicity was
# associated with "live birth and pregnancy loss \u2014 even after adjustment
# for age, BMI and AMH" while Key Takeaway #1 correctly placed the pregnancy-
# loss difference "in unadjusted analysis".  The fields are never cross-checked,
# so the summary silently upgraded an unadjusted finding to an adjusted one.
# This constraint pins the rule; the deterministic backstop is
# ``autoinfo.output._reconcile_adjustment_claims``.
SYNTHESIS_ADJUSTMENT_DISAMBIGUATION_CONSTRAINT: str = (
    "When a source reports a result under a specific analysis qualifier \u2014 "
    "adjusted for covariates, or unadjusted \u2014 keep that qualifier attached "
    "to that result in EVERY field (Executive Summary AND Key Findings). Never "
    "describe an unadjusted result as adjusted, or the reverse. If a finding is "
    "reported both ways, state each result separately with its own qualifier."
)

# Issue #1248: the entity-grounding rule forbids INVENTING an entity the entries
# never name, but the observed defect was a NAME SUBSTITUTION — one entity's name
# attached to another's role, or two entities merged into one.  Observed in a
# Portuguese digest: "após ter sido submetido a uma cirurgia de urgência no CGD"
# (CGD is a bank, the source's surgery and the source's CGD cyberattack were
# conflated) and "Prime Minister Passos Coelho (Seguro)" (the source names only
# "Seguro").  This pins the rule the model's vocabulary: keep every name with
# the role and organisation the source states, never merge two entities into one
# and never rewrite a name.  The deterministic backstop is
# ``autoinfo.grounding.strip_conflicting_entity_aliases`` (wired into the
# extraction path and the digest entry-summary render).
SYNTHESIS_ENTITY_ATTRIBUTION_CONSTRAINT: str = (
    "Keep every person, role and organisation attached exactly as the entries "
    "state them. Never merge two entities into one and never rewrite a name: do "
    "not write 'Person A (Person B)', substitute a surname or office for the one "
    "the entries give, or attach an event or claim to an organisation of a "
    "different type (a bank is not a hospital, a minister is not a president). "
    "If an entry names a person only by surname, do not add a different given "
    "name; if two entities are both mentioned, keep their actions separate."
)

# Issue #1330: the digest/report synthesis emits trends, recommendations and
# key findings as bullet items, and the model kept returning list FRAGMENTS —
# lowercase starts and no terminal punctuation (observed in the p01 digest:
# eleven bullets such as "acredita ter abatido um míssil…" / "Ameaças crescentes
# de cibersegurança…").  The deterministic backstop is
# ``autoinfo.output.text_repairs.repair_fragment_sentences``; this constraint is
# the generation-side first line of defence.
SYNTHESIS_COMPLETE_SENTENCE_CONSTRAINT: str = (
    "Every trend, recommendation and key-finding bullet MUST be a complete "
    "sentence (capital start + terminal punctuation), never a bare phrase, "
    "label or truncated clause."
)

# Issue #1239: the premium briefing's Actions carried deadlines that had ALREADY
# passed at generation time ("by 2026-Q1" / "by 2026-03-31" / "by 2026-06-30" in
# a product generated 2026-12-27).  The synthesis is given no "today", so it
# writes absolute dates relative to a stale frame.  This constraint pins the
# rule; the deterministic backstop is
# ``autoinfo.output._flag_overdue_deadlines``.
SYNTHESIS_DEADLINE_FRESHNESS_CONSTRAINT: str = (
    "The product's generation date is today. Every deadline, target date, "
    "quarter or timeframe in Actions or Recommendations must fall AFTER today "
    "\u2014 never write a date, quarter or year that has already passed. When "
    "the entries state no date, express the timeframe relative to today "
    "('within 30 days', 'by next quarter') rather than an absolute past date."
)
