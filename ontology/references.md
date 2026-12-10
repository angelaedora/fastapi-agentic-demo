# References

All checked **2026-12-10** unless noted. "Primary" means the authoritative source (spec, paper, vendor docs, or repo). Where a site blocks automated fetches, the entry says so.

## Standards and specs

- OWL 2 Web Ontology Language Document Overview (Second Edition), W3C Recommendation, 11 Dec 2012. Primary. https://www.w3.org/TR/owl2-overview/
- SHACL (Shapes Constraint Language), W3C Recommendation, 20 Jul 2017. Primary. https://www.w3.org/TR/shacl/
- SHACL 1.2 Core, Working Draft, 4 Dec 2026. Primary. https://www.w3.org/TR/shacl12-core/
- SHACL 1.2 Inference Rules, First Public Working Draft announced 17 Sep 2026. Primary. https://www.w3.org/news/2026/first-public-working-draft-shacl-1-2-inference-rules/
- SHACL 1.2 Profiling, FPWD 2 Jul 2026. https://www.w3.org/news/2026/first-public-working-draft-shacl-1-2-profiling/
- SHACL 1.2 User Interfaces, FPWD 26 May 2026. https://www.w3.org/news/2026/first-public-working-draft-shacl-1-2-user-interfaces/
- SHACL 1.2 Core publication history. https://www.w3.org/standards/history/shacl12-core
- W3C standards and drafts list (shows SHACL 1.2, SPARQL 1.2, RDF 1.2 statuses). https://www.w3.org/TR?filter-tr-name=1.2
- RDF 1.2 Concepts and Abstract Data Model, Candidate Recommendation Draft, 16 Nov 2026 (triple terms, directional language-tagged strings). Primary. https://www.w3.org/TR/rdf12-concepts/
- RDF 1.2 Semantics, Candidate Recommendation Draft, 24 Sep 2026. https://www.w3.org/TR/rdf12-semantics/
- SPARQL 1.2 Query Language, Working Draft, 1 Dec 2026. https://www.w3.org/TR/sparql12-query/
- SKOS Reference, W3C Recommendation. https://www.w3.org/TR/skos-reference/
- Basic Formal Ontology (BFO) home page (read with a page fetcher; curl got HTTP 500). https://basic-formal-ontology.org/
- ISO/IEC 21838-2:2021 BFO (summary via Wikipedia; iso.org returned 403 to automated fetch). https://en.wikipedia.org/wiki/Basic_Formal_Ontology
- gUFO: a lightweight implementation of UFO. https://nemo-ufes.github.io/gufo/
- DOLCE (Wikipedia; the LOA project page returned a server error when checked). https://en.wikipedia.org/wiki/Descriptive_Ontology_for_Linguistic_and_Cognitive_Engineering
- SUMO (Wikipedia; ontologyportal.org returned 403 to automated fetch). https://en.wikipedia.org/wiki/Suggested_Upper_Merged_Ontology
- Upper ontology overview. https://en.wikipedia.org/wiki/Upper_ontology
- OBO Foundry principles. https://obofoundry.org/principles/fp-000-summary.html
- schema.org. https://schema.org/
- Apache Ossie (incubating), home page. https://ossie.apache.org/
- Apache Ossie (Incubating): the new name for Open Semantic Interchange, Snowflake blog, 8 Jul 2026 (curl got 403; read through search results). https://www.snowflake.com/en/blog/apache-ossie-open-semantic-interchange-incubator/
- From Alliance to Apache: the next chapter for open semantics, Salesforce, 20 Aug 2026. https://www.salesforce.com/blog/alliance-to-apache-next-chapter-for-open-semantics/
- Ossie converters (includes NVIDIA converter). https://github.com/apache/ossie-converters

## LLM-driven ontology engineering: papers and benchmarks

