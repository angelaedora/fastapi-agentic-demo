# LLMs and ontologies: how agents use them (and build them)

Three directions, in order of maturity.

## 1. Ontology as grounding for agents (most useful today)

The agent does not guess what "revenue" or "active customer" means; it looks it up.

- **NVIDIA Auto Ontology** serves an ontology through MCP (`search_terms`, `get_term`, `check_answerable`, `ask_question`). `check_answerable` is a good pattern: before answering, ask whether the ontology covers the question, and if not, ask the user instead of guessing.
- **Palantir Ontology MCP** exposes an application's ontology resources as MCP tools to outside agents; **Palantir MCP** lets AI IDEs build on the platform, including ontology setup.
- **Microsoft Fabric IQ ontology (preview)** gives agents concepts, rules and metrics bound to OneLake data.
- **Generic RDF access**: SPARQL MCP servers (see [tools-and-repos](tools-and-repos.md)) let any agent query a triple store or Wikidata-style endpoint.

Pattern: **retrieve terms, then plan, then query, then return the query with the answer** so a human can check it.

## 2. Ontology as extraction schema (text to graph)

Give the LLM a schema so its output is structured and consistent.

| Tool | How the schema is used |
| --- | --- |
| OntoGPT / SPIRES | Walks a LinkML schema one class at a time; grounds names to real ontology IDs; marks ungrounded names with an `AUTO:` prefix instead of inventing IDs |
| LlamaIndex `SchemaLLMPathExtractor` | Schema-guided extraction of entities and relations into a property graph |
| LangChain `LLMGraphTransformer` | Restrict allowed node and relationship types when converting text to graph documents |
| `neo4j-graphrag` and Neo4j LLM Graph Builder | Optional node and relationship schema for extraction into Neo4j |
| Graphiti (Zep) | "Prescribed and learned ontology": entity and edge types as Pydantic models, or learned from data; temporal graph for agent memory |
| Cognee | Custom data models and ontology files to structure agent memory |
| Microsoft GraphRAG | Builds a graph from text for retrieval; prompt-tuning guide for domain adaptation |

Pattern: **schema first, extraction second, validation third.** Validate extracted triples with SHACL (pySHACL) before they enter your graph. This is the same gate pipeline as [how-to-build](how-to-build.md).

## 3. LLMs building ontologies (least reliable, fastest improving)

See [latest-2026](latest-2026.md) and [auto-ontology](auto-ontology.md). One-line summary: drafts yes, trust no. Benchmarks in late 2026 say auto-built ontologies often give no downstream lift and can hurt, expert-verified ones give 8 to 13 points, and coding agents with real tools beat purpose-built builders.

## Practical rules for agent builders

1. **Give the agent executable gates.** `python validate.py` turns "is this ontology good?" into pass/fail the agent can iterate on.
2. **Never let an LLM invent identifiers** for external terms. Ground by lookup or mark as unresolved.
3. **Keep the open-world/closed-world split**: OWL for meaning and inference, SHACL for "must have" rules.
4. **Measure lift.** Same agent, same questions, with and without the ontology.
5. **Version and certify.** A human signs off before an agent is allowed to rely on a term.
6. **Keep it small.** A tiny, correct ontology beats a large, noisy one; context windows and reviewers both have limits.
