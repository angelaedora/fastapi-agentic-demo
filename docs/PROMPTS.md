# Prompts per slice

The prompts an engineer would give a coding agent to build this repo, in commit order. Each follows the template in [`AGENTS.md`](../AGENTS.md): goal, done-check, proof, known facts, constraints. With [pstack](PSTACK_SETUP.md) installed, prefix each with `/poteto-mode`.

## 0. README first

```text
Goal: write README.md as the client contract for a tasks API: task fields (id, title, description, status todo|doing|done, created_at), every endpoint with a curl request and the exact JSON response, and every error case (404, 409 duplicate title, 422 validation).
Done-check: a client could implement against it without reading code. No code exists yet.
Proof: the README diff.
Known facts: FastAPI, SQLite via SQLAlchemy 2, Pydantic v2.
Constraints: docs only. Don't create any Python files.
```

## 1. Guardrails before features

```text
Goal: guardrails for a src-layout package tasks_api: ruff (lint + format), mypy --strict, import-linter contracts (layers main > api > services > repository > db; api may not import repository, db or sqlalchemy; schemas imports no framework), pytest with warnings as errors, a Makefile whose `make check` runs all of them, pre-commit, and a GitHub Actions workflow running make check.
Done-check: `make check` exits 0 on an app with no routes.
Proof: make check output, and import-linter reporting BROKEN when you temporarily add `from tasks_api.db.models import TaskRow` to an api module.
Constraints: no endpoints yet. uv + pyproject.toml.
```

## 2. Verification tool

```text
Goal: tools/verify, a CLI an agent can drive: serve/stop an isolated server (own port, sqlite file, log file), doctor, smoke checks per README endpoint incl. error cases, validation of every live response against docs/openapi.yaml with openapi-core, logs (tail/grep/filter the JSON request log), fuzz (schemathesis), all (doctor + coverage + smoke + log correlation). --json and --dry-run everywhere. Evidence under artifacts/verify/<run_id>/.
Done-check: unit tests for --dry-run (no files, no processes), the --only filter, and log filtering pass under make check. docs/FEATURE_MAP.md names every check; a test enforces it.
Proof: `tools/verify --dry-run smoke --start --json` output.
Constraints: smoke checks will fail until endpoints exist; that's expected. Never kill by process name.
```

## 3. Slice: health + structured logs

```text
Goal: GET /health returns {"status":"ok","database":"ok"} after a real DB ping. Every request logs one JSON line (ts, level, logger, event=request, request_id, method, path, status, duration_ms) to TASKS_LOG_FILE and stderr; x-request-id is echoed or generated.
Done-check: make check; `uv run tools/verify smoke --start --only health`.
Proof: both outputs plus the log line for the verify request id.
Constraints: api reaches the DB only through services. No comments.
```

## 4. Slice: create

```text
Goal: POST /tasks per README: 201 + Location, title trimmed 1-200 chars, unique case-insensitively (409 with the README's detail text), unknown fields and bad status are 422.
Done-check: make check; `uv run tools/verify smoke --start --only 'POST /tasks'` passes all three create checks.
Proof: verify JSON; pytest names of the new tests.
Known facts: README "Errors" section has the exact bodies.
Constraints: uniqueness enforced by a DB constraint, not a read-then-write check.
```

## 5. Slice: read

```text
Goal: GET /tasks/{task_id} per README, 404 {"detail":"Task <id> not found"}.
Done-check: make check; verify --only 'GET /tasks/{task_id}'.
Proof: verify JSON.
```

## 6. Slice: list

```text
Goal: GET /tasks with status filter, limit 1-100 (default 50), offset >= 0, ordered by id, `total` ignores paging.
Done-check: make check; verify --only 'GET /tasks'.
Proof: verify JSON; a test that seeds five tasks and checks filter + paging.
```

## 7. Slice: update

```text
Goal: PATCH /tasks/{task_id}: only sent fields change; description may be null, title/status may not (422); renaming onto another task's title is 409 and leaves the row unchanged.
Done-check: make check; verify --only 'PATCH /tasks/{task_id}'.
Proof: verify JSON.
Constraints: the OpenAPI schema must not advertise null for title/status, or the fuzzer will (rightly) flag 422s on schema-valid input.
```

## 8. Slice: delete

```text
Goal: DELETE /tasks/{task_id} -> 204 empty body; the title becomes reusable; 404 for unknown ids.
Done-check: make check; verify --only 'DELETE /tasks/{task_id}'.
Proof: verify JSON.
```

## 9. Contract

```text
Goal: export docs/openapi.yaml from the app (make openapi). Tests fail when the committed file differs from the app, when an operation lacks a smoke check, or when README/FEATURE_MAP miss an operation.
Done-check: make check; `uv run tools/verify all --start --json` ok=true with 0 contract errors.
Proof: verify JSON, plus one run against a deliberately broken openapi.yaml showing the contract error (then restore it).
```

## 10. Fuzz and fix

```text
Goal: run `uv run tools/verify fuzz --start --max-examples 100 --seed 42`. For each failure, decide: server bug (fix it) or contract bug (README first, then code). Add a regression test per finding.
Done-check: fuzz exit 0; make check; verify all.
Proof: junit totals before and after.
Constraints: don't exclude schemathesis checks to get green.
```

What this run actually found on its first fuzz pass (seed 42, 452 cases, 10 unique failures across 5 operations): a 500 for ids and offsets above 2^63-1 (SQLite overflow), an undocumented 400 for non-UTF-8 bodies, and 405 responses whose `Allow` header listed one method instead of all of them. All three were fixed in the commit `fix(api): close schemathesis findings ...`, with regression tests in `tests/test_fuzz_regressions.py`.

## Next steps: parallel agents and fuzzing

The single-agent loop above is the base. The swarm version keeps the same done-checks and fans out:

- **One agent per slice, in its own worktree or cloud VM.** Slices touch disjoint files (`api/tasks.py` route, a service method, a repository method, a test file), so they parallelize. Each agent's done-check is its own `tools/verify --only '<endpoint>'`, and the merge gate is `make check && tools/verify all --start`.
- **Fuzzing as the stand-in swarm.** `tools/verify fuzz` runs schemathesis with `--checks all` across examples, coverage, fuzzing and stateful phases. Run several seeds in parallel, each against its own `--start` server (ports and DB files are isolated per run):

```bash
for seed in 1 2 3 4; do uv run tools/verify fuzz --start --seed $seed --max-examples 200 --json > /tmp/fuzz-$seed.json & done; wait
```

- **Every finding becomes a test.** A fuzz failure is not fixed until `tests/test_fuzz_regressions.py` (or a slice test) reproduces it.
- **With pstack:** `/swarm` splits a verification pass by feature-map entry, `/interrogate` has different models try to break a diff, and `/arena` runs N attempts at one slice and grafts the best. See [PSTACK_SETUP.md](PSTACK_SETUP.md).
