"""Deterministic claim-grounding primitives for delivered products.

One concept, two consumers:

- :mod:`autoinfo.output` filters the per-product LLM synthesis so a narrative
  field cannot introduce an entity absent from the entries it was handed.  The
  #179/#191 no-fabrication discipline already rides every synthesis prompt as
  an *instruction*; this module makes the same discipline *checkable* without
  building a provenance platform: an entity that appears in the synthesis and
  in no supplied entry is a detectable condition, and it is detected here.
- :mod:`autoinfo.quality` (D2, delivery time) fails a rendered product loud
  when its own narrative names an item the rest of the body does not contain.

Precision model
---------------
Calibrated against real delivered products, and deliberately the same shape
``scripts/quality_gate.py`` uses for C6 so the dev-side and delivery-side
verdicts agree.

*Candidate classes* — two, both Title-Case:

1. **Multi-token phrase** — 1-6 consecutive Title-Case tokens
   (``OpenAI Jalapeño``, ``Nvidia Blackwell``).  Any such run is a claim.
2. **Single token, not sentence-initial** — ``Jalapeño chip`` mid-sentence is
   a claim; ``Jalapeño`` opening a sentence is not (it may be a fronted name,
   and C6 already declines single-word candidates).

Single sentence-initial capitalized words are never candidates, and neither
are tokens inside URLs or markdown links.

*Support test* — a candidate is **supported** when the corpus contains it
verbatim (case-folded) OR contains *every* one of its content tokens.  The
token test absorbs the paraphrases that matter in practice — possessives
(``Nvidia's Blackwell`` vs ``Nvidia Blackwell``), a leading article, word
reordering, a dropped middle token — so a grounded paraphrase is never
flagged.  Being permissive here is deliberate: the consumers drop sentences
and block deliveries, and a false accusation is worse than a missed one.

*Honest hedges* — sentences carrying a hedge marker are exempt.  A product
that says a detail "is not disclosed in the available sources" is CORRECT
behaviour (#179/#191) and is never treated as an ungrounded claim.

Deliberately not in scope: number-claim verification, cross-product identity
claims, and URL reachability.  Those live in ``scripts/quality_gate.py``
(C6/H1/C5/X1) and in the prompt constraints; this module covers exactly the
"entity the sources never mentioned" class.
"""

from __future__ import annotations

import re
from typing import Iterable, Mapping

#: Honest-hedge markers (#179/#191): a sentence stating that the sources do
#: NOT provide a detail is correct behaviour, never an ungrounded claim.
HONEST_HEDGE_RE = re.compile(
    r"not (?:stated|disclosed|provided|specified|mentioned|reported|available)|"
    r"not in the (?:sources?|entries?)|no .{0,20} disclosed|undisclosed|"
    r"not detailed|could not be (?:found|determined|verified)",
    re.IGNORECASE,
)

# Uppercase ranges for the scripts a product realistically cites: Latin-1
# Supplement + Latin Extended-A (accented names such as ``Jalapeño`` — an
# ASCII-only class splits it into the meaningless ``Jalape`` plus a
# non-matching ``ñ``), Cyrillic, and Greek.
_UPPER = "A-Z\u00c0-\u00de\u0100-\u017f\u0400-\u042f\u0391-\u03a9"
_WORD = r"\w&.'\u2019-"

_MULTI_ENTITY_RE = re.compile(rf"\b[{_UPPER}][{_WORD}]*(?:\s+[{_UPPER}][{_WORD}]*){{0,5}}\b")
_TITLE_TOKEN_RE = re.compile(rf"\b[{_UPPER}][{_WORD}]+\b")

# URL / markdown-link spans: their path segments are capitalized by accident
# and are never entity claims.
_URL_RE = re.compile(r"https?://\S+")
_MD_LINK_RE = re.compile(r"\[[^\]]*\]\([^)]*\)")

#: Capitalized nouns that are product chrome, calendar vocabulary, or a common
#: acronym — never entity names.  Kept in sync with ``scripts/quality_gate.py``'s
#: stoplist so the dev-side and delivery-side verdicts agree.
_GENERIC_ENTITY_STOP = frozenset(
    {
        "a",
        "an",
        "and",
        "the",
        "this",
        "that",
        "these",
        "those",
        "how",
        "what",
        "why",
        "when",
        "where",
        "which",
        "who",
        "weekly",
        "monthly",
        "daily",
        "digest",
        "report",
        "column",
        "tutorial",
        "presentation",
        "premium",
        "enterprise",
        "magazine",
        "briefing",
        "references",
        "reference",
        "source",
        "sources",
        "domain",
        "period",
        "generated",
        "total",
        "entries",
        "entry",
        "executive",
        "summary",
        "key",
        "findings",
        "recommendations",
        "implications",
        "risks",
        "action",
        "required",
        "metrics",
        "overview",
        "introduction",
        "conclusion",
        "appendix",
        "market",
        "trend",
        "trends",
        "news",
        "business",
        "analysis",
        "insight",
        "insights",
        "outlook",
        "week",
        "month",
        "year",
        "day",
        "date",
        "january",
        "february",
        "march",
        "april",
        "may",
        "june",
        "july",
        "august",
        "september",
        "october",
        "november",
        "december",
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday",
        "english",
        "chinese",
        "french",
        "german",
        "spanish",
        "hindi",
        "italian",
        "korean",
        "portuguese",
        "russian",
        "japanese",
        "ai",
        "ml",
        "llm",
        "api",
        "apis",
        "url",
        "urls",
        "http",
        "https",
        "eur",
        "usd",
        "rmb",
        "cny",
        "gdp",
        "ipo",
        "ceo",
        "cto",
        "cfo",
        "saas",
        "paas",
        "faq",
        "sms",
        "email",
        "it",
        "hr",
        "nlp",
        "note",
        "notes",
        "ecommerce",
        "industry",
        "industries",
        "technology",
        "software",
        "hardware",
        "platform",
        "product",
        "products",
        "services",
        "service",
        "businesses",
        "tools",
        "tool",
        "startups",
        "startup",
        "company",
        "companies",
        "sectors",
        "sector",
        "apps",
        "app",
        "analysts",
        "observers",
        "experts",
        "researchers",
        "founders",
        "team",
        "teams",
        "investors",
        "customers",
        "consumer",
        "consumers",
        "supplier",
        "suppliers",
        "regulator",
        "regulators",
        "officials",
        "big",
        "idea",
        "issue",
        "issues",
        "topics",
        "readers",
        "reading",
        "language",
        "languages",
        "feature",
        "story",
        "editor",
        "read",
        "choose",
        "pick",
        "slide",
        "slides",
        "article",
        "articles",
        "item",
        "items",
        "point",
        "points",
        "takeaway",
        "takeaways",
        "finding",
        "checklist",
        "matrix",
        "scope",
        "selected",
        "edition",
        "speaker",
        "cadence",
        "collection",
        "inbox",
        "coverage",
        "topic",
        "topics",
        "n/a",
        "tbd",
        "none",
        "yes",
        "no",
        "not",
        "base",
        "data",
        "quality",
        "development",
        "clinical",
        "use",
        "used",
        "remove",
        "removed",
        "presence",
        "populate",
        "artificial",
        "gene",
        "knowledge",
    }
)

#: A sentence shorter than this carries no assertion worth checking; scanning
#: it produces only noise (company suffixes, units, list fragments).
_MIN_CLAIM_SENTENCE_CHARS = 40

#: Possessive markers stripped per token before the token-containment test.
_POSSESSIVE_RE = re.compile(r"['\u2019]s$")

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?\u3002\uff01\uff1f])\s+|\n+")
_SENTENCE_END_RE = re.compile(r"[.!?\u3002\uff01\uff1f:;]\s*$")


def _content_tokens(phrase: str) -> tuple[str, ...]:
    """Return *phrase*'s case-folded content tokens, possessives stripped.

    ``"Nvidia's Blackwell"`` -> ``("nvidia", "blackwell")``.  Tokens listed in
    :data:`_GENERIC_ENTITY_STOP` and single-character tokens are dropped: they
    carry no discriminative signal and would otherwise make the containment
    test vacuous.
    """
    return tuple(
        token
        for word in phrase.split()
        if (token := _POSSESSIVE_RE.sub("", word.strip(".,;:()[]{}\"'").lower()))
        and len(token) > 1
        and token not in _GENERIC_ENTITY_STOP
    )


def _tokenize(text: str) -> frozenset[str]:
    """Case-folded token set of *text*, possessives stripped."""
    return frozenset(
        token
        for word in re.split(r"[^\w'\u2019-]+", text.lower())
        if (token := _POSSESSIVE_RE.sub("", word))
    )


def _strip_non_prose(text: str) -> str:
    """Blank out URL and markdown-link spans, preserving character offsets."""
    for pattern in (_URL_RE, _MD_LINK_RE):
        text = pattern.sub(lambda m: " " * len(m.group(0)), text)
    return text


#: A trailing run of pure markdown structure — list bullet, blockquote, or
#: bold/italic delimiters — reaching back to a line start. Title-Case after such
#: a run is sentence-initial, so it is capitalisation rather than an entity.
_MD_LEAD_NOISE_RE = re.compile(r"(?:\A|\n)[ \t>]*(?:[-*+][ \t]+|\d+[.)][ \t]+)?[*_`]*[ \t]*\Z")


