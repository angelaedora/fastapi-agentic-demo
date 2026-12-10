# How to build an ontology (classic and agent-assisted)

One pipeline, two ways to do each step. Every step ends in a **gate** you can run. The example in [../example/](../example/)
shows the shape of each artifact; `python validate.py` runs all gates.

```mermaid
flowchart TD
  S1[1 Scope: purpose, users, 5-20 competency questions] --> S2[2 Reuse: pick vocabularies and an upper ontology]
  S2 --> S3[3 Model: classes, properties, axioms, definitions]
  S3 --> S4[4 Shapes: SHACL rules for what data must contain]
  S4 --> S5[5 Sample data: valid and deliberately invalid]
  S5 --> G{Run gates}
  G -->|fail| S3
  G -->|pass| S6[6 Review and certify]
  S6 --> S7[7 Publish, version, serve]
  S7 --> S8[8 Maintain: drift checks and new questions]
```

## Step 1. Scope with competency questions

Write the questions the ontology must answer, in plain words ("Which artifacts have not passed a quality gate?"). These are your requirements and your tests.
- Classic: workshop with domain experts; 5 to 20 questions is plenty.
- Agent-assisted: give the LLM your user stories or documents and ask it to propose questions, then **you** prune them. Methods and papers: NeOn-GPT, CQ4OE ([latest-2026](latest-2026.md)).
- Gate: each question becomes a `.rq` SPARQL file with an expected result (see `example/competency-questions/`).

## Step 2. Reuse before you invent

Search for existing vocabularies: schema.org, SKOS (labels, definitions, mappings), PROV-O (who did what), Dublin Core, domain ontologies from the OBO Foundry, and an upper ontology if you need rigour ([semantic-primitives](semantic-primitives.md)). Map with `skos:closeMatch` / `skos:exactMatch` rather than copying.
- Agent-assisted: LLMs are good at *finding candidate terms to reuse* and bad at remembering real IRIs. Make them look terms up (OntoGPT grounds names against real ontologies and marks failures instead of guessing).
- Gate: no invented IRIs for external terms; every reused term resolves.

## Step 3. Model

Start small: classes, a subclass tree, object and datatype properties with domain and range, and a **definition for every term**. Add disjointness and inverse axioms where they are true. Resist adding axioms "just in case": every axiom is something a reasoner can contradict.
- Classic tools: Protégé (desktop editor); ROBOT and the Ontology Development Kit for command-line builds and releases.
- Agent-assisted: ask the agent for Turtle, one module at a time, from your competency questions. Reported failure modes: weak property modelling, hierarchies and axioms (CQ4OE), repeated or superfluous elements (Ontogenia paper).
- Gates 1 and 2: it **parses**, and a **lint** passes (labels and definitions on every term).

## Step 4. Shapes (SHACL)

Write the "must have" rules: required properties, cardinalities, datatypes, allowed classes. OWL will not enforce these (open world), SHACL will.
- Gate 4: `valid.ttl` conforms; `invalid-shacl.ttl` **must fail**. A shape that never fails is not a test.

## Step 5. Sample data, valid and invalid

Keep a small valid data file that exercises every class and property, and one invalid file per rule you care about. The invalid files are your regression tests.

## Step 6. Run the gates

| Gate | Tool | Catches |
| --- | --- | --- |
| 1 Syntax | rdflib (or ROBOT) | Typos, broken IRIs, bad Turtle |
| 2 Lint | SPARQL over the ontology (or ROBOT `report`) | Missing labels and definitions |
| 3 Reasoner | OWL-RL (pure Python, in this kit) or HermiT/ELK (Java; `--hermit`) | Contradictions, unsatisfiable classes, wrong inferences |
| 4 SHACL | pySHACL | Missing or malformed data |
| 5 Competency questions | rdflib SPARQL after inference | "It parses but cannot answer what we built it for" |

Honest limits of this kit: OWL-RL is a subset of OWL 2 DL and only catches what that profile can derive (here, disjointness violations). Use `--hermit` (full DL reasoning through owlready2) in CI; the bundled workflow does. ROBOT's `report` and `verify` give a richer, ontology-specific quality check when you move to Java tooling.

## Step 7. Review and certify

A named human reads every definition and axiom the agent wrote, and signs off. This is the step the benchmarks say you cannot skip: expert-certified ontologies improved agents by 8 to 13 points, auto-built ones did not reliably ([latest-2026](latest-2026.md)).
- Record who certified what and when (`dcterms:modified`, `owl:versionInfo`, or a certification field if your platform has one, as NVIDIA Auto Ontology does).

## Step 8. Publish, version, serve

- Files in git with tagged releases; add `owl:versionInfo`. CI runs the gates on every pull request.
- Serve: a triple store with SPARQL, or an MCP server so agents query it ([llms-and-ontologies](llms-and-ontologies.md)).
- Maintain: feed unanswered user questions back as new competency questions. That is the loop in the README diagram.

## The agent-assisted loop, concretely

1. Agent reads competency questions and reusable vocabularies.
2. Agent drafts or edits `ontology.ttl`, `shapes.ttl`, data and `.rq` files.
3. Agent runs `python validate.py`, reads the failures, fixes, repeats (cap the loop; three rounds is usually enough).
4. Agent opens a pull request. CI re-runs the gates. A human reviews definitions and axioms.

[../AGENTS.snippet.md](../AGENTS.snippet.md) and [../skills/ontology-engineering/SKILL.md](../skills/ontology-engineering/SKILL.md) encode exactly this for coding agents.