- OntologyBench: Benchmarking How Agents Construct, Utilize, and Refine Ontologies for Enterprise Data, arXiv 2612.10226, 7 Dec 2026. Primary. https://arxiv.org/abs/2612.10226 (code https://github.com/HKUST-KnowComp/OntologyBench, data https://huggingface.co/datasets/Eason-nuo/OntologyBench)
- AutoOntologyBench: A Task-Grounded Benchmark for Agentic Knowledge Engineering, arXiv 2611.27734, 20 Nov 2026. Primary. https://arxiv.org/html/2611.27734v1 (code https://github.com/VinyehShaw/AutoOntologyBench)
- CQ4OE: A Benchmark for Assessing LLM-Assisted Ontology Generation from Competency Questions, ISWC 2026 (Springer LNCS 17128), arXiv 2609.26029. Primary. https://link.springer.com/chapter/10.1007/978-3-032-42029-9_8 and https://arxiv.org/abs/2609.26029 (code https://github.com/oeg-upm/cq4oe-benchmark)
- Ontology Generation using Large Language Models (Memoryless CQbyCQ and Ontogenia), arXiv 2503.05388, Mar 2025. Primary. https://arxiv.org/abs/2503.05388
- End-to-End Ontology Learning with Large Language Models (OLLM), arXiv 2410.23584, Oct 2024. Primary. https://arxiv.org/abs/2410.23584 (code https://github.com/andylolu2/ollm)
- NeOn-GPT: A Large Language Model-Powered Pipeline for Ontology Learning, ESWC 2024 workshops, Springer chapter online 28 Jan 2025. https://link.springer.com/chapter/10.1007/978-3-031-78952-6_4
- From GPT to Mistral: cross-domain ontology learning with NeOn-GPT (extended pipeline), 2026, via OpenAlex. https://openalex.org/works/W7164460387
- Scaling Ontology Engineering with LLMs: Semantic Alignment and Coverage Evaluation (NeOn-ACE), SEMANTiCS 2026, CEUR Vol-4293, 13 Oct 2026. Primary. https://ceur-ws.org/Vol-4293/paper7.pdf
- OntoLearner: A Modular Python Library for Ontology Learning with LLMs, arXiv 2607.01977, 2 Jul 2026. Primary. https://arxiv.org/abs/2607.01977 (HTML https://arxiv.org/html/2607.01977v1); docs https://ontolearner.readthedocs.io/; releases https://github.com/sciknoworg/OntoLearner/releases
- LLMs4OL 2025 Overview: The 2nd Large Language Models for Ontology Learning Challenge, TIB Open Publishing, 2025. https://oa.tib.eu/renate/handle/123456789/40886
- LLMs4OL 2026 flagship task: end-to-end ontology learning (ISWC 2026). https://sites.google.com/view/llms4ol2026/flagship-task
- SPIRES: Structured prompt interrogation and recursive extraction of semantics, arXiv 2304.02711. https://arxiv.org/abs/2304.02711
- OntoGPT repository and README. https://github.com/monarch-initiative/ontogpt ; releases https://github.com/monarch-initiative/ontogpt/releases

## Auto-ontology and vendor products

- NVIDIA Auto Ontology repository and README (checked via GitHub API and README, 2026-12-10). Primary. https://github.com/NVIDIA/auto-ontology ; eval repo https://github.com/NVIDIA/auto-ontology-eval
- Abhinand20/AUTO-ONTO (small keyphrase-to-ontology project). https://github.com/Abhinand20/AUTO-ONTO
- Palantir, Ontology MCP (Developer Console). Primary. https://palantir.com/docs/foundry/developer-console/ontology-mcp/
- Palantir MCP overview. Primary. https://palantir.com/docs/foundry/palantir-mcp/overview/
- Palantir, Ontology MCP sample architecture. https://palantir.com/docs/foundry/ontology-mcp/sample-architecture/
- Microsoft Learn, What is ontology (preview) in Fabric IQ. Primary. https://learn.microsoft.com/en-us/fabric/iq/ontology/overview
- Microsoft Fabric blog, Introducing Fabric IQ (19 Nov 2025; curl got 403, read through search results). https://blog.fabric.microsoft.com/en-us/blog/introducing-fabric-iq-the-semantic-foundation-for-enterprise-ai

