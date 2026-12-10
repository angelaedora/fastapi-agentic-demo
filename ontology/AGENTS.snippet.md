## Ontology work (paste into AGENTS.md; change `ontology/` if you renamed the folder)

The ontology kit lives in `ontology/`. Rules for any agent that edits it:

- **Validate before you claim done.** Run `cd ontology && python validate.py` (add `--hermit` if Java is available). It must print `OK: all gates passed`. Paste the tail of the output in your PR.
- **Competency questions first.** A new class or property must be justified by a `.rq` file in `example/competency-questions/` (or your domain folder) with `# CQ:` and `# expect:` lines. No question, no term.
- **Every term gets `rdfs:label` and `skos:definition`.** Definitions must be plain, non-circular sentences.
- **Reuse before inventing.** Map to schema.org, SKOS, PROV-O, or an upper ontology with `skos:closeMatch` / `skos:exactMatch`. Never make up IRIs for external terms; look them up or leave them out.
- **OWL is for meaning, SHACL is for "must have".** Required properties and cardinalities go in `shapes.ttl`, not in OWL restrictions.
- **Add negative tests.** Every new SHACL rule or disjointness axiom needs an invalid data file that is rejected (`data/invalid-*.ttl`).
- **Keep it small.** Do not add axioms "just in case"; a reasoner can only contradict what you wrote.
- **LLM drafts are drafts.** Mark generated terms for human review in the PR description. A human certifies definitions and axioms before merge.
- **Portability.** Inside `ontology/` use relative links only. `validate.py` Gate 6 enforces this.
