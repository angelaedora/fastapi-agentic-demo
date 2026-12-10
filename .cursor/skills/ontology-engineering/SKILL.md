---
name: ontology-engineering
description: Extend and validate the OWL/SHACL ontology kit in this repo. Use when the user asks to add or change classes, properties, SHACL shapes, competency questions, or sample data, or to check that the ontology is consistent. Triggers on ontology, OWL, SHACL, Turtle, competency question, reasoner.
---

# Ontology engineering (extend and validate)

The kit is a folder (default `ontology/`, rename-safe) with `example/ontology.ttl`, `example/shapes.ttl`, `example/data/*.ttl`,
`example/competency-questions/*.rq`, and `validate.py`. Docs explain the why: `docs/how-to-build.md`.

## Loop

1. **Find the folder.** It contains `validate.py` and `requirements.txt`. Work from there. If you rename it, change nothing inside.
2. **Set up once.** `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
3. **Write the competency question first.** Add `competency-questions/CQn-short-name.rq`:
   ```
   # CQ: <the question in plain words>
   # expect: rows >= 1        (or: rows == 0, ask true, ask false)
   PREFIX : <your base IRI#>
   SELECT ...
   ```
4. **Change the ontology** in `ontology.ttl`: add the term with `rdfs:label` and `skos:definition` (plain, non-circular). Add domain/range. Add axioms only if true. Map to external vocabularies with `skos:closeMatch`; never invent external IRIs.
5. **Add the rule and the data.** Required properties and cardinalities in `shapes.ttl` (SHACL). Extend `data/valid.ttl`. Add `data/invalid-shacl.ttl` entries (must fail SHACL, must stay logically consistent) and, for disjointness, `data/invalid-logic.ttl` (must fail the reasoner).
6. **Validate.** `.venv/bin/python validate.py -v` (add `--hermit` if Java is installed). Read each `[FAIL]`, fix the cause, rerun. Stop after three failed rounds on the same gate and ask the human.
7. **Report.** Paste the last lines of validate output. List new terms and mark them "needs human review of definition and axioms".

## Rules of thumb

- OWL infers (open world); SHACL checks (closed world). Do not try to enforce "must have" in OWL.
- A passing gate is not proof of a good model. Competency questions and a human reviewer are.
- Keep links inside the folder relative; Gate 6 checks them.
- Prefer tiny changes. One term, one question, one rule, one negative test.

## In this repo (tasks-api)

- The domain folder is `ontology/tasks-app/` (validate with `--dir tasks-app`, or `make ontology-check`).
- `ontology.ttl` there is **generated**. Edit `core.ttl` for hand-written terms, or `learned.json` for learned ones, then run `uv run tools/ontology-update build`.
- Learned terms arrive as pull requests from the living-ontology loop (`docs/LIVING_ONTOLOGY.md`). Never paste task titles, descriptions or other record values into any file under `ontology/`; the repo is public.