def _is_sentence_initial(sentence: str, pos: int) -> bool:
    preceding = sentence[:pos].strip()
    return not preceding or bool(
        _SENTENCE_END_RE.search(preceding) or _MD_LEAD_NOISE_RE.search(preceding)
    )


def _single_token_claims(sentence: str) -> list[str]:
    """Single Title-Case tokens that are NOT sentence-initial."""
    claims: list[str] = []
    for match in _TITLE_TOKEN_RE.finditer(sentence):
        if _is_sentence_initial(sentence, match.start()):
            continue
        if match.group(0).lower() in _GENERIC_ENTITY_STOP:
            continue
        claims.append(match.group(0))
    return claims


def _entity_claims(text: str) -> list[str]:
    """Ordered, de-duplicated entity candidates in *text*.

    Multi-token Title-Case runs plus non-sentence-initial single Title-Case
    tokens (see the module docstring's candidate classes).  Candidates with no
    discriminative content token are dropped.
    """
    stripped = _strip_non_prose(text)
    seen: dict[str, None] = {}
    for match in _MULTI_ENTITY_RE.finditer(stripped):
        words = match.group(0).split()
        while words and words[0].lower() in _GENERIC_ENTITY_STOP:
            words.pop(0)
        if len(words) >= 2:
            seen.setdefault(" ".join(words), None)
    for token in _single_token_claims(stripped):
        seen.setdefault(token, None)
    return [candidate for candidate in seen if _content_tokens(candidate)]


def grounding_corpus(entries: Iterable[Mapping[str, object]]) -> str:
    """Build the grounding corpus from the supplied product entries.

    Concatenates each entry's ``title``, ``summary``, ``description``,
    ``content`` and ``tags`` — the material the synthesis was actually given
    (``description`` is the report-path reference shape's summary field).
    Callers MUST pass the entries handed to the model; a corpus built from
    anything else would make every verdict meaningless.
    """
    parts: list[str] = []
    for entry in entries:
        if not isinstance(entry, Mapping):
            continue
        for key in ("title", "summary", "description", "content", "tags"):
            value = entry.get(key)
            if isinstance(value, str) and value.strip():
                parts.append(value)
            elif isinstance(value, (list, tuple)):
                parts.extend(str(item) for item in value if str(item).strip())
    return "\n".join(parts)


def split_sentences(text: str) -> list[str]:
    """Split *text* into claim-sized sentences."""
    return [part.strip() for part in _SENTENCE_SPLIT_RE.split(text) if part.strip()]


def _is_supported(candidate: str, corpus_lower: str, corpus_tokens: frozenset[str]) -> bool:
    if candidate.lower() in corpus_lower:
        return True
    tokens = _content_tokens(candidate)
    return bool(tokens) and all(token in corpus_tokens for token in tokens)


def ungrounded_entities(text: str, corpus: str) -> list[str]:
    """Return entity candidates in *text* that *corpus* does not support.

    An empty *corpus* yields no findings: there is nothing to ground against,
    so there is no verdict to hand down (the same "no corpus, no drift" rule
    ``scripts/quality_gate.py`` C6 applies).
    """
    if not corpus.strip():
        return []
    corpus_lower = corpus.lower()
    corpus_tokens = _tokenize(corpus)
    unsupported: dict[str, None] = {}
    for sentence in split_sentences(text):
        if len(sentence) < _MIN_CLAIM_SENTENCE_CHARS:
            continue
        if HONEST_HEDGE_RE.search(sentence):
            continue
        for candidate in _entity_claims(sentence):
            if _is_supported(candidate, corpus_lower, corpus_tokens):
                continue
            unsupported.setdefault(candidate, None)
    return list(unsupported)


# ---------------------------------------------------------------------------
# Geo-entity fidelity (issue #1237)
# ---------------------------------------------------------------------------
#
# G7's prose-entity check deliberately considers only multi-token Title-Case
# runs (issue #1223): a single capitalised word is too often a sentence-initial
# name or an acronym the source spells out.  The residual is a ONE-WORD country
# substitution — a summary said "PP e Vox chegaram a um acordo político em
# Portugal" for a Spain story (the source names no country at all), and the
# sentence reached the stored summary and every product.
#
# The extraction prompt already forbids it
# (``EXTRACTION_ENTITY_FIDELITY_CONSTRAINT``: "do not place an event in a
# country the article does not name"), so this is the missing deterministic
# backstop.  A gazetteer of country / demonym surface forms maps every form to
# ONE canonical entity; grounding is therefore cross-lingual — a Portuguese
# source naming "português" grounds an English summary's "Portuguese", because
# both map to ``Portugal``.  A prose geo term whose canonical is absent from
# the source is unsupported.
#
# Coverage is deliberately bounded (the countries a general news digest
# actually names, in the en/pt/es forms the extraction prose uses, plus the
# common endonyms so a local-language source still grounds its own demonym).
# A country outside the table is simply not checked — a missed check is a
# false negative, never a wrong edit.

