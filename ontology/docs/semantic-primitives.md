# Semantic primitives

**Semantic primitives** (also "semantic primes", "conceptual primitives") are the proposed smallest building blocks of meaning:
simple concepts that cannot be defined with anything simpler, from which other meanings can be composed.
The idea is old (Leibniz's "alphabet of human thought") and keeps coming back. It matters here because an ontology has
to start *somewhere*: from primitives, from an upper ontology, or from your domain's own terms.

## The main lineages

| Lineage | Who and when | What the primitives are |
| --- | --- | --- |
| **Leibniz** | 17th century | A "characteristica universalis": a universal formal language in which concepts are combined from basic ones, plus a calculus to reason over them. The ancestor of the whole idea |
| **Natural Semantic Metalanguage (NSM)** | Anna Wierzbicka and Cliff Goddard, from the early 1970s | **65 semantic primes** claimed to exist, with the same meaning, in every language. Words are defined by "explications" written only with primes. The set grew from 14 (1972) to 60 (2002) and was reported stable at 65 from 2014; a 2021 paper says only one prime changed since (`mine` replaced `have`) |
| **Conceptual Dependency (CD)** | Roger Schank, 1969 (Stanford, then Yale) | A small set of primitive *acts* (for example ATRANS for transfer of possession, PTRANS for physical movement, MTRANS for mental transfer) so that sentences with the same meaning get one representation, enabling inference. A classic of early AI |
| **Conceptual Semantics** | Ray Jackendoff, from 1976 | Meaning as structures over cognitive categories linked to perception and action; a theory of cognition, not only of words. Decomposition into conceptual elements is central (*Semantics and Cognition*, 1983; *Foundations of Language*, 2002) |
| **Preference Semantics** | Yorick Wilks, early 1970s | Meaning assigned by satisfying "preferences" of words (mostly verbs and adjectives) rather than hard rules, so the most coherent reading wins and odd or metaphorical uses degrade gracefully |

Sources are in [references.md](../references.md). The CD act names come from Wikipedia's summary of Schank's model.
Wilks' work used hand-coded semantic entries (hundreds) in the 1970s. I did not open the primary books, so treat the lineage
table as orientation, not scholarship.

## The 65 NSM primes (English exponents)

| Category | Primes |
| --- | --- |
| Substantives | I, you, someone, people, something/thing, body |
| Relational substantives | kind, part |
| Determiners | this, the same, other/else/another |
| Quantifiers | one, two, some, all, much/many, little/few |
| Evaluators | good, bad |
| Descriptors | big, small |
| Mental predicates | think, know, want, don't want, feel, see, hear |
| Speech | say, words, true |
| Actions, events, movement | do, happen, move |
| Existence, possession | be (somewhere), there is, be (someone/something), (is) mine |
| Life and death | live, die |
| Time | when/time, now, before, after, a long time, a short time, for some time, moment |
| Space | where/place, here, above, below, far, near, side, inside, touch (contact) |
| Logical concepts | not, maybe, can, because, if |
| Intensifier, augmentor | very, more |
| Similarity | like/as/way |

Charts in 20+ languages are on the NSM approach site (linked in references).

A tiny explication, "someone X broke something Y": *someone X did something to Y; because of this, something happened to Y
at the same time; it happened in one moment; because of this, after this Y was not one thing anymore.*
Words built from primes plus a few reusable intermediates ("semantic molecules", for example hands, long, mother) express more complex concepts.

## Primitives vs upper ontologies (different tools, same instinct)

| | Semantic primitives (NSM, CD) | Upper ontologies (BFO, DOLCE, SUMO, gUFO) |
| --- | --- | --- |
| Goal | Define *word meanings* from universal atoms | Give domain ontologies a shared *category backbone* |
| Unit | A concept like WANT, BECAUSE, DO | A category like continuant/occurrent, role, kind |
| Form | Natural-language-like explications | Formal axioms (OWL, first-order logic) |
| Used for | Linguistics, translation, cross-cultural semantics, NLP research | Interoperable domain ontologies, reasoning, data integration |

Both try to bottom out in a small set of basic distinctions. Upper ontologies decide what *kinds of things* exist.
BFO, for example, splits entities into continuants (objects) and occurrents (processes); it is ISO/IEC 21838-2:2021 and is adopted by hundreds of projects,
mostly biomedical, defence and industry. Primitives decide which *meanings* are atomic.
In practice ontology engineers pick an upper ontology (or none) to keep domain models consistent; nobody builds OWL ontologies out of NSM primes.
Where they meet is **definitions**: a plain, non-circular `skos:definition` is close in spirit to an NSM explication.

Upper ontologies to know: **BFO** (small, realist, ISO standard), **DOLCE** (cognitive and linguistic bias), **SUMO** (large, with mappings to WordNet),
**gUFO** (lightweight OWL implementation of the UFO foundational ontology, used with OntoUML). For a business or agent-ops domain,
reusing schema.org, SKOS and PROV-O is usually enough; this kit's example maps to PROV-O with `skos:closeMatch`.

## LLMs and primitives (early, narrow, interesting)

- **DeepNSM / "Towards Universal Semantics with Large Language Models"** (Oregon State, 2025): first study of using LLMs to *generate* NSM explications, with automatic evaluation methods, a dataset and fine-tuned models. Their 1B and 8B models outperform GPT-4o at producing accurate, cross-translatable explications. Code: OSU-STARLAB/DeepNSM (last pushed July 2025).
- **"Semantic Primes as Explanans for Emotion in LLMs"** (Xing, July 2026): tests whether NSM primes act as internal, causal explanations of emotion in four small open models (Llama-1B, Gemma-2B, Gemma-9B, OLMo-7B). Reports the primes are recoverable inside the models and that steering with a prime-based direction controls emotion about three times as strongly and twice as selectively as the best appraisal-based direction on the reference model. Caveats from the paper's own tables: linear composition of prime directions is weak, and only a couple of primes (`feel`, `someone`) are cleanly decodable in context. One author, small models, preprint. Its code link did not resolve when checked.

**What this means for builders:** primitives are a lens, not a tool you install. Practical uses today: (1) write definitions in simple, translatable words;
(2) use NSM-style explications as a check on circular or culture-bound definitions; (3) watch the interpretability work, which might one day give "meaning atoms"
inside models, but it is not production-ready.
