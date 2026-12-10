# What is an ontology?

An **ontology** is an explicit, machine-readable agreement about what kinds of things exist in a domain and how they relate.
Think "a typed vocabulary with rules that a computer can check and reason over".

## The pieces

- **Classes**: kinds of things (`Agent`, `Run`, `Artifact`).
- **Properties**: relationships and attributes (`performedBy`, `startedAt`).
- **Individuals**: specific things (`run42`).
- **Axioms**: statements that must hold (`AIAgent` and `HumanAgent` are disjoint; `produced` is the inverse of `producedBy`).
- **Annotations**: labels, definitions, mappings to other vocabularies.

The standard languages are **RDF** (data as subject-predicate-object triples), **OWL 2** (the ontology language, a W3C
Recommendation since 2012), **SHACL** (rules for data shape, a Recommendation since 2017), and **SPARQL** (query).
See [latest-2026](latest-2026.md) for the 1.2 updates in progress. Sources: [references.md](../references.md).

## Ontology vs schema vs knowledge graph

| | What it answers | Typical form |
| --- | --- | --- |
| Database schema | How is the data stored? | Tables, columns, keys |
| Ontology | What does the data *mean*, and what follows from it? | OWL/RDF, or a vendor semantic layer |
| Knowledge graph | What are the facts? | Data (triples or property graph) described by an ontology |

An ontology is the "meaning layer"; the knowledge graph is the data that uses it.

## Open world vs closed world (the one idea that trips everyone)

OWL assumes the **open world**: if a fact is not stated, it is unknown, not false. So OWL is good at *inferring* (if
`coder` is a `CodingAgent` and `CodingAgent` is an `AIAgent`, then `coder` is an `AIAgent`) but bad at *requiring*
("every run must have a performer"). **SHACL** assumes the **closed world** for checking: missing means violation.
Use OWL for meaning and inference, SHACL for data-quality rules. This kit does both.

## Why you would want one (as an engineer who builds with agents)

- A shared, governed set of definitions so agents, dashboards and people mean the same thing by "revenue" or "active customer".
- Grounding: an agent resolves a user's words to defined terms, instead of guessing from raw table names.
- Checkable specs: reasoners and SHACL are tests for your domain model, the same way unit tests are for code.
- Interchange: reuse public vocabularies (schema.org, SKOS, PROV-O, BFO) instead of reinventing.

## When you do not need one

One well-modeled source and a fixed set of questions: direct SQL or a typed schema (JSON Schema, Pydantic, LinkML) is
simpler. NVIDIA's own README says the same ("With one well-modeled source and a fixed set of questions, direct SQL may be
enough"). Reach for an ontology when meaning must be shared and governed across sources, teams and agents.

## Two meanings of "ontology" you will meet

1. **Formal ontology** (OWL, BFO, SNOMED, OBO Foundry): logic-based, reasoner-checkable.
2. **Enterprise semantic layer / "business ontology"** (Palantir Ontology, Microsoft Fabric IQ ontology, Apache Ossie YAML,
   NVIDIA Auto Ontology): concepts bound to tables and metrics, built for analytics and agents, usually not OWL files.
   Both are covered here; [auto-ontology](auto-ontology.md) explains where each fits.

Next: [how to build one](how-to-build.md).