#: canonical country -> lower-cased surface forms (country names + demonyms,
#: English / Portuguese / Spanish, plus the common endonym).
_GEO_ENTITY_FORMS: dict[str, tuple[str, ...]] = {
    "Afghanistan": ("afghanistan", "afeg\u00e3", "afeg\u00e3"),
    "Albania": ("albania", "albanian", "alb\u00e2nia", "albanesa", "alban\u00e9s"),
    "Algeria": ("algeria", "algerian", "arg\u00e9lia", "argelino", "argelina", "argelinos"),
    "Angola": ("angola", "angolan", "angolano", "angolana", "angolanos"),
    "Argentina": ("argentina", "argentinian", "argentino", "argentinos", "argentinas"),
    "Armenia": ("armenia", "armenian", "arm\u00e9nia", "arm\u00e9nio", "armenia"),
    "Australia": ("australia", "australian", "austr\u00e1lia", "australiano", "australiana"),
    "Austria": ("austria", "austrian", "\u00e1ustria", "austríaco", "austriaca", "austriaco"),
    "Azerbaijan": ("azerbaijan", "azerbaijani", "azerbaij\u00e3o", "azerbaijana"),
    "Bangladesh": ("bangladesh", "bangladeshi", "banglad\u00e9s", "bangladesa"),
    "Belarus": ("belarus", "belarusian", "bielorr\u00fasssia", "belarusso", "bielorrusso"),
    "Belgium": ("belgium", "belgian", "b\u00e9lgica", "belga", "belgas"),
    "Bolivia": ("bolivia", "bolivian", "bol\u00edvia", "boliviano", "boliviana"),
    "Bosnia": ("bosnia", "bosnian", "b\u00f3snia", "b\u00f3snio", "bosnio", "bosniana"),
    "Botswana": ("botswana", "botswanan", "botsuana"),
    "Brazil": (
        "brazil",
        "brazilian",
        "brasil",
        "brasileiro",
        "brasileira",
        "brasileiros",
        "brasileiras",
    ),
    "Bulgaria": ("bulgaria", "bulgarian", "bulg\u00e1ria", "b\u00falgaro", "b\u00falgar"),
    "Cambodia": ("cambodia", "cambodian", "camboja", "cambojano", "cambojana"),
    "Cameroon": ("cameroon", "cameroonian", "camar\u00f5es", "camaroneso"),
    "Canada": ("canada", "canadian", "canad\u00e1", "canadense", "canadenses"),
    "Chile": ("chile", "chilean", "chileno", "chilena", "chilenos", "chilenas"),
    "China": ("china", "chinese", "chin\u00eas", "chinesa", "chineses", "chinesas"),
    "Colombia": ("colombia", "colombian", "col\u00f4mbia", "colombiano", "colombiana"),
    "Costa Rica": ("costa rica", "costa-rican", "costa-riquenho", "costa-riquenha"),
    "Croatia": ("croatia", "croatian", "cro\u00e1cia", "croata", "croatas"),
    "Cuba": ("cuba", "cuban", "cubano", "cubana", "cubanos", "cubanas"),
    "Cyprus": ("cyprus", "cypriot", "chipre", "cipriota", "cipriotas"),
    "Czechia": (
        "czechia",
        "czech",
        "czech republic",
        "ch\u00e9cia",
        "checa",
        "checo",
        "tcheca",
        "tcheco",
    ),
    "Denmark": ("denmark", "danish", "dinamarca", "dinamarqu\u00eas", "dinamarquesa"),
    "Ecuador": ("ecuador", "ecuadorian", "equador", "equatoriano", "equatoriana"),
    "Egypt": ("egypt", "egyptian", "egito", "eg\u00edpcio", "eg\u00edpcia", "egipcio", "egipcia"),
    "El Salvador": ("el salvador", "salvadoran", "salvadorenho", "salvadorenha"),
    "Estonia": ("estonia", "estonian", "est\u00f3nia", "estoniano", "estoniana"),
    "Ethiopia": ("ethiopia", "ethiopian", "eti\u00f3pia", "et\u00edope", "et\u00edopes"),
    "Finland": ("finland", "finnish", "finl\u00e2ndia", "finland\u00eas", "finlandesa"),
    "France": (
        "france",
        "french",
        "fran\u00e7a",
        "franc\u00eas",
        "francesa",
        "franceses",
        "francesas",
        "fran\u00e7ais",
    ),
    "Georgia": ("georgia", "georgian", "ge\u00f3rgia", "georgiano", "georgiana"),
    "Germany": (
        "germany",
        "german",
        "deutschland",
        "alemanha",
        "alem\u00e3o",
        "alem\u00e3",
        "alem\u00e3es",
        "alemanya",
        "alem\u00e0",
        "alemany",
    ),
    "Ghana": ("ghana", "ghanaian", "gan\u00eaa", "ganense"),
    "Greece": (
        "greece",
        "greek",
        "gr\u00e9cia",
        "grego",
        "grega",
        "gregos",
        "gregas",
        "grecia",
        "griego",
        "griega",
    ),
    "Guatemala": ("guatemala", "guatemalan", "guatemalteco", "guatemalteca"),
    "Haiti": ("haiti", "haitian", "haitiano", "haitiana"),
    "Honduras": ("honduras", "honduran", "hondurenho", "hondurenha"),
    "Hungary": ("hungary", "hungarian", "hungria", "h\u00fangaro", "h\u00fangara"),
    "Iceland": ("iceland", "icelandic", "isl\u00e2ndia", "island\u00eas", "islandesa"),
    "India": ("india", "indian", "\u00edndia", "indiano", "indiana", "indios", "ind\u00edas"),
    "Indonesia": ("indonesia", "indonesian", "indon\u00e9sia", "indon\u00e9sio", "indon\u00e9sia"),
    "Iran": ("iran", "iranian", "ir\u00e3", "iraniano", "iraniana", "persa"),
    "Iraq": ("iraq", "iraqi", "iraque", "iraquiano", "iraquiana"),
    "Ireland": ("ireland", "irish", "irlanda", "irland\u00eas", "irlandesa"),
    "Israel": ("israel", "israeli", "israelense", "israelenses", "israelita", "israelitas"),
    "Italy": ("italy", "italian", "italia", "italiano", "italiana", "italianos", "italianas"),
    "Ivory Coast": ("ivory coast", "c\u00f4te d'ivoire", "cote d'ivoire", "marfim"),
    "Jamaica": ("jamaica", "jamaican", "jamaicano", "jamaicana"),
    "Japan": (
        "japan",
        "japanese",
        "jap\u00e3o",
        "japon\u00eas",
        "japonesa",
        "japoneses",
        "japonesas",
    ),
    "Jordan": ("jordan", "jordanian", "jord\u00e2nia", "jordaniano", "jordaniana"),
    "Kazakhstan": ("kazakhstan", "kazakh", "cazaquist\u00e3o", "cazaque"),
    "Kenya": ("kenya", "kenyan", "qu\u00e9nia", "queniano", "queniana", "quenianos"),
    "Kuwait": ("kuwait", "kuwaiti", "cuveite", "kuwaitiano"),
    "Laos": ("laos", "lao", "laotiano", "laotiana"),
    "Latvia": ("latvia", "latvian", "let\u00f3nia", "let\u00e3o", "let\u00e3", "let\u00f5es"),
    "Lebanon": ("lebanon", "lebanese", "l\u00edbano", "liban\u00eas", "libanesa"),
    "Libya": ("libya", "libyan", "l\u00edbia", "l\u00edbio", "l\u00edbia"),
    "Lithuania": ("lithuania", "lithuanian", "litu\u00e2nia", "lituano", "lituana"),
    "Luxembourg": ("luxembourg", "luxembourgish", "luxemburgo", "luxemburgu\u00eas"),
    "Madagascar": ("madagascar", "malagasy", "malgaxe", "malgaxes"),
    "Malaysia": ("malaysia", "malaysian", "mal\u00e1sia", "malaio", "malaia", "malaios"),
    "Mali": ("mali", "malian", "maliense", "malienses"),
    "Malta": ("malta", "maltese", "malt\u00eas", "maltesa"),
    "Mauritania": ("mauritania", "mauritanian", "maurit\u00e2nia", "mauritano", "mauritana"),
    "Mexico": ("mexico", "mexican", "méxico", "mexicano", "mexicana", "mexicanos", "mexicanas"),
    "Moldova": ("moldova", "moldovan", "mold\u00e1via", "moldavo", "moldava"),
    "Mongolia": ("mongolia", "mongolian", "mong\u00f3lia", "mongol", "mong\u00f3is"),
    "Montenegro": ("montenegro", "montenegrin", "montenegrino", "montenegrina"),
    "Morocco": ("morocco", "moroccan", "marrocos", "marroquino", "marroquina", "marroquinos"),
    "Mozambique": (
        "mozambique",
        "mozambican",
        "mo\u00e7ambique",
        "mo\u00e7ambicano",
        "mo\u00e7ambicana",
    ),
    "Myanmar": ("myanmar", "burma", "myanmarian", "birmania", "birman\u00eas", "mianmar"),
    "Namibia": ("namibia", "namibian", "nam\u00edbia", "namibiano", "namibiana"),
    "Nepal": ("nepal", "nepali", "nepal\u00eas", "nepalesa"),
    "Netherlands": (
        "netherlands",
        "dutch",
        "holanda",
        "holand\u00eas",
        "holandesa",
        "pa\u00edses baixos",
        "paises baixos",
        "neerland\u00eas",
        "pa\u00eds basco",
    ),
    "New Zealand": ("new zealand", "zealand", "neozeland\u00eas", "neozelandesa", "novoxelandez"),
    "Nicaragua": ("nicaragua", "nicaraguan", "nicaraguano", "nicarag\u00fcense", "nicaraguense"),
    "Niger": ("niger", "nigerien", "n\u00edger", "nigerino", "nigerina"),
    "Nigeria": ("nigeria", "nigerian", "nig\u00e9ria", "nigeriano", "nigeriana", "nigerianos"),
    "North Korea": ("north korea", "coreia do norte", "norcoreano", "norcoreana"),
    "North Macedonia": (
        "north macedonia",
        "maced\u00f4nia do norte",
        "maced\u00f4nio",
        "maced\u00f4nia",
        "macedonio",
    ),
    "Norway": ("norway", "norwegian", "noruega", "noruegu\u00eas", "norueguesa", "noruegueses"),
    "Oman": ("oman", "omani", "om\u00e3", "omanense"),
    "Pakistan": ("pakistan", "pakistani", "paquistan\u00e9s", "paquistanesa", "paquistan\u00eas"),
    "Palestine": (
        "palestine",
        "palestinian",
        "palestina",
        "palestino",
        "palestina",
        "palestinos",
        "palestinas",
    ),
    "Panama": ("panama", "panamanian", "panamenho", "panamenha"),
    "Paraguay": ("paraguay", "paraguayan", "paraguaio", "paraguaia", "paraguaios"),
    "Peru": ("peru", "peruvian", "peruano", "peruana", "peruanos", "peruanas"),
    "Philippines": ("philippines", "filipino", "filipina", "filipinas", "filipinos", "filipinas"),
    "Poland": (
        "poland",
        "polish",
        "pol\u00f4nia",
        "polon\u00eas",
        "polonesa",
        "poloneses",
        "polacos",
        "polaco",
        "polaca",
    ),
    "Portugal": (
        "portugal",
        "portuguese",
        "portugu\u00eas",
        "portuguesa",
        "portugueses",
        "portuguesas",
        "luso",
        "lusa",
    ),
    "Qatar": ("qatar", "qatari", "catar", "catarense", "catarenses"),
    "Romania": ("romania", "romanian", "rom\u00e9nia", "romeno", "romena", "romenos"),
    "Russia": ("russia", "russian", "r\u00fassia", "russo", "russa", "russos", "russas"),
    "Rwanda": ("rwanda", "rwandan", "ruand\u00eas", "ruandesa", "ruanda"),
    "Saudi Arabia": ("saudi arabia", "saudi", "arabia saudita", "saudita", "sauditas", "saudita"),
    "Senegal": ("senegal", "senegalese", "senegal\u00eas", "senegalesa"),
    "Serbia": (
        "serbia",
        "serbian",
        "s\u00e9rvia",
        "s\u00e9rvio",
        "s\u00e9rvia",
        "servio",
        "servia",
    ),
    "Singapore": ("singapore", "singaporean", "singapura", "singapurano", "singapurense"),
    "Slovakia": ("slovakia", "slovak", "eslov\u00e1quia", "eslovaco", "eslovaca"),
    "Slovenia": ("slovenia", "slovenian", "eslov\u00e9nia", "esloveno", "eslovena"),
    "Somalia": ("somalia", "somali", "som\u00e1lia", "somali", "somalianos"),
    "South Africa": (
        "south africa",
        "\u00e1frica do sul",
        "sul-africano",
        "sul-africana",
        "sul-africanos",
        "sul-africanas",
    ),
    "South Korea": (
        "south korea",
        "coreia do sul",
        "sul-coreano",
        "sul-coreana",
        "sul-coreanos",
        "sul-coreanas",
    ),
    "Spain": (
        "spain",
        "spanish",
        "espa\u00f1a",
        "espanha",
        "espanhol",
        "espanhola",
        "espanh\u00f3is",
        "espanholas",
        "espa\u00f1ol",
        "espa\u00f1ola",
        "espa\u00f1oles",
        "hispano",
        "hispano",
    ),
    "Sri Lanka": ("sri lanka", "ceilan\u00eas", "srilank\u00eas"),
    "Sudan": ("sudan", "sudanese", "sud\u00e3o", "sudan\u00eas", "sudanesa", "sudaneses"),
    "Sweden": ("sweden", "swedish", "su\u00e9cia", "sueco", "sueca", "suecos", "suecas"),
    "Switzerland": (
        "switzerland",
        "swiss",
        "su\u00ed\u00e7a",
        "su\u00ed\u00e7o",
        "su\u00ed\u00e7a",
        "helv\u00e9tico",
        "helv\u00e9tica",
    ),
    "Syria": ("syria", "syrian", "s\u00edria", "s\u00edrio", "s\u00edria", "sirio", "siria"),
    "Taiwan": ("taiwan", "taiwanese", "taiwan\u00eas", "taiwan\u00e9s"),
    "Tanzania": ("tanzania", "tanzanian", "tanz\u00e2nia", "tanzaniano", "tanzaniana"),
    "Thailand": (
        "thailand",
        "thai",
        "tail\u00e2ndia",
        "tailand\u00eas",
        "tailandesa",
        "tailandeses",
    ),
    "Tunisia": ("tunisia", "tunisian", "tun\u00edsia", "tun\u00edsio", "t\u00fanis", "tunisino"),
    "Turkey": (
        "turkey",
        "turkish",
        "t\u00fcrkiye",
        "turquia",
        "turco",
        "turca",
        "turcos",
        "turcas",
    ),
    "Uganda": ("uganda", "ugandan", "ugand\u00eaa", "ugandense"),
    "Ukraine": (
        "ukraine",
        "ukrainian",
        "ucr\u00e2nia",
        "ucraniano",
        "ucraniana",
        "ucranianos",
        "ucranianas",
    ),
    "United Arab Emirates": (
        "united arab emirates",
        "uae",
        "emirados \u00e1rabes",
        "emirados-arabes",
        "emiradense",
    ),
    "United Kingdom": (
        "united kingdom",
        "uk",
        "britain",
        "british",
        "reino unido",
        "brit\u00e2nico",
        "brit\u00e2nica",
        "brit\u00e2nicos",
        "brit\u00e2nicas",
        "ingl\u00eas",
        "inglesa",
        "ingleses",
        "britanico",
    ),
    "United States": (
        "united states",
        "estados unidos",
        "eua",
        "american",
        "americano",
        "americana",
        "americanos",
        "americanas",
        "norte-americano",
        "norte-americana",
        "estadunidense",
        "estadunidenses",
    ),
    "Uruguay": ("uruguay", "uruguayan", "uruguaio", "uruguaia", "uruguaios"),
    "Uzbekistan": ("uzbekistan", "uzbek", "uzbequist\u00e3o", "uzbeque"),
    "Venezuela": ("venezuela", "venezuelan", "venezuelano", "venezuelana", "venezuelanos"),
    "Vietnam": ("vietnam", "vietnamese", "vietnamita", "vietnamitas", "vietn\u00e2m", "vietnamita"),
    "Yemen": ("yemen", "yemeni", "i\u00e9men", "iemenita", "iem\u00ean"),
    "Zambia": ("zambia", "zambian", "z\u00e2mbia", "zambiano", "zambiana"),
    "Zimbabwe": ("zimbabwe", "zimbabwean", "zimb\u00e1bue", "zimbabuense"),
}

