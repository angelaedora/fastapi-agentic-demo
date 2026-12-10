# Auto-ontology: does it exist, and does it work?

Checked 2026-12-10. Short answers:

- **Is there something literally called auto-ontology?** Yes: [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) ("NVIDIA Auto Ontology"), Apache-2.0, created 2026-04-27. Latest release v1.4.0 on 2026-12-09, about 19.8k stars.
  A different, small project, [Abhinand20/AUTO-ONTO](https://github.com/Abhinand20/AUTO-ONTO), extracts keyphrases from text and generates an ontology; not comparable.
- **Does fully automatic ontology generation work?** It produces useful *first drafts*. The 2026 benchmarks say the drafts do not reliably help agents until experts correct them. NVIDIA's own README says the same.

## What NVIDIA Auto Ontology actually is

Not an OWL tool. It is a **business-data ontology (semantic layer) generator** for text-to-SQL agents.

| | |
| --- | --- |
| Input | Database catalogs: tables, columns, keys, views, query history (11 connectors) |
| Draft step | Per table: profile values with SQL; a model finds foreign-key candidates and junction tables, writes column descriptions, names the terms. Across tables: groups schema copies into "term families", links foreign keys, keeps an inferred link only if the data confirms it |
| Output | Terms (concepts with descriptions and synonyms), column mappings, relationships (joins), reviewed SQL "metrics", lineage, certification flags. Stored in Postgres + pgvector. Import/export as Apache Ossie YAML |
| Serve | Web UI, REST API, and a read-only **MCP server** (tools such as `search_terms`, `get_term`, `check_answerable`, `ask_question`) |
| Human step | "The *Auto* in the name covers the first draft. Expert edits and certification remain essential" (README). Experts certify names, descriptions and attributes |
| Claims | #1 on the BIRD-Interact and BEAVER text-to-SQL leaderboards (self-reported in its README; I did not independently check the leaderboards) |
| Run it | Docker Compose, Postgres, `uv`, and an NVIDIA API key (the quickstart uses the Wide World Importers sample database) |

When it fits: many sources with conflicting definitions, ambiguous questions, agents that need governed meaning. When it does not: one clean database and a fixed question set (NVIDIA says direct SQL may be enough).

## The honest evidence on "auto"

| Study | Finding |
| --- | --- |
| OntologyBench (Dec 2026) | Auto-built ontologies reach at most 0.59 objective quality, give **no significant downstream gain**, and cause negative transfer when physical quality or join precision is low (over a third of the gap to gold). Human-verified gold ontologies help every solver by 8.2 to 13.2 points. **Coding agents beat dedicated builders** because they can write code to parse files and check data invariants |
| AutoOntologyBench (Nov 2026) | Agent-built ontologies add 6.1 points over retrieval alone, 13.0 below an expert reference. Autonomous knowledge acquisition is named the bottleneck |
| CQ4OE (ISWC 2026) | LLMs are better at proposing vocabulary than building structure: weak on properties, hierarchy, axioms |
| Ontogenia (2025) | o1-preview with a structured prompt beat novice ontology engineers, with common mistakes and variable quality |
| LLMs4OL 2025 overview | Hybrid pipelines (commercial LLM + domain-tuned embeddings + fine-tuning) did best; RAG and ensembling mattered |

Reading across them: automation is strong at **recall** (finding candidate terms, columns, relations) and weak at **precision and judgment** (correct hierarchy, business rules, what "active customer" means). Treat output as a pull request, not as truth.

## Options by situation

| You have | Try | Notes |
| --- | --- | --- |
| Relational databases and analytics agents | [NVIDIA Auto Ontology](https://github.com/NVIDIA/auto-ontology) | Closest to a product. Apache-2.0, MCP, Ossie export |
| Documents or text, and you want OWL-ish structure | [OntoLearner](https://github.com/sciknoworg/OntoLearner), the NeOn-GPT method, Ontogenia prompts | Research-grade; use for drafts and benchmarks |
| Text to a *fixed* schema with real ontology IDs | [OntoGPT / SPIRES](https://github.com/monarch-initiative/ontogpt) | Not auto-ontology: it fills a schema you define, grounds IDs, and marks ungrounded ones instead of guessing |
| Text to a graph for agent memory | [Graphiti](https://github.com/getzep/graphiti), [Cognee](https://github.com/topoteretes/cognee) | Prescribed types (Pydantic models or an ontology file) or learned types |
| A Power BI estate | Microsoft Fabric IQ ontology (preview) | Can generate an ontology from semantic models |
| Any of the above, plus a coding agent | The pipeline in [how-to-build](how-to-build.md) | OntologyBench says coding agents beat dedicated builders. Give yours the gates |

## A safe recipe for "auto"

1. Let the tool or agent draft.
2. Run the gates: parse, lint, reasoner, SHACL, competency questions (`python validate.py`).
3. Measure **lift**: same agent, same questions, with and without the ontology (NVIDIA's advice: judge an ontology by the lift it gives answers). Build a small expert-verified question set first.
4. Experts certify; only certified terms are served.
5. Feed failures back as new competency questions.

If step 3 shows no lift, the ontology is not ready. OntologyBench shows a bad one can make results worse.
