import re
from dataclasses import dataclass, field

from ontology_loop.config import LoopConfig
from ontology_loop.core import CoreIndex
from ontology_loop.extract import Evidence, stem
from ontology_loop.propose import Candidate, Decision, Existing, Proposer
from ontology_loop.registry import Registry, Relation, Term, blind, bump


@dataclass
class Change:
    previous_version: str
    version: str
    previous_last_id: int
    last_id: int
    records: int
    added: list[Term] = field(default_factory=list)
    merged: list[tuple[str, str]] = field(default_factory=list)
    relations: list[Relation] = field(default_factory=list)
    reinforced: int = 0
    below_threshold: int = 0
    deferred: int = 0
    declined: int = 0
    proposer_note: str = ""

    @property
    def grew(self) -> bool:
        return bool(self.added or self.relations or self.merged)


def _pascal(word: str) -> str:
    return "".join(part.capitalize() for part in re.split(r"[-_ ]+", word) if part)


def _camel(word: str) -> str:
    pascal = _pascal(word)
    return pascal[:1].lower() + pascal[1:]


def _slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def term_id(kind: str, cue: str) -> str:
    return {
        "work-kind": f"{_pascal(cue)}Task",
        "topic": f"topic-{cue}",
        "status": f"status-{cue}",
        "field": _camel(cue),
        "group": f"topic-{_slug(cue)}",
    }[kind]


@dataclass
class Index:
    core: CoreIndex
    reg: Registry

    def known_word(self, kind: str, word: str) -> str | None:
        for t in self.reg.terms:
            words = {stem(t.cue), *(stem(a.lower()) for a in t.alt_labels)}
            if word in words and kind in {t.kind, "topic"}:
                return t.id
        return self.core.words.get(word)

    def unique_id(self, wanted: str) -> str:
        taken = set(self.core.ids) | {t.id for t in self.reg.terms}
        candidate, n = wanted, 2
        while candidate in taken:
            candidate, n = f"{wanted}-{n}", n + 1
        return candidate


def _raw_candidates(ev: Evidence, index: Index) -> tuple[list[Candidate], int]:
    found: list[Candidate] = []
    reinforced = 0
    for name, xsd in sorted(ev.fields.items()):
        if name not in index.core.fields and not index.known_word("field", name):
            found.append(
                Candidate(f"field:{name}", "field", name, name, ev.field_counts[name], xsd)
            )
    for fname, counts in sorted(ev.categorical.items()):
        for value, n in sorted(counts.items()):
            if value not in index.core.values and not index.known_word("status", value):
                found.append(Candidate(f"status:{value}", "status", value, value, n, "", fname))
    for kind, counter in (("work-kind", ev.verbs), ("topic", ev.topics)):
        prefix = "verb" if kind == "work-kind" else "topic"
        for word, n in sorted(counter.items()):
            hit = index.known_word(kind, word)
            term = index.reg.term(hit) if hit else None
            if term:
                term.records += n
                reinforced += 1
            elif not hit:
                surface = ev.surface(f"{prefix}:{word}")
                found.append(Candidate(f"{kind}:{word}", kind, word, surface, n))
    return found, reinforced


def _threshold(
    found: list[Candidate], reg: Registry, key: bytes, cfg: LoopConfig, change: Change
) -> list[Candidate]:
    eligible: list[Candidate] = []
    for c in found:
        if c.cue in reg.rejected:
            continue
        h = blind(key, c.kind, c.cue)
        if h in reg.declined:
            continue
        total = reg.pending.pop(h, 0) + c.records
        if total >= cfg.thresholds.min_records:
            eligible.append(
                Candidate(c.key, c.kind, c.cue, c.surface, total, c.xsd, c.source_field)
            )
        else:
            reg.pending[h] = total
            change.below_threshold += 1
    eligible.sort(key=lambda c: (-c.records, c.key))
    keep = eligible[: cfg.thresholds.max_new_terms]
    for c in eligible[cfg.thresholds.max_new_terms :]:
        reg.pending[blind(key, c.kind, c.cue)] = c.records
        change.deferred += 1
    return keep


def _group(index: Index, label: str, version: str) -> str:
    slug = _slug(label)
    for t in index.reg.terms:
        if t.kind in {"topic", "group"} and (_slug(t.label) == slug or t.cue == slug):
            return t.id
    gid = index.unique_id(term_id("group", label))
    index.reg.terms.append(
        Term(
            gid,
            "group",
            "",
            label,
            f"A broad topic that groups related topics: {label}.",
            version,
            0,
        )
    )
    return gid


def _apply(
    decisions: list[Decision], cands: list[Candidate], index: Index, key: bytes, change: Change
) -> None:
    by_key = {c.key: c for c in cands}
    for d in decisions:
        c = by_key[d.key]
        if d.action == "decline":
            index.reg.declined.append(blind(key, c.kind, c.cue))
            change.declined += 1
            continue
        target = index.reg.term(d.merge_into) if d.action == "merge" else None
        if target:
            target.alt_labels = sorted({*target.alt_labels, c.surface})
            target.records += c.records
            change.merged.append((c.cue, target.id))
            continue
        term = Term(
            id=index.unique_id(term_id(c.kind, c.cue)),
            kind=c.kind,
            cue=c.cue,
            label=d.label,
            definition=d.definition,
            first_seen=change.version,
            records=c.records,
            xsd=c.xsd,
            source_field=c.source_field,
        )
        if d.broader:
            term.broader = [_group(index, d.broader, change.version)]
        index.reg.terms.append(term)
        change.added.append(term)


def _relations(ev: Evidence, index: Index, key: bytes, cfg: LoopConfig, change: Change) -> None:
    topic_of = {t.cue: t.id for t in index.reg.terms if t.kind == "topic"}
    existing = {(r.a, r.b): r for r in index.reg.relations}
    for (x, y), n in sorted(ev.pairs.items()):
        if x not in topic_of or y not in topic_of:
            continue
        h = blind(key, "pair", f"{x}|{y}")
        pair = (topic_of[x], topic_of[y])
        if pair in existing:
            existing[pair].records += n
            continue
        total = index.reg.pending.pop(h, 0) + n
        if total >= cfg.thresholds.related_min_records:
            rel = Relation(pair[0], pair[1], total, change.version)
            index.reg.relations.append(rel)
            change.relations.append(rel)
        else:
            index.reg.pending[h] = total


def existing_terms(index: Index) -> list[Existing]:
    return [Existing(t.id, t.kind, t.label) for t in index.reg.terms]


def update(
    reg: Registry,
    *,
    core: CoreIndex,
    ev: Evidence,
    last_id: int,
    cfg: LoopConfig,
    proposer: Proposer,
    key: bytes,
) -> Change:
    change = Change(reg.version, bump(reg.version, minor=True), reg.last_id, last_id, ev.records)
    index = Index(core, reg)
    found, change.reinforced = _raw_candidates(ev, index)
    eligible = _threshold(found, reg, key, cfg, change)
    decisions = proposer.decide(eligible, existing_terms(index))
    change.proposer_note = proposer.note
    _apply(decisions, eligible, index, key, change)
    _relations(ev, index, key, cfg, change)
    if not change.grew:
        change.version = bump(reg.version, minor=False)
    reg.version = change.version
    reg.last_id = max(reg.last_id, last_id)
    return change