_GEO_FORM_TO_CANONICAL: dict[str, str] = {
    form: canonical for canonical, forms in _GEO_ENTITY_FORMS.items() for form in forms
}

#: Every gazetteer surface form, longest-first so "costa rica" wins over
#: "rica" (there is no "rica" form, but "south korea" must win over "korea").
_GEO_FORM_RE = re.compile(
    r"(?<!\w)(?P<form>"
    + "|".join(re.escape(form) for form in sorted(_GEO_FORM_TO_CANONICAL, key=len, reverse=True))
    + r")(?!\w)",
    re.IGNORECASE,
)

#: Prepositions dropped together with an unsupported geo term, so
#: "em Portugal" / "in Portugal" / "de Portugal" never leave a dangling
#: preposition behind.  Kept small and closed: a wrong extension would edit
#: the sentence rather than the claim.
_GEO_PREPOSITIONS: frozenset[str] = frozenset(
    {
        # English
        "in",
        "of",
        "from",
        "to",
        "at",
        "on",
        "for",
        "by",
        "with",
        "into",
        "over",
        "across",
        "about",
        "toward",
        "towards",
        # Portuguese
        "em",
        "de",
        "do",
        "da",
        "dos",
        "das",
        "no",
        "na",
        "nos",
        "nas",
        "a",
        "ao",
        "à",
        "para",
        "por",
        "com",
        "sobre",
        "at\u00e9",
        # Spanish
        "en",
        "del",
        "el",
        "la",
        "los",
        "las",
        "hacia",
        "desde",
        "sobre",
    }
)

_GEO_LEADING_CONJUNCTION_RE = re.compile(r"^(?:and|e|y|und|et)\s+", re.IGNORECASE)


def geo_entities(text: str) -> list[str]:
    """Canonical country entities named in *text* (en/pt/es gazetteer)."""
    seen: dict[str, None] = {}
    for match in _GEO_FORM_RE.finditer(text):
        canonical = _GEO_FORM_TO_CANONICAL.get(match.group("form").lower())
        if canonical:
            seen.setdefault(canonical, None)
    return list(seen)


def ungrounded_geo_entities(text: str, corpus: str) -> list[str]:
    """Country/demonym claims in *text* that *corpus* does not name (#1237).

    Grounding is cross-lingual (every surface form maps to one canonical), so
    a Portuguese source naming "português" grounds an English summary's
    "Portuguese".  An empty *corpus* yields no findings, exactly like
    :func:`ungrounded_entities`.
    """
    if not corpus.strip():
        return []
    grounded = set(geo_entities(corpus))
    return [canonical for canonical in geo_entities(text) if canonical not in grounded]


def _strip_geo_forms(sentence: str, ungrounded: set[str]) -> tuple[str, list[str]]:
    """Remove *ungrounded* geo forms (and an adjacent preposition) from one sentence."""
    matches = [
        match
        for match in _GEO_FORM_RE.finditer(sentence)
        if _GEO_FORM_TO_CANONICAL.get(match.group("form").lower()) in ungrounded
    ]
    if not matches:
        return sentence, []
    removed: list[str] = []
    for match in reversed(matches):
        start, end = match.start(), match.end()
        removed.append(match.group("form"))
        preceding = re.search(r"(\w[\w\u00c0-\u024f]*)\s+\Z", sentence[:start])
        if preceding and preceding.group(1).lower() in _GEO_PREPOSITIONS:
            start = preceding.start(1)
        sentence = sentence[:start] + sentence[end:]
    sentence = re.sub(r"\s{2,}", " ", sentence)
    sentence = re.sub(r"\s+([,.;:!?])", r"\1", sentence)
    sentence = re.sub(r"([,.;:!?])(?:\s*,\s*)", r"\1 ", sentence)
    sentence = sentence.strip()
    if start == 0:  # a leading geo term left a leading conjunction / comma
        sentence = _GEO_LEADING_CONJUNCTION_RE.sub("", sentence).lstrip(" ,;:")
    return sentence, removed


def strip_ungrounded_geo_claims(text: str, corpus: str) -> tuple[str, list[str]]:
    """Drop geo terms from *text* that *corpus* does not name (#1237).

    The extraction prompt forbids naming a place the article does not
    (``EXTRACTION_ENTITY_FIDELITY_CONSTRAINT``) and G7 now flags the residual,
    but a flag does not remove the text — a one-word country substitution
    reached the stored summary and every product.  This is the deterministic
    backstop: the offending term (and an adjacent preposition) is removed,
    never rewritten into a new claim.

    Returns ``(repaired_text, removed_forms)``.  *text* is returned unchanged
    when *corpus* is empty (nothing to ground against) or when every geo term
    is grounded.
    """
    if not text.strip() or not corpus.strip():
        return text, []
    ungrounded = set(ungrounded_geo_entities(text, corpus))
    if not ungrounded:
        return text, []
    removed: list[str] = []
    kept: list[str] = []
    for sentence in split_sentences(text):
        stripped, sentence_removed = _strip_geo_forms(sentence, ungrounded)
        removed.extend(sentence_removed)
        if stripped.strip(" ,;:.\u2014-"):
            kept.append(stripped.strip())
    if not kept:
        # Never empty a summary to remove one word: fall back to the original
        # text and let the caller's gate flag it instead of shipping a blank.
        return text, []
    return " ".join(kept), removed


