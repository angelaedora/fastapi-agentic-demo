# AGENTS.md

Rules for any agent (or human) changing this repo. Short on purpose.

## Shape

- `README.md` is the client contract. Change it first when behavior changes, then the code, then `make openapi`.
- Layers: `api` -> `services` -> `repository` -> `db`. `api` never imports `repository`, `db`, or `sqlalchemy`. `schemas` imports no framework. `import-linter` enforces this.
- Pydantic models in `tasks_api.schemas` are the domain shape. Parse at the HTTP boundary, trust types inside.

## Prompt template

Every task given to an agent here states:

1. **Goal**: what should be true afterwards, in client terms.
2. **Done-check**: a command that passes or fails (`make check`, `uv run tools/verify all --start --json`, a named test).
3. **Proof**: the artifact to show (command output, `artifacts/verify/<run_id>/*.json`, a log line).
4. **Known facts**: symptoms, request ids, file paths, prior decisions.
5. **Constraints**: "README first", "no schema change", "zero behavior change", "repro first".

## Rules

- Every correction becomes a lint rule or a test. If you are told the same thing twice, encode it (ruff `banned-api`, an import-linter contract, a test in `tests/test_repo_rules.py`) instead of writing more prose here.
- No explanatory comments. Names and tests carry intent. Only `noqa`/`type: ignore` pragmas are allowed in `src/`; `tests/test_repo_rules.py` enforces it.
- One thin vertical slice per commit: README section, route, service, repository, tests, verify check. Conventional commit messages.
- Do not weaken a check, contract, or test to get green. Fix the code or explain why the contract is wrong and change README first.
- Before claiming done, run both and paste the real output:

```bash
make check
uv run tools/verify all --start --json
```

- For a change to request/response shapes, also run `uv run tools/verify fuzz --start` and report the junit totals.
- Never kill processes by name. `tools/verify stop` stops only the server it started.

## Living ontology

- `ontology/` is the semantic-ontologies kit (ported with its PORTING.md, Option B). Do not edit `ontology/validate.py`, `docs/` or `example/` by hand; re-port instead.
- `ontology/tasks-app/ontology.ttl` is generated from `core.ttl` (people) and `learned.json` (the loop). Run `uv run tools/ontology-update build` after editing either; `make ontology-check` must pass.
- The repo is public: no task titles, descriptions, names, emails or secrets in `ontology/`. The privacy gate and `tests/test_ontology_loop.py` enforce it.
- Full ontology rules: `ontology/AGENTS.snippet.md` and the `ontology-engineering` skill. How the loop works: `docs/LIVING_ONTOLOGY.md`.

## pstack and the verification skill

- pstack 0.15.36 (`cursor/plugins@ae5650f`) is vendored: skills in `.cursor/skills/`, agents in `.cursor/agents/`, upstream docs and provenance in `vendor/pstack/`, mirrored for Claude Code via `.claude/` symlinks. Do not edit vendored files; run `tools/sync-pstack <ref>`.
- `.cursor/skills/verify-tasks-api/` is this repo's verification skill. Use it to launch, drive, and prove behavior. When an endpoint, check, or gotcha changes, update its `features/` file in the same commit; `tests/test_feature_map.py` enforces shape and coverage.
- Setup, daily loop, and what needs the Cursor app: `docs/PSTACK_SETUP.md`.