## Agent and knowledge-graph tooling

- Microsoft GraphRAG. https://github.com/microsoft/graphrag ; docs https://microsoft.github.io/graphrag/
- LlamaIndex. https://github.com/run-llama/llama_index ; docs https://docs.llamaindex.ai/en/stable/
- LangChain. https://github.com/langchain-ai/langchain ; docs https://python.langchain.com/docs/
- neo4j-graphrag for Python. https://github.com/neo4j/neo4j-graphrag-python
- Neo4j LLM Graph Builder. https://github.com/neo4j-labs/llm-graph-builder ; https://neo4j.com/labs/genai-ecosystem/llm-graph-builder/
- Graphiti. https://github.com/getzep/graphiti
- Cognee. https://github.com/topoteretes/cognee ; ontology support guide https://docs.cognee.ai/guides/ontology-support
- LinkML. https://linkml.io/ and https://github.com/linkml/linkml
- MCP servers: https://github.com/sbl-sdsc/mcp-okn , https://github.com/sbl-sdsc/mcp-proto-okn , https://github.com/kludge-works/mcp-server-rdf , https://github.com/QuentinCody/wikidata-sparql-mcp-server

## Classic tooling

- Protégé. https://protege.stanford.edu/ ; releases https://github.com/protegeproject/protege-distribution/tags
- ROBOT. https://robot.obolibrary.org/ ; https://github.com/ontodev/robot
- Ontology Development Kit. https://github.com/INCATools/ontology-development-kit
- HermiT. https://www.cs.ox.ac.uk/isg/tools/HermiT/
- ELK. https://github.com/liveontologies/elk-reasoner
- OWL API. https://github.com/owlcs/owlapi
- owlready2. https://owlready2.readthedocs.io/
- pySHACL. https://github.com/RDFLib/pySHACL
- OWL-RL. https://github.com/RDFLib/OWL-RL
- Oxigraph. https://github.com/oxigraph/oxigraph

## Semantic primitives

- Wierzbicka, A. "Semantic Primitives", fifty years later. Russian Journal of Linguistics 25(2), 2021. Primary. https://doi.org/10.22363/2687-0088-2021-25-2-317-342 (doi.org returned a server error to automated fetch; text was read through search results)
- Natural semantic metalanguage (list of the 65 primes, history, explications, molecules). https://en.wikipedia.org/wiki/Semantic_prime
- NSM approach site, resources (charts of primes in many languages). https://nsm-approach.net/resources (returned HTTP 406 to curl; read through search results)
- Conceptual dependency theory (Schank, 1969). https://en.wikipedia.org/wiki/Conceptual_dependency_theory
- Conceptual semantics (Jackendoff). https://en.wikipedia.org/wiki/Conceptual_semantics ; Ray Jackendoff https://en.wikipedia.org/wiki/Ray_Jackendoff
- Yorick Wilks and Preference Semantics. https://en.wikipedia.org/wiki/Yorick_Wilks
- Characteristica universalis (Leibniz). https://en.wikipedia.org/wiki/Characteristica_universalis
- Towards Universal Semantics with Large Language Models (DeepNSM), arXiv 2505.11764, May 2025. Primary. https://arxiv.org/abs/2505.11764 ; code https://github.com/OSU-STARLAB/DeepNSM
- Semantic Primes as Explanans for Emotion in Large Language Models, arXiv 2607.18691, 21 Jul 2026. Primary. https://arxiv.org/abs/2607.18691

## Not verified, so not relied on

- Public code for NeOn-GPT.
- `github.com/fxing79/pcs` (code link from the 2607.18691 paper): did not resolve.
- NVIDIA's #1 claims on the BIRD-Interact and BEAVER leaderboards: self-reported in its README, not independently checked.
- Primary texts by Schank, Jackendoff, Wilks and Leibniz were not opened; the lineage notes rely on the secondary sources above.