# ---------------------------------------------------------------------------
# Entity-name attribution fidelity (issue #1248)
# ---------------------------------------------------------------------------
#
# The extraction prompt (``EXTRACTION_ENTITY_FIDELITY_CONSTRAINT``) forbids
# adding/substituting a name the source never states, but the observed defect
# attached a DIFFERENT person's name to the one the source names:
# "if Prime Minister Passos Coelho (Seguro) promulgates the national budget"
# for a source that names only "Seguro".  The substitution survived because the
# fabricated surname ("Passos Coelho") is a Title-Case run the G7 prose check
# only flags (never repairs), and the parenthetical alias reading made the
# sentence look plausible.
#
# The signal is structural: an alias pair ``NameA (NameB)`` where the two names
# are DIFFERENT entities and exactly one of them is grounded in the source is a
# substitution, not an expansion.  A real expansion ("Biop-C (a chromatin
# assay)", "MEmEBG (Multitask Embedding for …)") is either grounded on both
# sides or has a multi-token parenthetical, so it never matches.  Deterministic,
# no LLM.

#: ``NameA (NameB)`` — outer = 2+ Title-Case tokens, inner = ONE Title-Case
#: token.  A multi-token parenthetical (a real expansion) never matches.
_ALIAS_PAIR_RE = re.compile(
    rf"\b([{_UPPER}][{_WORD}]*(?:\s+[{_UPPER}][{_WORD}]*)+)"
    rf"\s*\(\s*([{_UPPER}][{_WORD}]*)\s*\)"
)


def conflicting_entity_aliases(text: str, corpus: str) -> list[tuple[str, str]]:
    """``(outer, inner)`` alias pairs naming two different entities (#1248).

    A pair is a conflict when exactly one side is grounded in *corpus*: the
    ungrounded name is the substitution and the grounded one is what the source
    actually names.  An empty *corpus* yields no findings (nothing to ground
    against), and a pair where both sides are grounded (a real expansion or a
    genuine two-name reference) is left alone.
    """
    if not corpus.strip():
        return []
    corpus_lower = corpus.lower()
    corpus_tokens = _tokenize(corpus)
    found: list[tuple[str, str]] = []
    for match in _ALIAS_PAIR_RE.finditer(text):
        outer = match.group(1).strip()
        inner = match.group(2).strip()
        if not inner or inner.lower() in outer.lower():
            continue  # an abbreviation whose expansion repeats a token
        letters = "".join(ch for ch in inner if ch.isalpha())
        if letters and letters.isupper() and len(letters) <= 6:
            continue  # acronym, not a name
        outer_supported = _is_supported(outer, corpus_lower, corpus_tokens)
        inner_supported = _is_supported(inner, corpus_lower, corpus_tokens)
        if outer_supported == inner_supported:
            continue  # both grounded (expansion) or neither (no verdict)
        found.append((outer, inner))
    return found


def strip_conflicting_entity_aliases(
    text: str, corpus: str
) -> tuple[str, list[str]]:
    """Resolve ``NameA (NameB)`` alias pairs to the grounded name (#1248).

    When the outer multi-token name is ungrounded and the inner parenthetical
    is grounded, the fabricated outer name is removed and the grounded name
    kept (``Prime Minister Passos Coelho (Seguro)`` → ``Seguro``); the reverse
    pair drops the spurious parenthetical.  Never rewrites a name into a new
    one, and never empties a sentence.  Returns ``(repaired_text, removed)``
    where *removed* lists the discarded name forms.  *text* is returned
    unchanged when *corpus* is empty or no pair is a substitution.
    """
    if not text.strip() or not corpus.strip():
        return text, []
    pairs = conflicting_entity_aliases(text, corpus)
    if not pairs:
        return text, []
    removed: list[str] = []
    out = text
    for outer, inner in pairs:
        pattern = re.compile(
            re.escape(outer) + r"\s*\(\s*" + re.escape(inner) + r"\s*\)"
        )
        corpus_lower = corpus.lower()
        corpus_tokens = _tokenize(corpus)
        outer_supported = _is_supported(outer, corpus_lower, corpus_tokens)
        inner_supported = _is_supported(inner, corpus_lower, corpus_tokens)
        if inner_supported and not outer_supported:
            out = pattern.sub(inner, out)
            removed.append(outer)
        elif outer_supported and not inner_supported:
            out = pattern.sub(outer, out)
            removed.append(inner)
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"\s+([,.;:!?])", r"\1", out)
    out = re.sub(r"\(\s*\)", "", out)
    return out.strip(), removed


# ---------------------------------------------------------------------------
# Blind-4 residual fidelity repairs (issue #1255)
# ---------------------------------------------------------------------------
#
# Four deterministic residuals survived the #1237/#1248 layers:
#
# * a medical event attached to a non-medical organisation ("cirurgia de
#   urgência no CGD" — CGD is a bank, known from the ledger/title context);
# * a hedged acronym expansion ("AR (Autoridade da Regulação or Assembly of
#   the Republic)") where the product should name the one canonical body;
# * a fabricated given name attached to a grounded surname ("Ricardo Seguro"
#   vs the source's "António José Seguro");
# * a title truncated mid-word ("... controlo do te...") where the source URL
#   slug preserves the complete title.

#: Known organisations whose type is fixed by the public record.  The table is
#: deliberately tiny: it exists so a known organisation's type can be checked
#: deterministically (the CGD bank vs hospital confusion), never to guess.
_KNOWN_ORG_TYPES: dict[str, str] = {
    "cgd": "financial",
    "caixa geral de depósitos": "financial",
    "caixa geral de depositos": "financial",
    "millennium bcp": "financial",
    "novo banco": "financial",
    "bpi": "financial",
    "banco de portugal": "financial",
    "edp": "utility",
    "galp": "energy",
    "tap": "airline",
    "ctt": "postal",
}

_KNOWN_ORG_FORM_RE = re.compile(
    r"(?<!\w)(?P<org>"
    + "|".join(re.escape(form) for form in sorted(_KNOWN_ORG_TYPES, key=len, reverse=True))
    + r")(?!\w)",
    re.IGNORECASE,
)

#: Event vocabulary that cannot plausibly happen at a financial / utility /
#: airline / postal organisation.  Kept narrow and bilingual (pt/en) so only a
#: clear categorical mismatch fires.
_MEDICAL_EVENT_RE = re.compile(
    r"\b(?:cirurgi\w*|surgery|surgical|operat\w*|hospital\w*|internad\w*|"
    r"internment|transplant\w*|diagnos\w*|treatment|tratamento|"
    r"consult\w*|urg[êe]ncia\w*|emergency(?:\s+(?:department|room|care))?|"
    r"enfermaria\w*|ward|clínic\w*|clinic\w*|m[ée]dic\w*|medical|"
    r"doente\w*|patient\w*)\b",
    re.IGNORECASE,
)

_ORG_PREPOSITION_RE = re.compile(
    r"(?:\b(?:no|na|nos|nas|em|de|do|da|dos|das|ao|à|aos|às|"
    r"at|in|on|from|of|by|to)\s+)?\Z",
    re.IGNORECASE,
)


def strip_misattributed_org_events(
    text: str,
    title: str = "",
    corpus: str = "",
) -> tuple[str, list[str]]:
    """Remove a medical event's attachment to a known non-medical organisation.

    ``cirurgia de urgência no CGD`` → ``cirurgia de urgência``: CGD is a bank
    in :data:`_KNOWN_ORG_TYPES`, so a surgery cannot have happened there.  The
    organisation (and its governing preposition) is removed; the rest of the
    sentence is preserved.  *title* / *corpus* are accepted so callers can pass
    the article's context; a known org's type never needs a model verdict.
    """
    if not text.strip():
        return text, []
    removed: list[str] = []
    kept_sentences: list[str] = []
    for sentence in split_sentences(text):
        if not _MEDICAL_EVENT_RE.search(sentence):
            kept_sentences.append(sentence)
            continue
        mentions = list(_KNOWN_ORG_FORM_RE.finditer(sentence))
        if not mentions:
            kept_sentences.append(sentence)
            continue
        out = sentence
        for match in reversed(mentions):
            org = match.group("org")
            org_type = _KNOWN_ORG_TYPES.get(org.lower())
            if org_type is None or org_type == "medical":
                continue
            # The medical event must precede the org mention in the sentence
            # (``cirurgia ... no CGD``); an attack on CGD elsewhere stays.
            before = sentence[: match.start()]
            if not _MEDICAL_EVENT_RE.search(before):
                continue
            prefix = before
            prep = _ORG_PREPOSITION_RE.search(prefix)
            start = prep.start() if prep else match.start()
            out = out[:start] + out[match.end() :]
            removed.append(org)
        out = re.sub(r"\s{2,}", " ", out)
        out = re.sub(r"\s+([,.;:!?])", r"\1", out)
        out = re.sub(r"([,.;:!?])(?:\s*,\s*)", r"\1 ", out)
        out = out.strip(" ,;:")
        if out:
            kept_sentences.append(out)
        elif sentence not in kept_sentences and not mentions:
            kept_sentences.append(sentence)
    if not removed:
        return text, []
    rebuilt = " ".join(kept_sentences).strip()
    if rebuilt.strip(" ,;:.\u2014-"):
        return rebuilt, removed
    return text, []


#: Canonical expansions for acronyms whose meaning is fixed in context.  When
#: a product writes ``AR (Guess A or Guess B)`` the hedged guess is replaced by
#: the canonical expansion (or dropped, leaving the acronym, when unknown).
_ACRONYM_CANONICAL: dict[str, str] = {
    "AR": "Assembleia da República",
    "OE": "Orçamento do Estado",
    "TC": "Tribunal Constitucional",
    "BE": "Bloco de Esquerda",
    "PR": "Presidente da República",
    "PJ": "Polícia Judiciária",
    "MP": "Ministério Público",
}

