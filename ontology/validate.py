#!/usr/bin/env python3
"""Validate an ontology folder: syntax, lint, reasoner, SHACL, competency questions, doc links.

Run from anywhere:   python validate.py [--dir example] [--hermit] [-v]
Only needs requirements.txt. Paths are relative to this file, never to a repo root.

Layout it expects inside --dir (default: example/):
  ontology.ttl                 the OWL ontology
  shapes.ttl                   SHACL shapes
  data/valid.ttl               sample data that must pass every gate
  data/invalid-shacl.ttl       optional: must FAIL SHACL (proves shapes bite)
  data/invalid-logic.ttl       optional: must FAIL the reasoner gate
  competency-questions/*.rq    SPARQL with "# CQ:" and "# expect:" header lines
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

import owlrl
from pyshacl import validate as shacl_validate
from rdflib import OWL, RDF, RDFS, Graph, Namespace, URIRef

HERE = Path(__file__).resolve().parent
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")

failures: list[str] = []


def report(ok: bool, name: str, detail: str = "") -> None:
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  - {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def load(path: Path) -> Graph:
    g = Graph()
    g.parse(path, format="turtle")
    return g


def ontology_namespace(onto: Graph) -> str:
    """Terms we lint = those sharing the namespace of the owl:Ontology IRI's classes."""
    ns = {}
    for cls in onto.subjects(RDF.type, OWL.Class):
        if isinstance(cls, URIRef):
            base = re.split(r"[#/](?=[^#/]*$)", str(cls))[0] + ("#" if "#" in str(cls) else "/")
            ns[base] = ns.get(base, 0) + 1
    return max(ns, key=ns.get) if ns else ""


def lint(onto: Graph) -> None:
    print("Gate 2: lint (every term has a label and a definition)")
    ns = ontology_namespace(onto)
    kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)
    missing = []
    for kind in kinds:
        for term in onto.subjects(RDF.type, kind):
            if not isinstance(term, URIRef) or not str(term).startswith(ns):
                continue
            if (term, RDFS.label, None) not in onto:
                missing.append(f"{term} lacks rdfs:label")
            if (term, SKOS.definition, None) not in onto:
                missing.append(f"{term} lacks skos:definition")
    report(not missing, "labels and definitions", "; ".join(missing))


def closure(onto: Graph, data: Graph) -> Graph:
    g = Graph()
    g += onto
    g += data
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    return g


def logic_problems(g: Graph) -> list[str]:
    q = """
    PREFIX owl: <http://www.w3.org/2002/07/owl#>
    SELECT DISTINCT ?x ?a ?b WHERE {
      ?x a ?a , ?b . ?a owl:disjointWith ?b . FILTER(STR(?a) < STR(?b))
    }"""
    problems = [f"{r.x} is both {r.a} and {r.b} (disjoint)" for r in g.query(q)]
    problems += [f"{x} is an instance of owl:Nothing" for x in g.subjects(RDF.type, OWL.Nothing)]
    return problems


def hermit_check(onto: Graph, data: Graph, label: str) -> tuple[bool, str]:
    """Optional full DL reasoning with HermiT through owlready2 (needs Java)."""
    from owlready2 import (OwlReadyInconsistentOntologyError, World,
                           default_world, sync_reasoner_hermit)

    merged = Graph()
    merged += onto
    merged += data
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "merged.owl"
        merged.serialize(path, format="xml")
        world = World()
        world.get_ontology(path.as_uri()).load()
        try:
            with world.get_ontology(path.as_uri()):
                sync_reasoner_hermit(world, debug=0)
        except OwlReadyInconsistentOntologyError:
            return False, "HermiT: ontology is inconsistent"
        unsat = list(world.inconsistent_classes())
        if unsat:
            return False, f"HermiT: unsatisfiable classes {unsat}"
    return True, ""


def run_shacl(onto: Graph, shapes: Graph, data: Graph) -> tuple[bool, str]:
    conforms, _, text = shacl_validate(
        data_graph=data, shacl_graph=shapes, ont_graph=onto, inference="none", abort_on_first=False
    )
    return bool(conforms), text


