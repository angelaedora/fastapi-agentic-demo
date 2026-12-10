# What is new (2025 to December 2026)

Checked 2026-12-10. Sources and dates are in [references.md](../references.md). Things I could not verify are listed at the end.

## 1. The big shift: ontologies are now built by agents, and judged by downstream results

Two years ago the question was "can an LLM write an OWL file?". The 2026 question is "does the ontology an agent built
make other agents better, and by how much?". Three new benchmarks answer it, and they agree.

| Benchmark | What it tests | Headline result |
| --- | --- | --- |
| **OntologyBench** (HKUST, arXiv 2612.10226, 7 Dec 2026) | Agents build, use and repair an enterprise-data ontology (109 data units, 311 audited questions) | Human-verified gold ontologies lift every solver by 8.2 to 13.2 points. Auto-built ones score at most 0.59 objectively, give no significant downstream gain, and can hurt (negative transfer). General coding agents beat dedicated ontology builders |
| **AutoOntologyBench** (arXiv 2611.27734, Nov 2026) | 19,947 tasks from 18 knowledge sources; nine frontier-model agents | Agent-built ontologies on top of retrieval add 6.1 points of task success, but trail an expert-derived reference by 13.0 |
| **CQ4OE** (ISWC 2026) | LLM ontology generation from competency questions, 6 gold ontologies, 9 LLMs | LLMs recover explicit vocabulary terms more reliably than they create ontologies; property modeling, hierarchy and axioms are the weak spots |

Read together: **LLM drafts are useful, not trustworthy, and human-certified ontologies still win.** That is why the
pipeline in [how-to-build](how-to-build.md) is "draft, then gate, then certify".

Also relevant: the **LLMs4OL** community challenge runs yearly at ISWC. The 2025 overview reports hybrid pipelines
(commercial LLMs plus domain-tuned embeddings and fine-tuning) did best; the 2026 flagship task is end-to-end ontology
learning from raw text (types, terms, typing, taxonomy, non-taxonomic relations).

## 2. Libraries and pipelines worth knowing

- **OntoLearner** (TIB, MIT licence, arXiv 2607.01977): modular Python library for ontology learning with LLMs. Releases 180 ontologies in 22 domains as benchmark datasets for tasks like term typing, taxonomy discovery, non-taxonomic relations and Text2Onto. Latest release v1.6.1 on 2026-09-03. Verified real and active.
- **NeOn-GPT** (ESWC 2024, extended 2026): an LLM pipeline that follows the NeOn methodology: requirements, competency questions,
  conceptualisation, formal modelling, population, documentation, then automated verification and repair with third-party tools.
  The extended version adds an explicit ontology-reuse step and was evaluated in four domains with GPT-4o, Mistral, Llama-4 and DeepSeek.
  Verified (papers exist). I did not find a public code repository, so treat it as a method to copy, not a tool to install.
- **NeOn-ACE** (SEMANTiCS 2026 poster): extends NeOn-GPT with LLM-assisted alignment to reference ontologies and iterative coverage checks against regulatory competency questions (worked example: EU AI Act Annex IV).
- **Ontogenia / Memoryless CQbyCQ** (arXiv 2503.05388): prompting methods that go from user stories and competency questions to OWL drafts. With o1-preview, Ontogenia beat novice ontology engineers on modelling ability, but with common mistakes and variable quality.
- **OLLM** (arXiv 2410.23584): fine-tunes an LLM to build the taxonomic backbone of an ontology end to end.
- **OntoGPT / SPIRES** (Monarch Initiative): extracts structured data from text into a LinkML schema and grounds identifiers against real ontologies; bundled Agent Skills let coding agents call it. Release v1.2.0 on 2026-09-09.

## 3. Standards (what is final, what is moving)

| Standard | Status on 2026-12-10 |
| --- | --- |
| OWL 2 (Second Edition) | W3C Recommendation, 2012. Stable |
| SHACL 1.0 | W3C Recommendation, 2017. This is what pySHACL implements |
| SHACL 1.2 (Core, Node Expressions, SPARQL-Related Features, Inference Rules, Profiling, User Interfaces) | Working Drafts. Core updated 4 Dec 2026. Inference Rules first published 17 Sep 2026, updated 9 Dec 2026 |
| RDF 1.2 (Concepts, Semantics, Turtle, ...) | Candidate Recommendation Drafts. Adds **triple terms** (an RDF triple used as the object of another triple, the standardised descendant of RDF-star) and directional language-tagged strings |
| SPARQL 1.2 (Query, Update, Protocol, ...) | Working Drafts |
| ISO/IEC 21838-2:2021 (BFO) | Published ISO standard for the Basic Formal Ontology top-level ontology |
| Apache Ossie (incubating), formerly Open Semantic Interchange | Open YAML format to exchange semantic models (datasets, fields, metrics, relationships) between BI, analytics and AI tools. In the Apache incubator; the spec version in its homepage example is `0.3.0.dev0`. Not an RDF/OWL standard |

Practical takeaway: build on OWL 2 and SHACL 1.0 today (tools are mature). Watch SHACL 1.2 and RDF 1.2, but do not depend on drafts in production.

## 4. Vendor and platform products

- **NVIDIA Auto Ontology** (Apache-2.0, created April 2026): drafts a business ontology from schemas, metadata and query history, then serves it to agents via MCP, CLI and API. See [auto-ontology](auto-ontology.md).
- **Palantir**: the Ontology is the core of Foundry and AIP. **Ontology MCP** exposes your application's ontology resources as MCP tools for external agents (a Developer Console feature; its API endpoint is marked preview). **Palantir MCP** lets AI IDEs and agents build and edit applications on the platform, including ontology configuration.
- **Microsoft Fabric IQ ontology (preview)**: business concepts, properties, relationships, rules and metrics bound to OneLake data. Can be generated from Power BI semantic models. The "old experience" retires on 2027-01-31; the new experience is the default.
- **Apache Ossie**: see the table above; NVIDIA Auto Ontology imports and exports it through an official converter.

## 5. Agents plus ontologies: MCP servers

MCP lets an agent call ontology and knowledge-graph tools instead of stuffing definitions into a prompt.
Verified examples (small or beta, except the vendors): NVIDIA Auto Ontology's MCP server (term search, answerability check, question answering),
Palantir Ontology MCP, `sbl-sdsc/mcp-okn` (30+ knowledge graphs, SPARQL, ontology-driven query expansion; beta),
`kludgeworks/mcp-server-rdf` (generic SPARQL over RDF stores, stdio or HTTP), and `QuentinCody/wikidata-sparql-mcp-server`.
Details and last-activity dates: [tools-and-repos](tools-and-repos.md).

## 6. Semantic primitives meet LLMs

Two recent papers link Natural Semantic Metalanguage primes to LLMs: DeepNSM (LLMs write NSM "explications", 2025) and a July 2026
interpretability study of primes as explanations of emotion in LLMs. Early and narrow; see [semantic-primitives](semantic-primitives.md).

## Could not verify (left out on purpose)

- A code repository for NeOn-GPT.
- The code link in the July 2026 NSM-emotion paper (`github.com/fxing79/pcs`) did not resolve when checked.
- Any claim that SHACL 1.2 or SPARQL 1.2 is a final Recommendation: they are not, as of today.
