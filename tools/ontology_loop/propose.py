import json
import os
import re
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import asdict, dataclass
from typing import Protocol

LABEL = re.compile(r"^[A-Za-z][A-Za-z0-9 ()/'-]{0,59}$")
MAX_DEFINITION = 300
ACTIONS = ("accept", "merge", "decline")


@dataclass(frozen=True)
class Candidate:
    key: str
    kind: str
    cue: str
    surface: str
    records: int
    xsd: str = ""
    source_field: str = ""


@dataclass(frozen=True)
class Existing:
    id: str
    kind: str
    label: str


@dataclass(frozen=True)
class Decision:
    key: str
    action: str
    label: str = ""
    definition: str = ""
    merge_into: str = ""
    broader: str = ""


class Proposer(Protocol):
    name: str
    note: str

    def decide(self, candidates: list[Candidate], existing: list[Existing]) -> list[Decision]: ...


def default_label(c: Candidate) -> str:
    if c.kind == "work-kind":
        return f"{c.surface.capitalize()} task"
    if c.kind == "field":
        return c.cue.replace("_", " ")
    if c.kind == "status":
        return c.cue.replace("_", " ").capitalize()
    return c.surface


def default_definition(c: Candidate) -> str:
    templates = {
        "work-kind": "A task whose title starts with the verb '{cue}'.",
        "topic": (
            "A subject tasks are about, signalled by the word '{cue}' in a title or description."
        ),
        "status": "A task status the app reports with the value '{cue}'.",
        "field": "The '{cue}' field that task records carry ({xsd}).",
    }
    return templates[c.kind].format(cue=c.cue, xsd=c.xsd)


class HeuristicProposer:
    name = "heuristic"

    def __init__(self) -> None:
        self.note = "Rule-based proposer: template labels and definitions, no LLM call."

    def decide(self, candidates: list[Candidate], existing: list[Existing]) -> list[Decision]:
        return [
            Decision(c.key, "accept", default_label(c), default_definition(c)) for c in candidates
        ]


SYSTEM_PROMPT = """You maintain an OWL ontology for a task-tracking app.
You receive only aggregate evidence: candidate words that recur across many records, with counts.
You never see records. For each candidate decide one action:
- "merge": it means the same as an existing term; give merge_into (an existing id of the same kind).
- "accept": a real, reusable concept. Give a short label and a one-sentence definition
  (under 300 characters) that defines the concept in general terms. Optionally give "broader":
  the label of a wider topic that groups it (reuse an existing topic label when one fits).
- "decline": noise, a personal name, a project codename, or anything that is not a concept.
Prefer reusing existing terms. Never quote or invent record contents.
Answer with JSON only, shaped as {"decisions": [ ... ]}, where each decision has the fields
key, action, label, definition, merge_into and broader."""

Transport = Callable[[str, dict[str, object], dict[str, str]], dict[str, object]]


def http_transport(
    url: str, payload: dict[str, object], headers: dict[str, str]
) -> dict[str, object]:
    if urllib.parse.urlparse(url).scheme != "https":
        raise ValueError("ONTOLOGY_LLM_BASE_URL must be https")
    request = urllib.request.Request(  # noqa: S310
        url, data=json.dumps(payload).encode(), headers=headers, method="POST"
    )
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310
        body: dict[str, object] = json.load(response)
        return body


class LlmProposer:
    name = "llm"

    def __init__(self, api_key: str, base_url: str, model: str, transport: Transport) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.transport = transport
        self.note = (
            f"LLM proposer: {model} via an OpenAI-compatible API, sent aggregate counts only."
        )

    def _ask(self, candidates: list[Candidate], existing: list[Existing]) -> object:
        user = {
            "existing_terms": [asdict(e) for e in existing],
            "candidates": [
                {"key": c.key, "kind": c.kind, "word": c.surface, "records": c.records}
                for c in candidates
            ],
        }
        payload: dict[str, object] = {
            "model": self.model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(user)},
            ],
        }
        headers = {"authorization": f"Bearer {self.api_key}", "content-type": "application/json"}
        body = self.transport(f"{self.base_url}/chat/completions", payload, headers)
        choices = body.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ValueError("LLM response has no choices")
        content = choices[0]["message"]["content"]
        return json.loads(content)

    def decide(self, candidates: list[Candidate], existing: list[Existing]) -> list[Decision]:
        if not candidates:
            return []
        try:
            parsed = self._ask(candidates, existing)
            decisions = sanitize(parsed, candidates, existing)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.note = (
                f"LLM call failed ({type(exc).__name__}); fell back to the rule-based proposer."
            )
            return HeuristicProposer().decide(candidates, existing)
        return decisions


def _clean(c: Candidate, raw: dict[str, object], existing: list[Existing]) -> Decision:
    action = str(raw.get("action", ""))
    label = str(raw.get("label", "")).strip()
    definition = " ".join(str(raw.get("definition", "")).split())
    merge_into = str(raw.get("merge_into", "") or "")
    broader = str(raw.get("broader", "") or "").strip()
    same_kind = {e.id for e in existing if e.kind == c.kind}
    if action == "merge" and merge_into in same_kind:
        return Decision(c.key, "merge", merge_into=merge_into)
    if action == "decline":
        return Decision(c.key, "decline")
    if not LABEL.match(label):
        label = default_label(c)
    if not definition or len(definition) > MAX_DEFINITION:
        definition = default_definition(c)
    if broader and (c.kind != "topic" or not LABEL.match(broader)):
        broader = ""
    return Decision(c.key, "accept", label, definition, broader=broader)


def sanitize(
    parsed: object, candidates: list[Candidate], existing: list[Existing]
) -> list[Decision]:
    if not isinstance(parsed, dict) or not isinstance(parsed.get("decisions"), list):
        raise ValueError("LLM JSON lacks a 'decisions' list")
    by_key = {c.key: c for c in candidates}
    raw_by_key = {
        str(d.get("key")): d for d in parsed["decisions"] if isinstance(d, dict) and d.get("key")
    }
    out: list[Decision] = []
    for key, c in by_key.items():
        raw = raw_by_key.get(key)
        if raw is None or str(raw.get("action")) not in ACTIONS:
            out.append(Decision(key, "accept", default_label(c), default_definition(c)))
        else:
            out.append(_clean(c, raw, existing))
    return out


def choose_proposer(env: dict[str, str] | None = None) -> Proposer:
    environ = dict(os.environ) if env is None else env
    key = environ.get("ONTOLOGY_LLM_API_KEY", "")
    model = environ.get("ONTOLOGY_LLM_MODEL", "")
    if not key or not model:
        return HeuristicProposer()
    base = environ.get("ONTOLOGY_LLM_BASE_URL") or "https://api.x.ai/v1"
    return LlmProposer(key, base, model, http_transport)
