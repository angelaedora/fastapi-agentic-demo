from dataclasses import dataclass
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, Namespace, URIRef

from ontology_loop.extract import stem
from ontology_loop.paths import NAMESPACE

NS = Namespace(NAMESPACE)
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")


@dataclass(frozen=True)
class CoreIndex:
    ids: frozenset[str]
    words: dict[str, str]
    fields: frozenset[str]
    values: frozenset[str]


def _local(node: object) -> str | None:
    if isinstance(node, URIRef) and str(node).startswith(NAMESPACE):
        return str(node).removeprefix(NAMESPACE)
    return None


def load_core(path: Path) -> CoreIndex:
    g = Graph()
    g.parse(path, format="turtle")
    ids: set[str] = set()
    words: dict[str, str] = {}
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual):
        for subject in g.subjects(RDF.type, kind):
            local = _local(subject)
            if local:
                ids.add(local)
    for prop in (NS.cueWord, RDFS.label, SKOS.altLabel):
        for subject, value in g.subject_objects(prop):
            local = _local(subject)
            if local:
                for word in str(value).lower().split():
                    words.setdefault(stem(word), local)
    fields = frozenset(str(v) for v in g.objects(None, NS.sourceField))
    values = frozenset(str(v) for v in g.objects(None, NS.sourceValue))
    return CoreIndex(ids=frozenset(ids), words=words, fields=fields, values=values)
