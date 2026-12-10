# Tools and repos

Checked 2026-12-10. "Last push" is the date of the most recent push to the default branch (GitHub API) or the latest release where noted.
"Maturity" is my judgement from age, releases and activity: **mature** (years, stable), **active** (shipping now), **research** (paper code, expect rough edges), **beta/preview** (vendor says so), **stale** (no push for a year or more).
Stars are left out on purpose; they say little here.

## Build and edit ontologies (classic)

| Name | What it does | Link | License | Last push | Maturity |
| --- | --- | --- | --- | --- | --- |
| Protégé | Desktop ontology editor. Latest stable 5.6.9 (2026-03-07); 6.0.0-alpha-1 tagged 2026-09-28 | [protegeproject/protege](https://github.com/protegeproject/protege) | see repo | 2026-11-27 | mature |
| ROBOT | Command-line ontology ops: merge, reason, report, verify, release | [ontodev/robot](https://github.com/ontodev/robot) | BSD-3-Clause | 2026-12-03 (v1.9.11 on 2026-10-01) | mature |
| Ontology Development Kit (ODK) | Docker toolkit and templates for ontology repos with CI | [INCATools/ontology-development-kit](https://github.com/INCATools/ontology-development-kit) | BSD-3-Clause | 2026-12-08 | mature |
| OWL API | Java library that most OWL tools sit on | [owlcs/owlapi](https://github.com/owlcs/owlapi) | see repo | 2026-11-28 | mature |
| HermiT | Full OWL 2 DL reasoner (Java); used here via owlready2 | [HermiT](https://www.cs.ox.ac.uk/isg/tools/HermiT/) | see site | n/a | mature |
| ELK | Fast OWL 2 EL reasoner (Java) | [liveontologies/elk-reasoner](https://github.com/liveontologies/elk-reasoner) | Apache-2.0 | 2026-06-13 | mature |
| owlready2 | Python OWL access; bundles HermiT launcher (needs Java) | [docs](https://owlready2.readthedocs.io/) (PyPI 0.51) | see PyPI | n/a | mature |
| rdflib | Python RDF library (parse, query SPARQL) | [RDFLib/rdflib](https://github.com/RDFLib/rdflib) | BSD-3-Clause | 2026-12-09 | mature |
| pySHACL | Python SHACL validator (SHACL 1.0) | [RDFLib/pySHACL](https://github.com/RDFLib/pySHACL) | Apache-2.0 | 2026-10-28 (v0.40.2) | mature |
| OWL-RL | Pure-Python OWL 2 RL reasoner | [RDFLib/OWL-RL](https://github.com/RDFLib/OWL-RL) | see repo | 2026-10-30 | mature, limited profile |
| LinkML | Schema language that generates JSON Schema, OWL, SHACL, Python | [linkml/linkml](https://github.com/linkml/linkml) | Apache-2.0 | 2026-12-09 | active |
| Oxigraph | Fast RDF triple store with SPARQL (Rust, Python bindings) | [oxigraph/oxigraph](https://github.com/oxigraph/oxigraph) | Apache-2.0 | 2026-12-09 | active |
| BFO | Basic Formal Ontology, ISO/IEC 21838-2 upper ontology | [BFO-ontology/BFO](https://github.com/BFO-ontology/BFO), [site](https://basic-formal-ontology.org/) | CC-BY-4.0 | 2024-01-30 | mature (stable by design) |

## Automatic and LLM-assisted ontology building

| Name | What it does | Link | License | Last push | Maturity |
| --- | --- | --- | --- | --- | --- |
| **NVIDIA Auto Ontology** | Drafts a business-data ontology from schemas and query history; MCP/CLI/API; Ossie import/export | [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) | Apache-2.0 | 2026-12-09 (v1.4.0) | active, young (created 2026-04) |
| auto-ontology-eval | NVIDIA's evaluation and seed-data repo for the above | [NVIDIA/auto-ontology-eval](https://github.com/NVIDIA/auto-ontology-eval) | see repo | 2026-12-09 | active |
| OntoLearner | LLM ontology-learning library and benchmark datasets | [sciknoworg/OntoLearner](https://github.com/sciknoworg/OntoLearner) | MIT | 2026-12-08 (v1.6.1, 2026-09-03) | active, research |
| OntoGPT / SPIRES | LLM extraction into LinkML schemas, grounded to ontologies; bundled agent skills | [monarch-initiative/ontogpt](https://github.com/monarch-initiative/ontogpt) | BSD-3-Clause | 2026-11-23 (v1.2.0, 2026-09-09) | active |
| OLLM | Fine-tuned LLM for building ontology taxonomies end to end | [andylolu2/ollm](https://github.com/andylolu2/ollm) | Apache-2.0 | 2024-11-06 | research, stale |
| AUTO-ONTO | Keyphrases from text to a simple ontology | [Abhinand20/AUTO-ONTO](https://github.com/Abhinand20/AUTO-ONTO) | none listed | 2023-03-13 | stale, small |
| NeOn-GPT / NeOn-ACE | Method papers (no public code found) | [paper](https://link.springer.com/chapter/10.1007/978-3-031-78952-6_4), [extended](https://openalex.org/works/W7164460387), [NeOn-ACE](https://ceur-ws.org/Vol-4293/paper7.pdf) | n/a | n/a | research |

## Benchmarks

| Name | What it measures | Link | License | Last push | Maturity |
| --- | --- | --- | --- | --- | --- |
| OntologyBench | Agents building, using, repairing enterprise-data ontologies | [HKUST-KnowComp/OntologyBench](https://github.com/HKUST-KnowComp/OntologyBench), [data](https://huggingface.co/datasets/Eason-nuo/OntologyBench) | see repo | 2026-12-07 | research, new |
| AutoOntologyBench | Downstream task success of agent-built ontologies | [VinyehShaw/AutoOntologyBench](https://github.com/VinyehShaw/AutoOntologyBench) | Apache-2.0 | 2026-11-27 | research, new |
| CQ4OE | LLM ontology generation from competency questions | [oeg-upm/cq4oe-benchmark](https://github.com/oeg-upm/cq4oe-benchmark) | Apache-2.0 | 2026-12-01 | research, new |
| LLMs4OL challenge | Yearly shared task at ISWC (2026 flagship: end-to-end learning from text) | [2026 flagship task](https://sites.google.com/view/llms4ol2026/flagship-task) | n/a | n/a | community event |

## Agents plus knowledge graphs and ontologies

| Name | What it does | Link | License | Last push | Maturity |
| --- | --- | --- | --- | --- | --- |
| Microsoft GraphRAG | Text to knowledge graph for retrieval | [microsoft/graphrag](https://github.com/microsoft/graphrag) | MIT | 2026-12-08 (v3.3.0, 2026-10-08) | active |
| LlamaIndex | Property-graph indexing, including schema-guided extraction | [run-llama/llama_index](https://github.com/run-llama/llama_index) | MIT | 2026-12-08 | active |
| neo4j-graphrag | Neo4j GraphRAG Python package, KG pipelines with schema | [neo4j/neo4j-graphrag-python](https://github.com/neo4j/neo4j-graphrag-python) | see repo | 2026-12-09 | active |
| Neo4j LLM Graph Builder | UI to turn documents into a Neo4j graph, optional custom schema | [neo4j-labs/llm-graph-builder](https://github.com/neo4j-labs/llm-graph-builder) | Apache-2.0 | 2026-12-09 | active (labs) |
| LangChain | `LLMGraphTransformer` for text to graph with allowed types | [langchain-ai/langchain](https://github.com/langchain-ai/langchain) | MIT | 2026-12-09 | active |
| Graphiti (Zep) | Temporal knowledge graph for agent memory; prescribed or learned types | [getzep/graphiti](https://github.com/getzep/graphiti) | Apache-2.0 | 2026-12-09 | active |
| Cognee | Agent memory with custom data models and ontology files | [topoteretes/cognee](https://github.com/topoteretes/cognee) | Apache-2.0 | 2026-12-09 | active |

## MCP servers for ontologies and RDF

| Name | What it does | Link | License | Last push | Maturity |
| --- | --- | --- | --- | --- | --- |
| Auto Ontology MCP | Read-only ontology tools: search terms, check answerability, ask question | inside [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) (`mcp/`) | Apache-2.0 | 2026-12-09 | active |
| Palantir Ontology MCP | Exposes an application's ontology as MCP tools (Foundry Developer Console) | [docs](https://palantir.com/docs/foundry/developer-console/ontology-mcp/) | commercial | docs updated Nov-Dec 2026 | vendor; API marked preview |
| Palantir MCP | Lets AI IDEs and agents build on Foundry, including ontology | [docs](https://palantir.com/docs/foundry/palantir-mcp/overview/) | commercial | docs updated 2026-12-08 | vendor |
| mcp-okn | 30+ Proto-OKN knowledge graphs, SPARQL, ontology-driven query expansion | [sbl-sdsc/mcp-okn](https://github.com/sbl-sdsc/mcp-okn) | BSD-3-Clause | 2026-12-04 | beta |
| sparql-mcp | Spring Boot MCP server that runs SPARQL against RDF backends | [kludgeworks/mcp-server-rdf](https://github.com/kludge-works/mcp-server-rdf) | Apache-2.0 | 2026-12-05 | small, active |
| Wikidata SPARQL MCP | One `sparql_query` tool against Wikidata (Cloudflare Workers) | [QuentinCody/wikidata-sparql-mcp-server](https://github.com/QuentinCody/wikidata-sparql-mcp-server) | none listed | 2026-06-19 | small, quiet |

## Semantic layers and interchange

| Name | What it does | Link | License | Last push | Maturity |
| --- | --- | --- | --- | --- | --- |
| Apache Ossie (incubating) | YAML standard for exchanging semantic models between BI, analytics and AI tools | [ossie.apache.org](https://ossie.apache.org/), [converters](https://github.com/apache/ossie-converters) | Apache-2.0 | 2026-12-09 | incubating, spec still `0.x` |
| Microsoft Fabric IQ ontology | Business ontology bound to OneLake data; generate from Power BI models | [docs](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview) | commercial | docs updated 2026-10 | preview; old experience retires 2027-01-31 |
| Palantir Ontology | Core object/link/action model of Foundry and AIP | [docs](https://palantir.com/docs/foundry/developer-console/ontology-mcp/) | commercial | n/a | mature (vendor) |

## Semantic primitives resources

| Name | What it is | Link | Maturity |
| --- | --- | --- | --- |
| NSM approach site | Charts of the 65 primes in many languages, papers | [nsm-approach.net](https://nsm-approach.net/resources) | mature scholarly resource |
| DeepNSM | Code for generating NSM explications with LLMs | [OSU-STARLAB/DeepNSM](https://github.com/OSU-STARLAB/DeepNSM) (last push 2025-07-02, license not stated by GitHub) | research, quiet |
