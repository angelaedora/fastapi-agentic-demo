# Semantic ontologies: a portable reference kit

What ontologies are, how to build one today (by hand and with LLM agents), whether "auto-ontology" is real,
and what "semantic primitives" means. Plus a tiny working example with a one-command validator.

Last researched: **2026-12-10**. Every claim links to a source in [references.md](references.md).
This folder is self-contained. To reuse it in another repo, read [PORTING.md](PORTING.md).

## The build pipeline in one picture

```mermaid
flowchart LR
  A[1. Scope and<br/>competency questions] --> B[2. Reuse<br/>schema.org, BFO, SKOS, PROV...]
  B --> C[3. Draft classes,<br/>properties, definitions<br/>human or LLM agent]
  C --> D{{Gate 1-2: parses<br/>and lints}}
  D --> E{{Gate 3: reasoner<br/>consistent}}
  E --> F{{Gate 4: SHACL<br/>shapes on sample data}}
  F --> G{{Gate 5: competency<br/>questions answer}}
  G --> H[5. Human review<br/>and certify]
  H --> I[6. Publish and serve<br/>files, SPARQL, MCP]
  I -. feedback from agents<br/>and users .-> A
  D -. fail .-> C
  E -. fail .-> C
  F -. fail .-> C
  G -. fail .-> C
```

The gates are code, not opinion. That is what lets an LLM draft quickly without you trusting it blindly.

## Start here

1. **New to the idea?** Read [what-is-an-ontology](docs/what-is-an-ontology.md) (10 minutes).
2. **Want to build one?** Read [how-to-build](docs/how-to-build.md), then run the example below.
3. **Wondering about "auto-ontology"?** Read [auto-ontology](docs/auto-ontology.md). Short answer: yes, there is one literally
   named that (NVIDIA), it drafts the first version, and experts still certify it.
4. **Using it with agents?** Read [llms-and-ontologies](docs/llms-and-ontologies.md).
5. **"Semantic primitives"?** Read [semantic-primitives](docs/semantic-primitives.md).
6. **What changed lately?** [latest-2026](docs/latest-2026.md). **Tools list:** [tools-and-repos](docs/tools-and-repos.md).

## Run the example (one command)

```bash
cd ontology            # this folder
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python validate.py          # or: make validate
# optional full DL reasoning with HermiT (needs Java 11+): .venv/bin/python validate.py --hermit
```

It checks: Turtle parses, every term has a label and definition, the data is consistent under OWL 2 RL reasoning,
SHACL shapes pass on `example/data/valid.ttl`, bad data is rejected (negative tests), and six competency questions
(SPARQL) return what they should after inference.

## Contents

| Path | What it is |
| --- | --- |
| [docs/what-is-an-ontology.md](docs/what-is-an-ontology.md) | Plain-language intro, ontology vs schema vs knowledge graph |
| [docs/latest-2026.md](docs/latest-2026.md) | What is new in 2025-2026: standards, benchmarks, vendors, MCP |
| [docs/how-to-build.md](docs/how-to-build.md) | Step-by-step, classic and LLM/agent-assisted, with quality gates |
| [docs/auto-ontology.md](docs/auto-ontology.md) | Automatic ontology generation: tools, evidence, limits |
| [docs/semantic-primitives.md](docs/semantic-primitives.md) | Primes and primitives, lineages, link to upper ontologies and LLMs |
| [docs/llms-and-ontologies.md](docs/llms-and-ontologies.md) | How LLMs and agents consume and produce ontologies |
| [docs/tools-and-repos.md](docs/tools-and-repos.md) | Table of tools with link, maturity and last activity |
| [references.md](references.md) | Every source, with date checked |
| [example/](example/) | Ontology, SHACL shapes, sample data, competency questions |
| [validate.py](validate.py), [Makefile](Makefile), [requirements.txt](requirements.txt) | The validator |
| [PORTING.md](PORTING.md) | Three ways to drop this into another repo, plus CI |
| [AGENTS.snippet.md](AGENTS.snippet.md), [skills/](skills/ontology-engineering/SKILL.md) | Paste-in rules and a skill so agents extend it safely |

License: MIT (code and docs). See [LICENSE](LICENSE).