_HEDGED_ACRONYM_RE = re.compile(
    r"\b(?P<acronym>[A-Z]{2,6})\s*\(\s*(?P<inner>[^()]{3,160})\)"
)
_HEDGE_ALTERNATIVE_RE = re.compile(r"\s+(?:or|ou)\s+|\s*/\s*|\s*\|\s*", re.IGNORECASE)


def strip_hedged_acronym_expansions(text: str) -> tuple[str, list[str]]:
    """Resolve a hedged acronym expansion to the one canonical meaning (#1255).

    ``AR (Autoridade da Regulação or Assembly of the Republic)`` →
    ``AR (Assembleia da República)``.  An unknown acronym drops the hedged
    parenthetical, keeping the acronym alone rather than shipping a guess.
    """
    if not text.strip():
        return text, []
    removed: list[str] = []

    def _replace(match: re.Match[str]) -> str:
        inner = match.group("inner").strip()
        if not _HEDGE_ALTERNATIVE_RE.search(inner):
            return match.group(0)
        acronym = match.group("acronym")
        canonical = _ACRONYM_CANONICAL.get(acronym)
        removed.append(inner)
        if canonical:
            return f"{acronym} ({canonical})"
        return acronym

    out = _HEDGED_ACRONYM_RE.sub(_replace, text)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\s+([,.;:!?])", r"\1", out)
    return out.strip(), removed


#: Sentence-level meta descriptions: the summary talks ABOUT the article
#: ("This article is…", "It is a cultural retrospective rather than…") instead
#: of stating its factual content.  Prompt-level rule lives in
#: ``EXTRACTION_ENTITY_FIDELITY_CONSTRAINT``; this is the deterministic backstop.
_META_DESCRIPTION_RE = re.compile(
    r"^(?:This|The)\s+(?:article|piece|story|report|post|column|brief|note|text|essay)\s+"
    r"(?:is|appears|seems|discusses|reviews|examines|explores|covers|describes|"
    r"reports|provides|analyzes|analyses|offers|recalls|chronicles|looks)\b"
    r"|^It is an?\s+[^.]*\brather than\b"
    r"|^This is an?\s+(?:cultural|political|medical|scientific|brief|short)\b",
    re.IGNORECASE,
)


def strip_meta_description(text: str) -> tuple[str, list[str]]:
    """Drop sentences that describe the article's genre instead of its facts.

    Returns ``(remaining, removed)``.  When every sentence was meta-description
    the result is ``""``; callers fall back to a source-derived summary.
    """
    if not text.strip():
        return text, []
    kept: list[str] = []
    removed: list[str] = []
    for sentence in split_sentences(text):
        if _META_DESCRIPTION_RE.search(sentence):
            removed.append(sentence)
            continue
        kept.append(sentence)
    if not removed:
        return text, []
    return " ".join(kept).strip(), removed


def _accent_fold(token: str) -> str:
    """Fold diacritics and case for slug/title comparison (#1341)."""
    import unicodedata  # noqa: PLC0415

    decomposed = unicodedata.normalize("NFKD", token)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).lower()


def repair_truncated_title(title: str, source_url: str = "") -> str:
    """Restore a mid-word truncated title using the URL slug (#1255).

    ``"... controlo do te..."`` with slug ``.../com-a-preventiva-o-presidente-
    perderia-o-controlo-do-tempo/`` → ``"... controlo do tempo"``.  Fire only
    when the title ends with an ellipsis, the slug starts with the title's
    complete words, and missing slug words remain.  Otherwise unchanged.
    Token comparison folds accents so ``joão`` matches slug ``joao`` (#1341).
    """
    raw = str(title or "").strip()
    if not raw or not source_url:
        return raw
    if not (raw.endswith("...") or raw.endswith("\u2026")):
        return raw
    body = raw[:-3] if raw.endswith("...") else raw[:-1]
    body = body.rstrip()
    if not body:
        return raw
    from urllib.parse import urlsplit  # noqa: PLC0415

    path = urlsplit(source_url).path.strip("/")
    if "/" in path:
        path = path.rsplit("/", 1)[-1]
    slug_words = [w for w in re.split(r"[-_]+", path.lower()) if w]
    if not slug_words:
        return raw
    title_tokens = [t.lower() for t in re.findall(r"[^\W_]+", body, re.UNICODE)]
    if not title_tokens:
        return raw
    # The last token is the partial word cut mid-way; compare complete tokens
    # after folding accents so accented titles match ASCII slugs (#1341).
    complete = [_accent_fold(t) for t in title_tokens[:-1]]
    folded_slug_words = [_accent_fold(w) for w in slug_words]
    if not complete or folded_slug_words[: len(complete)] != complete:
        return raw
    missing = slug_words[len(complete) :]
    if not missing:
        return raw
    # Cut the original title at the start of its partial last token so the
    # punctuation/casing of the complete prefix survives verbatim.
    last_partial = title_tokens[-1]
    cut = body
    match = re.search(rf"[^\W_]*{re.escape(last_partial)}[^\W_]*$", cut, re.UNICODE)
    if match:
        cut = cut[: match.start()].rstrip()
    opener = cut[-1] if cut else ""
    separator = "" if cut.endswith(("-", "\u2014")) or opener in "\u2018\u201c'\"([" else " "
    return f"{cut}{separator}{' '.join(missing)}".strip()


def _canonical_person_name(tokens: list[str]) -> bool:
    if not 2 <= len(tokens) <= 3:
        return False
    if any(not tok or not tok[0].isupper() for tok in tokens):
        return False
    if any(tok.lower() in _GENERIC_ENTITY_STOP for tok in tokens):
        return False
    if len(tokens[-1]) < 3:
        return False
    return True


# A name token never swallows sentence punctuation: ``_WORD`` includes ``.``
# for abbreviations, but a multi-letter token ending in ``.`` is a sentence
# boundary, not part of the next name (``Irão. Especialistas`` was matched as
# one two-token "person" and rewritten into a half-sentence concatenation).
_NAME_WORD = r"\w&'\u2019-"
_NAME_TOKEN = rf"[{_UPPER}](?:[{_NAME_WORD}]+|\.)"
_PERSON_NAME_RE = re.compile(
    rf"\b({_NAME_TOKEN}(?:\s+{_NAME_TOKEN}){{1,2}})\b"
)


_ROLE_PREFIXES: frozenset[str] = frozenset(
    {
        "presidente",
        "presidenta",
        "presidente",
        "president",
        "primeiro-ministro",
        "primeira-ministra",
        "ministro",
        "ministra",
        "minister",
        "líder",
        "lider",
        "leader",
        "secretário",
        "secretária",
        "secretary",
        "diretor",
        "diretora",
        "director",
        "diretor-geral",
        "direção-geral",
        "chairman",
        "ceo",
        "dr",
        "dra",
        "doutor",
        "doutora",
    }
)

_RUN_PERSON_RE = re.compile(
    rf"\b({_NAME_TOKEN}(?:\s+{_NAME_TOKEN}){{0,5}})\b"
)


def collect_canonical_person_names(texts: Iterable[str]) -> dict[str, str]:
    """Map surname (lower) → a grounded full person name found in *texts*.

    ``O Presidente António José Seguro`` yields
    ``{"seguro": "António José Seguro"}`` so a stored summary naming a
    different given name with the same grounded surname can be normalised to
    the one the corpus actually supports.
    """
    found: dict[str, str] = {}
    for text in texts:
        if not isinstance(text, str) or not text.strip():
            continue
        for match in _RUN_PERSON_RE.finditer(text):
            tokens = match.group(1).split()
            while tokens and tokens[0].lower() in _ROLE_PREFIXES:
                tokens.pop(0)
            if len(tokens) > 3:
                tokens = tokens[-3:]
            if not _canonical_person_name(tokens):
                continue
            surname = tokens[-1].lower()
            name = " ".join(tokens)
            if surname not in found or len(tokens) > len(found[surname].split()):
                found[surname] = name
    return found


def strip_ungrounded_person_names(
    text: str,
    corpus: str,
    canonical_names: Mapping[str, str] | None = None,
) -> tuple[str, list[str]]:
    """Normalise a fabricated given name attached to a grounded surname.

    ``Ricardo Seguro`` against a corpus that names only ``Seguro`` /
    ``António José Seguro``: the surname is grounded, the given name is not.
    Replace the candidate with the canonical full name when one is available
    (or just the grounded surname), so one person never appears under two
    inconsistent names.
    """
    if not text.strip() or not corpus.strip():
        return text, []
    corpus_lower = corpus.lower()
    corpus_tokens = _tokenize(corpus)
    canonical = dict(canonical_names or {})
    removed: list[str] = []
    out = text
    seen: set[str] = set()
    for match in _PERSON_NAME_RE.finditer(text):
        candidate = match.group(1)
        if candidate in seen:
            continue
        tokens = candidate.split()
        if not _canonical_person_name(tokens):
            continue
        if candidate.lower() in corpus_lower:
            continue
        lowered = [tok.lower() for tok in tokens]
        if all(tok in corpus_tokens for tok in lowered):
            continue
        surname = lowered[-1]
        if surname not in corpus_tokens:
            continue
        if candidate.lower() in _KNOWN_ORG_TYPES:
            continue
        replacement = canonical.get(surname)
        if not replacement:
            replacement = tokens[-1]  # keep the grounded surname only
        if replacement == candidate:
            continue
        seen.add(candidate)
        out = out.replace(candidate, replacement)
        removed.append(candidate)
    if not removed:
        return text, []
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"\s+([,.;:!?])", r"\1", out)
    return out.strip(), removed