def competency_questions(g: Graph, cq_dir: Path) -> None:
    print("Gate 5: competency questions (SPARQL over ontology + valid data, after inference)")
    files = sorted(cq_dir.glob("*.rq"))
    report(bool(files), "at least one competency question exists")
    for f in files:
        text = f.read_text()
        cq = re.search(r"^#\s*CQ:\s*(.+)$", text, re.M)
        exp = re.search(r"^#\s*expect:\s*(.+)$", text, re.M)
        name = f"{f.stem}: {cq.group(1).strip() if cq else '(no CQ text)'}"
        if not exp:
            report(False, name, "missing '# expect:' header")
            continue
        rule = exp.group(1).strip()
        res = g.query(text)
        if res.type == "ASK":
            ok, got = (bool(res.askAnswer) == (rule == "ask true")), f"ask {res.askAnswer}"
        else:
            n = len(res)
            m = re.fullmatch(r"rows\s*(>=|==)\s*(\d+)", rule)
            if not m:
                report(False, name, f"cannot parse expectation '{rule}'")
                continue
            want = int(m.group(2))
            ok, got = (n >= want if m.group(1) == ">=" else n == want), f"rows {n}"
        report(ok, name, f"expected '{rule}', got {got}")


def docs_links() -> None:
    """Every relative Markdown link in this folder must resolve inside this folder (portability check)."""
    print("Gate 6: docs (relative links resolve inside this folder)")
    bad = []
    count = 0
    for md in sorted(HERE.rglob("*.md")):
        if ".venv" in md.parts:
            continue
        in_code = False
        for n, line in enumerate(md.read_text().splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
            if in_code:
                continue
            for target in re.findall(r"\]\(([^)\s]+)\)", line):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                count += 1
                dest = (md.parent / target.split("#")[0]).resolve()
                try:
                    dest.relative_to(HERE)
                except ValueError:
                    bad.append(f"{md.relative_to(HERE)}:{n} escapes the folder: {target}")
                    continue
                if not dest.exists():
                    bad.append(f"{md.relative_to(HERE)}:{n} missing: {target}")
    report(not bad, f"{count} relative links", "; ".join(bad))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="example", help="folder with ontology.ttl etc. (relative to this file)")
    ap.add_argument("--hermit", action="store_true", help="also run HermiT via owlready2 (needs Java)")
    ap.add_argument("-v", "--verbose", action="store_true", help="print SHACL reports for expected failures")
    args = ap.parse_args()

    base = (HERE / args.dir).resolve()
    print(f"Validating {base}")

    print("Gate 1: syntax (Turtle parses)")
    try:
        onto, shapes = load(base / "ontology.ttl"), load(base / "shapes.ttl")
        valid = load(base / "data" / "valid.ttl")
    except Exception as e:  # noqa: BLE001 - report any parse/IO error as a failed gate
        report(False, "parse ontology.ttl, shapes.ttl, data/valid.ttl", str(e))
        return 1
    report(True, f"parsed {len(onto)} ontology, {len(shapes)} shape, {len(valid)} data triples")

    lint(onto)

    print("Gate 3: reasoner (OWL 2 RL closure; no disjointness violations)")
    g = closure(onto, valid)
    problems = logic_problems(g)
    report(not problems, "valid data is consistent", "; ".join(problems))
    bad_logic = base / "data" / "invalid-logic.ttl"
    if bad_logic.exists():
        probs = logic_problems(closure(onto, load(bad_logic)))
        report(bool(probs), "negative test: invalid-logic.ttl is rejected", "reasoner accepted bad data")
        if args.verbose:
            print("      ", probs)
    if args.hermit:
        ok, why = hermit_check(onto, valid, "valid")
        report(ok, "HermiT: valid data is consistent", why)
        if bad_logic.exists():
            ok, _ = hermit_check(onto, load(bad_logic), "invalid-logic")
            report(not ok, "HermiT negative test: invalid-logic.ttl is rejected", "HermiT accepted bad data")

    print("Gate 4: SHACL (shapes vs data)")
    ok, text = run_shacl(onto, shapes, valid)
    report(ok, "valid.ttl conforms to shapes", text)
    bad_shacl = base / "data" / "invalid-shacl.ttl"
    if bad_shacl.exists():
        ok, text = run_shacl(onto, shapes, load(bad_shacl))
        report(not ok, "negative test: invalid-shacl.ttl is rejected", "shapes accepted bad data")
        if args.verbose:
            print(text)

    competency_questions(g, base / "competency-questions")
    docs_links()

    print()
    if failures:
        print(f"FAILED: {len(failures)} check(s)")
        return 1
    print("OK: all gates passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
