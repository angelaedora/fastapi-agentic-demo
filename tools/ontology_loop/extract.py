import re
from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations

from ontology_loop.config import SourceConfig
from ontology_loop.sources import Record

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
URL = re.compile(r"\b(?:https?://|www\.)\S+", re.IGNORECASE)
HANDLE = re.compile(r"(?<!\w)@\w+")
SENTENCE_BREAK = re.compile(r"[.!?;:\n]+")
WORD = re.compile(r"[\w'\u2019-]+")
SAFE_TOKEN = re.compile(r"^[a-z][a-z-]{2,23}$")
ISO_DATETIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")
MAX_STEMS_PER_RECORD = 12

STOPWORDS = frozenset(
    [
        "a",
        "about",
        "above",
        "after",
        "again",
        "against",
        "all",
        "also",
        "am",
        "an",
        "and",
        "any",
        "are",
        "aren't",
        "as",
        "at",
        "be",
        "because",
        "been",
        "before",
        "being",
        "below",
        "between",
        "both",
        "but",
        "by",
        "can",
        "can't",
        "cannot",
        "could",
        "did",
        "do",
        "does",
        "doing",
        "don't",
        "down",
        "during",
        "each",
        "etc",
        "few",
        "for",
        "from",
        "further",
        "get",
        "got",
        "had",
        "has",
        "have",
        "having",
        "he",
        "her",
        "here",
        "hers",
        "herself",
        "him",
        "himself",
        "his",
        "how",
        "i",
        "if",
        "in",
        "into",
        "is",
        "isn't",
        "it",
        "its",
        "itself",
        "just",
        "let",
        "me",
        "more",
        "most",
        "my",
        "myself",
        "need",
        "needs",
        "new",
        "no",
        "nor",
        "not",
        "now",
        "of",
        "off",
        "on",
        "once",
        "only",
        "or",
        "other",
        "our",
        "ours",
        "ourselves",
        "out",
        "over",
        "own",
        "per",
        "please",
        "same",
        "she",
        "should",
        "so",
        "some",
        "such",
        "than",
        "that",
        "the",
        "their",
        "theirs",
        "them",
        "themselves",
        "then",
        "there",
        "these",
        "they",
        "this",
        "those",
        "through",
        "to",
        "too",
        "under",
        "until",
        "up",
        "use",
        "used",
        "using",
        "very",
        "via",
        "was",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "while",
        "who",
        "whom",
        "why",
        "will",
        "with",
        "without",
        "would",
        "you",
        "your",
        "yours",
        "yourself",
        "yourselves",
        "one",
        "two",
        "three",
        "first",
        "second",
        "next",
        "last",
        "make",
        "sure",
        "via",
    ]
)


def stem(token: str) -> str:
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
        return token[:-1]
    return token


@dataclass
class ScrubStats:
    emails: int = 0
    urls: int = 0
    handles: int = 0
    proper_nouns: int = 0
    numeric_tokens: int = 0


@dataclass
class Evidence:
    records: int = 0
    verbs: Counter[str] = field(default_factory=Counter)
    topics: Counter[str] = field(default_factory=Counter)
    pairs: Counter[tuple[str, str]] = field(default_factory=Counter)
    categorical: dict[str, Counter[str]] = field(default_factory=dict)
    fields: dict[str, str] = field(default_factory=dict)
    field_counts: Counter[str] = field(default_factory=Counter)
    surfaces: dict[str, Counter[str]] = field(default_factory=dict)
    scrubbed: ScrubStats = field(default_factory=ScrubStats)

    def surface(self, key: str) -> str:
        forms = self.surfaces.get(key)
        word = key.split(":", 1)[-1]
        if not forms or word in forms:
            return word
        return forms.most_common(1)[0][0]


def _scrub(text: str, stats: ScrubStats) -> str:
    for pattern, attr in ((EMAIL, "emails"), (URL, "urls"), (HANDLE, "handles")):
        text, n = pattern.subn(" . ", text)
        setattr(stats, attr, getattr(stats, attr) + n)
    return text


def _tokens(text: str, stats: ScrubStats) -> list[str]:
    out: list[str] = []
    for sentence in SENTENCE_BREAK.split(_scrub(text, stats)):
        for position, raw in enumerate(WORD.findall(sentence)):
            word = raw.strip("'\u2019-")
            if any(ch.isdigit() for ch in word):
                stats.numeric_tokens += 1
                continue
            if position > 0 and len(word) > 1 and word[0].isupper() and word[1:].islower():
                stats.proper_nouns += 1
                continue
            low = re.sub(r"['\u2019]s$", "", word.lower())
            if SAFE_TOKEN.match(low) and low not in STOPWORDS:
                out.append(low)
    return out


def xsd_type(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "decimal"
    if isinstance(value, str):
        return "dateTime" if ISO_DATETIME.match(value) else "string"
    return "string"


def _note(ev: Evidence, key: str, surface: str) -> None:
    ev.surfaces.setdefault(key, Counter())[surface] += 1


def _title_verb(record: Record, cfg: SourceConfig, stats: ScrubStats) -> str | None:
    title = record.get(cfg.title_field)
    if not isinstance(title, str):
        return None
    words = WORD.findall(_scrub(title, stats).strip())
    if not words:
        return None
    word = words[0].lower()
    return word if SAFE_TOKEN.match(word) and word not in STOPWORDS else None


def _add_record(ev: Evidence, record: Record, cfg: SourceConfig) -> None:
    ev.records += 1
    for name, value in record.items():
        kind = xsd_type(value)
        if kind and re.fullmatch(r"[a-z][a-z0-9_]{0,40}", name):
            ev.fields.setdefault(name, kind)
            ev.field_counts[name] += 1
    for name in cfg.categorical_fields:
        value = record.get(name)
        if isinstance(value, str) and SAFE_TOKEN.match(value.lower()):
            ev.categorical.setdefault(name, Counter())[value.lower()] += 1
    verb = _title_verb(record, cfg, ev.scrubbed)
    if verb:
        ev.verbs[verb] += 1
        _note(ev, f"verb:{verb}", verb)
    stems: set[str] = set()
    for name in cfg.text_fields:
        text = record.get(name)
        if not isinstance(text, str):
            continue
        tokens = _tokens(text, ev.scrubbed)
        if name == cfg.title_field and verb and tokens and tokens[0] == verb:
            tokens = tokens[1:]
        for token in tokens:
            key = stem(token)
            if key != verb:
                stems.add(key)
                _note(ev, f"topic:{key}", token)
    for key in stems:
        ev.topics[key] += 1
    capped = sorted(stems)[:MAX_STEMS_PER_RECORD]
    for pair in combinations(capped, 2):
        ev.pairs[pair] += 1


def extract(records: list[Record], cfg: SourceConfig) -> Evidence:
    ev = Evidence()
    for record in records:
        _add_record(ev, record, cfg)
    return ev