# ---------------------------------------------------------------------------
# Numeric consistency against the source headline (issue #1348)
# ---------------------------------------------------------------------------
#
# An LLM summary stated "Dois indivíduos foram esfaqueados em Peniche" while
# the source headline/slug said "três pessoas esfaqueadas em Peniche".  G7's
# number check only asks "does this value appear somewhere in the source", and
# "2 facas" in the body made "dois" look grounded.  The mismatch is at the
# claim level: a count the summary attaches to the headline event disagrees
# with the count the source headline attaches to the same event.
#
# The rule is language-generic (pt/en/es number words + digits), not tied to
# any sample: when a summary number and a headline/slug number share event
# context and no headline claim corroborates the summary value, rewrite the
# summary token to the headline's value.  Deterministic, no LLM.

_NUMBER_WORD_STYLE: dict[str, tuple[str, str]] = {}

for _w in ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"):
    _NUMBER_WORD_STYLE[_w] = ("en", "")
for _w, _g in (
    ("dois", "m"),
    ("duas", "f"),
    ("tres", "n"),
    ("quatro", "n"),
    ("cinco", "n"),
    ("seis", "n"),
    ("sete", "n"),
    ("oito", "n"),
    ("nove", "n"),
    ("dez", "n"),
):
    _NUMBER_WORD_STYLE[_w] = ("pt", _g)
for _w, _g in (
    ("dos", "m"),
    ("cuatro", "n"),
    ("cinco", "n"),
    ("seis", "n"),
    ("siete", "n"),
    ("ocho", "n"),
    ("nueve", "n"),
    ("diez", "n"),
):
    _NUMBER_WORD_STYLE[_w] = ("es", _g)

_NUMBER_WORD_VALUES: dict[str, int] = {
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "dois": 2,
    "duas": 2,
    "tres": 3,
    "quatro": 4,
    "cinco": 5,
    "seis": 6,
    "sete": 7,
    "oito": 8,
    "nove": 9,
    "dez": 10,
    "dos": 2,
    "cuatro": 4,
    "siete": 7,
    "ocho": 8,
    "nueve": 9,
    "diez": 10,
}

_PT_NUMBER_FORMS: dict[int, tuple[str, str]] = {
    2: ("dois", "duas"),
    3: ("três", "três"),
    4: ("quatro", "quatro"),
    5: ("cinco", "cinco"),
    6: ("seis", "seis"),
    7: ("sete", "sete"),
    8: ("oito", "oito"),
    9: ("nove", "nove"),
    10: ("dez", "dez"),
}
_EN_NUMBER_FORMS: dict[int, str] = {
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
}
_ES_NUMBER_FORMS: dict[int, str] = {
    2: "dos",
    3: "tres",
    4: "cuatro",
    5: "cinco",
    6: "seis",
    7: "siete",
    8: "ocho",
    9: "nueve",
    10: "diez",
}

_NUMBER_WORD_FORMS = sorted(
    set(_NUMBER_WORD_STYLE) | {"três"},
    key=len,
    reverse=True,
)
_NUMBER_TOKEN_RE = re.compile(
    r"(?<![\w])(?:\d+(?:[.,]\d+)*|"
    + "|".join(re.escape(form) for form in _NUMBER_WORD_FORMS)
    + r")(?![\w])",
    re.IGNORECASE,
)

_CONTEXT_STOPWORDS: frozenset[str] = frozenset(
    {
        "the", "and", "for", "from", "with", "that", "this", "these", "those",
        "are", "was", "were", "been", "being", "have", "has", "had", "not",
        "but", "its", "their", "they", "them", "his", "her", "she", "him",
        "who", "whom", "which", "what", "when", "where", "why", "how", "also",
        "after", "before", "during", "over", "under", "between", "into",
        "about", "against", "among", "through", "than", "then", "there",
        "o", "os", "as", "um", "uma", "uns", "umas", "de", "do", "da", "dos",
        "das", "em", "no", "na", "nos", "nas", "por", "pelo", "pela", "pelos",
        "pelas", "para", "com", "sem", "ou", "mas", "que", "se", "ao", "aos",
        "foi", "foram", "ser", "estar", "está", "estão", "são", "era", "eram",
        "tem", "tinha", "tinham", "como", "quando", "onde", "qual", "quais",
        "este", "esta", "estes", "estas", "esse", "essa", "esses", "essas",
        "isso", "isto", "aquele", "aquela", "mais", "menos", "muito", "muita",
        "muitos", "muitas", "já", "não", "sim", "também", "após", "depois",
        "antes", "durante", "entre", "sobre", "até", "desde", "contra",
        "el", "la", "los", "las", "un", "una", "unos", "unas", "del", "en",
        "con", "sin", "que", "fue", "fueron", "son", "eran", "como", "cuando",
        "donde", "cual", "este", "esta", "estos", "estas", "ese", "esa",
        "esos", "esas", "eso", "esto", "más", "menos", "muy", "también",
        "tras", "después", "hasta",
    }
)


