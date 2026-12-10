import hashlib
import hmac
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

FORMAT = 1
KINDS = ("work-kind", "topic", "status", "field", "group")
EVIDENCE = {
    "work-kind": "title-verb",
    "topic": "text-term",
    "status": "categorical-value",
    "field": "record-field",
    "group": "llm-grouping",
}


@dataclass
class Term:
    id: str
    kind: str
    cue: str
    label: str
    definition: str
    first_seen: str
    records: int
    alt_labels: list[str] = field(default_factory=list)
    broader: list[str] = field(default_factory=list)
    xsd: str = ""
    source_field: str = ""

    @property
    def learned_from(self) -> str:
        return EVIDENCE[self.kind]


@dataclass
class Relation:
    a: str
    b: str
    records: int
    first_seen: str


@dataclass
class Registry:
    version: str = "0.1.0"
    last_id: int = 0
    terms: list[Term] = field(default_factory=list)
    relations: list[Relation] = field(default_factory=list)
    pending: dict[str, int] = field(default_factory=dict)
    declined: list[str] = field(default_factory=list)
    rejected: list[str] = field(default_factory=list)

    @classmethod
    def load(cls, path: Path) -> "Registry":
        raw = json.loads(path.read_text())
        if raw.get("format") != FORMAT:
            raise ValueError(f"{path}: unsupported format {raw.get('format')}")
        return cls(
            version=raw["version"],
            last_id=int(raw["watermark"]["last_id"]),
            terms=[Term(**t) for t in raw.get("terms", [])],
            relations=[Relation(**r) for r in raw.get("relations", [])],
            pending={str(k): int(v) for k, v in raw.get("pending", {}).items()},
            declined=sorted(raw.get("declined", [])),
            rejected=sorted(str(r).lower() for r in raw.get("rejected", [])),
        )

    def to_json(self) -> str:
        body = {
            "format": FORMAT,
            "version": self.version,
            "watermark": {"last_id": self.last_id},
            "terms": [asdict(t) for t in sorted(self.terms, key=lambda t: (t.kind, t.id))],
            "relations": [asdict(r) for r in sorted(self.relations, key=lambda r: (r.a, r.b))],
            "pending": dict(sorted(self.pending.items())),
            "declined": sorted(set(self.declined)),
            "rejected": sorted(set(self.rejected)),
        }
        return json.dumps(body, indent=2, ensure_ascii=True) + "\n"

    def save(self, path: Path) -> None:
        path.write_text(self.to_json())

    def term(self, term_id: str) -> Term | None:
        return next((t for t in self.terms if t.id == term_id), None)


def blind(key: bytes, kind: str, value: str) -> str:
    return hmac.new(key, f"{kind}:{value}".encode(), hashlib.sha256).hexdigest()[:32]


def bump(version: str, *, minor: bool) -> str:
    major, mid, patch = (int(p) for p in version.split("."))
    return f"{major}.{mid + 1}.0" if minor else f"{major}.{mid}.{patch + 1}"