def _parse_numeric_token(raw: str) -> float | None:
    """Parse a digit run or a pt/en/es number word into a float value."""
    token = str(raw or "").strip()
    if not token:
        return None
    folded = _accent_fold(token.lower())
    if folded in _NUMBER_WORD_VALUES:
        return float(_NUMBER_WORD_VALUES[folded])
    cleaned = token
    if "," in cleaned and "." not in cleaned:
        parts = cleaned.split(",")
        if len(parts) == 2 and 1 <= len(parts[1]) <= 2:
            cleaned = f"{parts[0]}.{parts[1]}"
        else:
            cleaned = cleaned.replace(",", "")
    else:
        cleaned = cleaned.replace(",", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _context_tokens(text: str) -> set[str]:
    """Accent-folded content tokens around a count, with stopwords removed."""
    tokens: set[str] = set()
    for raw in re.findall(r"[^\W_]+", text.lower()):
        folded = _accent_fold(raw)
        if len(folded) < 3 or folded in _CONTEXT_STOPWORDS:
            continue
        if folded in _NUMBER_WORD_VALUES or folded.isdigit():
            continue
        tokens.add(folded)
    return tokens


def _claim_window(text: str, start: int, end: int, radius: int = 4) -> str:
    """The few words around a number token, so neighbouring context decides."""
    left = text[:start].rstrip()
    right = text[end:].lstrip()
    left_words = left.split()
    right_words = right.split()
    return " ".join([*left_words[-radius:], text[start:end], *right_words[:radius]])


def _context_overlap(a: set[str], b: set[str]) -> bool:
    """Two claims share event context (exact token or a 4+ char stem)."""
    if not a or not b:
        return False
    if a & b:
        return True
    for x in a:
        for y in b:
            prefix = min(len(x), len(y), 5)
            if prefix >= 4 and x[:prefix] == y[:prefix]:
                return True
    return False


def _extract_count_claims(text: str) -> list[tuple[int, int, float, str, set[str]]]:
    """Numeric claims in *text* as ``(start, end, value, raw, context)``."""
    claims: list[tuple[int, int, float, str, set[str]]] = []
    for match in _NUMBER_TOKEN_RE.finditer(text):
        value = _parse_numeric_token(match.group(0))
        if value is None:
            continue
        window = _claim_window(text, match.start(), match.end())
        claims.append(
            (match.start(), match.end(), value, match.group(0), _context_tokens(window))
        )
    return claims


def _format_plain_number(value: float) -> str:
    if value.is_integer():
        return str(int(value))
    return f"{value:g}"


def _render_replacement(
    original_raw: str,
    target_value: float,
    target_raw: str,
    at_sentence_start: bool,
) -> str:
    """Render the headline value in the style/language of the summary token."""
    if original_raw[:1].isdigit():
        replacement = _format_plain_number(target_value)
    else:
        style = _NUMBER_WORD_STYLE.get(_accent_fold(original_raw.lower()))
        if not style or not target_value.is_integer():
            replacement = target_raw
        else:
            lang, gender = style
            value_int = int(target_value)
            if lang == "en":
                replacement = _EN_NUMBER_FORMS.get(value_int, target_raw)
            elif lang == "es":
                replacement = _ES_NUMBER_FORMS.get(value_int, target_raw)
            else:
                forms = _PT_NUMBER_FORMS.get(value_int)
                if not forms:
                    replacement = target_raw
                else:
                    replacement = forms[1] if gender == "f" else forms[0]
    if (original_raw[:1].isupper() or at_sentence_start) and replacement:
        replacement = replacement[:1].upper() + replacement[1:]
    return replacement


def _headline_text(title: str, source_url: str) -> str:
    """The source headline plus the URL slug's last path segment."""
    parts = [str(title or "").strip()]
    url = str(source_url or "").strip()
    if url:
        from urllib.parse import unquote, urlsplit  # noqa: PLC0415

        path = urlsplit(url).path.strip("/")
        if "/" in path:
            path = path.rsplit("/", 1)[-1]
        slug = unquote(path).replace("-", " ").replace("_", " ").strip()
        if slug:
            parts.append(slug)
    return " ".join(part for part in parts if part)


def _starts_sentence(text: str, pos: int) -> bool:
    prefix = text[:pos].rstrip()
    return not prefix or prefix[-1] in ".!?\n"


def reconcile_summary_with_source_numbers(
    text: str,
    *,
    title: str = "",
    source_url: str = "",
) -> tuple[str, list[str]]:
    """Reconcile a summary count that contradicts the source headline (#1348).

    A summary count is only rewritten when (a) a headline/slug count shares
    event context with it, (b) no headline count with that context corroborates
    the summary value, and (c) every conflicting headline count agrees on one
    value.  Anything ambiguous is left untouched — a missed repair is harmless,
    a wrong edit is not.

    Returns ``(repaired_text, changes)`` where *changes* records ``old=>new``.
    """
    if not text.strip():
        return text, []
    headline = _headline_text(title, source_url)
    if not headline:
        return text, []
    headline_claims = _extract_count_claims(headline)
    if not headline_claims:
        return text, []
    changes: list[str] = []
    edits: list[tuple[int, int, str]] = []
    for start, end, value, raw, context in _extract_count_claims(text):
        related = [
            claim
            for claim in headline_claims
            if _context_overlap(context, claim[4])
        ]
        if not related:
            continue
        if any(abs(claim[2] - value) < 1e-9 for claim in related):
            continue
        target_values = {round(claim[2], 6) for claim in related}
        if len(target_values) != 1:
            continue
        target = related[0]
        replacement = _render_replacement(
            raw, target[2], target[3], _starts_sentence(text, start)
        )
        if not replacement or replacement == raw:
            continue
        edits.append((start, end, replacement))
        changes.append(f"{raw}=>{replacement}")
    if not edits:
        return text, []
    repaired = text
    for start, end, replacement in reversed(edits):
        repaired = repaired[:start] + replacement + repaired[end:]
    return repaired, changes


def strip_entity_attribution_residuals(
    text: str,
    *,
    title: str = "",
    corpus: str = "",
    canonical_names: Mapping[str, str] | None = None,
) -> tuple[str, list[str]]:
    """Run the #1248/#1255 deterministic entity-attribution repairs in order.

    Returns ``(repaired_text, removed_forms)``.  No-op on empty text.
    """
    if not text.strip():
        return text, []
    removed: list[str] = []
    out, hits = strip_conflicting_entity_aliases(text, corpus)
    removed.extend(hits)
    out, hits = strip_hedged_acronym_expansions(out)
    removed.extend(hits)
    out, hits = strip_misattributed_org_events(out, title=title, corpus=corpus)
    removed.extend(hits)
    if corpus.strip():
        out, hits = strip_ungrounded_person_names(out, corpus, canonical_names)
        removed.extend(hits)
    return out, removed


# ---------------------------------------------------------------------------
# Cross-entry attribution fidelity (issue #1258)
# ---------------------------------------------------------------------------
#
# A premium briefing's risk line attached the gated-transformer conclusion to
# the MEmEBG entry: it named the gated transformer model and cited PubMed
# 43232001 (the MEmEBG entry) in the same claim, while the entry that actually
# describes the gated transformer is 43232181.  Grounding already catches
# fabricated entities; this catches an entity that IS grounded but grounded in
# a DIFFERENT supplied entry than the one the claim cites.
#
# Signal: a claim names a model/short-name that belongs to entry A and cites
# an identifier (PubMed id or source URL) that belongs to entry B != A.  The
# claim is dropped (never rewritten into a new attribution).  Deterministic,
# no LLM.

_ENTRY_ID_QUERY_RE = re.compile(r"[?&](?:id|pmid)=(\d{5,9})\b", re.IGNORECASE)
_ENTRY_TITLE_ID_RE = re.compile(r"\(\s*(\d{6,9})\s*\)")
_ALIAS_CONNECTOR_STOP = frozenset(
    {
        "for",
        "of",
        "in",
        "on",
        "with",
        "a",
        "an",
        "the",
        "to",
        "and",
        "from",
        "by",
        "at",
        "as",
        "or",
        "into",
        "over",
        "after",
        "before",
        "through",
        "using",
        "via",
        "under",
        "between",
        "toward",
        "towards",
    }
)
_ALIAS_GENERIC_STOP = frozenset(
    {
        "study",
        "studies",
        "review",
        "report",
        "analysis",
        "data",
        "system",
        "systems",
        "model",
        "models",
        "method",
        "methods",
        "approach",
        "framework",
        "research",
    }
)


def _entry_identifiers(entry: Mapping[str, object]) -> set[str]:
    """Numeric identifiers (PubMed-style ids) carried by one entry."""
    ids: set[str] = set()
    url = str(entry.get("source_url") or "")
    ids.update(_ENTRY_ID_QUERY_RE.findall(url))
    title = str(entry.get("title") or "")
    ids.update(_ENTRY_TITLE_ID_RE.findall(title))
    return ids


def _entry_aliases(entry: Mapping[str, object]) -> set[str]:
    """Short model/product names a title declares for one entry.

    Captures parenthetical short names (``MEmEBG``), a colon-leading product
    name (``Biop-C``), and a leading Title-Case phrase before a connector
    (``Gated Transformer``).  Generic leading words are skipped.
    """
    title = str(entry.get("title") or "").strip()
    if not title:
        return set()
    aliases: set[str] = set()
    for match in re.finditer(
        r"\(\s*([A-Za-z][A-Za-z0-9]*(?:[-'\u2019][A-Za-z0-9]+)?)\s*\)", title
    ):
        candidate = match.group(1).strip()
        if len(candidate) >= 3 and candidate.lower() not in _ALIAS_GENERIC_STOP:
            aliases.add(candidate)
    prefix = re.split(r"[:：]", title, maxsplit=1)[0].strip()
    if (
        2 < len(prefix) <= 40
        and len(prefix.split()) <= 4
        and not prefix.endswith(".")
        and prefix.lower() not in _ALIAS_GENERIC_STOP
    ):
        aliases.add(prefix)
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'\u2019-]*", title)
    lead: list[str] = []
    for word in words:
        if not word[0].isupper():
            break
        if word.lower() in _ALIAS_CONNECTOR_STOP:
            break
        lead.append(word)
        if len(lead) >= 3:
            break
    if len(lead) >= 2:
        candidate = " ".join(lead)
        if len(candidate) >= 6 and candidate.lower() not in _ALIAS_GENERIC_STOP:
            aliases.add(candidate)
    return aliases


def _build_attribution_profiles(
    entries: Iterable[Mapping[str, object]],
) -> tuple[dict[str, set[int]], dict[str, set[int]], dict[str, set[int]]]:
    """Map known ids / URLs / lower-cased aliases to owning entry indexes."""
    ids: dict[str, set[int]] = {}
    urls: dict[str, set[int]] = {}
    aliases: dict[str, set[int]] = {}
    for index, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            continue
        for identifier in _entry_identifiers(entry):
            ids.setdefault(identifier, set()).add(index)
        url = str(entry.get("source_url") or "").strip()
        if url.startswith(("http://", "https://")):
            urls.setdefault(url, set()).add(index)
        for alias in _entry_aliases(entry):
            aliases.setdefault(alias.lower(), set()).add(index)
    return ids, urls, aliases


def _sentence_attribution_conflict(
    sentence: str,
    ids: Mapping[str, set[int]],
    urls: Mapping[str, set[int]],
    aliases: Mapping[str, set[int]],
) -> bool:
    """True when *sentence* names an alias from one entry and cites another."""
    cited_owners: set[int] = set()
    for identifier, owners in ids.items():
        if re.search(rf"(?<!\d){re.escape(identifier)}(?!\d)", sentence):
            cited_owners.update(owners)
    for url, owners in urls.items():
        if url in sentence:
            cited_owners.update(owners)
    if not cited_owners:
        return False
    lowered = sentence.lower()
    for alias, owners in aliases.items():
        if not owners:
            continue
        if re.search(rf"(?<![\w-]){re.escape(alias)}(?![\w-])", lowered):
            if owners.isdisjoint(cited_owners):
                return True
    return False


def strip_cross_entry_attribution(
    text: str,
    entries: Iterable[Mapping[str, object]],
) -> tuple[str, list[str]]:
    """Drop sentences whose model name and cited entry disagree (#1258).

    Returns ``(repaired_text, removed_sentences)``.  A no-op when there are no
    entries, no identifiers, or no conflicting sentence.  The claim is removed,
    not reassigned — never invent a new attribution.
    """
    if not text.strip():
        return text, []
    entry_list = [entry for entry in entries if isinstance(entry, Mapping)]
    if not entry_list:
        return text, []
    ids, urls, aliases = _build_attribution_profiles(entry_list)
    if not ids and not urls:
        return text, []
    kept: list[str] = []
    removed: list[str] = []
    for sentence in split_sentences(text):
        if _sentence_attribution_conflict(sentence, ids, urls, aliases):
            removed.append(sentence)
            continue
        kept.append(sentence)
    if not removed:
        return text, []
    return " ".join(kept).strip(), removed
