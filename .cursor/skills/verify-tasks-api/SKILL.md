---
name: verify-tasks-api
description: "Drive the tasks-api HTTP service (FastAPI + SQLite) the way a client does and prove behavior with evidence: launch an isolated instance, health-check it, run per-endpoint smoke checks validated against docs/openapi.yaml, correlate the JSON request log, fuzz with schemathesis. Use before claiming any change to this repo works, to repro a reported API bug, or when asked to verify an endpoint."
---

# Verify tasks-api

The app is an HTTP JSON API. There is no UI. Everything is driven through `tools/verify` (Python, in this repo), which wraps launch, doctor, drive, evidence, and cleanup. Run every command from the repo root. Add `--json` for machine-readable output; add `--dry-run` to see the plan without starting processes, sending requests, or writing files.

## Launch

One-shot (preferred): every drive command takes `--start`, which launches a private server on a free port with its own SQLite file and log under `.verify/<run_id>/`, waits until `GET /health` returns `{"status":"ok"}`, runs, and tears it down.

```bash
uv sync
uv run tools/verify all --start --json
```

Long-lived (for several drives in a row):

```bash
uv run tools/verify serve --json
```

Ready means `serve` returned `ok: true` with a `server.base_url`; it only returns after `/health` answered `ok`, and the schema is created on startup from an empty data dir. State is recorded in `.verify/server.json`. Only one `serve` instance at a time; a second `serve` refuses and names the running pid.

Teardown: `uv run tools/verify stop`.

## Doctor

```bash
uv run tools/verify doctor --json
```

Read-only. Require `healthy: true`, `health.database: "ok"`, `contract_present: true`, and, when driving a `serve` instance, `verify_server_alive: true` with the expected `base_url`. Run it before the first drive and after any failed drive. Use `--base-url` to inspect a server you did not start, but do not mutate data on an instance this run did not start.

## Drive

```bash
uv run tools/verify list --json
uv run tools/verify smoke --start --json
uv run tools/verify smoke --start --only 'PATCH /tasks/{task_id}' --json
uv run tools/verify smoke --only tasks.create --json
uv run tools/verify logs --status 404 --tail 5 --json
uv run tools/verify logs --request-id verify-<run_id>-3 --json
uv run tools/verify coverage --json
uv run tools/verify fuzz --start --max-examples 100 --seed 42 --json
```

`--only` takes a check name (`tasks.update`) or an endpoint (`'GET /tasks'`) and may repeat; checks that need a task pull in `tasks.create` automatically. For an ad-hoc request outside the checks, use curl against the `base_url` from `serve`, sending your own `x-request-id` so the log line can be found:

```bash
curl -s -H 'x-request-id: probe-1' -X POST "$BASE/tasks" -H 'content-type: application/json' -d '{"title":"probe"}'
uv run tools/verify logs --request-id probe-1 --json
```

The per-feature recipes are in [features/README.md](features/README.md).

## Evidence

- `smoke`, `all`, and `fuzz` write `artifacts/verify/<run_id>/{smoke,all,fuzz}.json`; `fuzz` also writes `artifacts/verify/<run_id>/fuzz/junit-*.xml` and `schemathesis.out`. The path is in the `evidence` field of the output.
- Each check result records the request id, HTTP status, duration, and any OpenAPI contract error. A check passes only when the status matches, the behavior assertion holds, and the response validates against `docs/openapi.yaml`.
- `all` also proves side effects: every request id it sent must appear in the app's JSON log with the same status (`logs.ok: true`), and a deleted task must read back as 404.
- Proof standard: report the command, the `ok` value, passed/failed counts, and the evidence path. A green `make check` is not proof of runtime behavior.

## Cleanup

`--start` stops its own server in a `finally` block. For `serve`, run `uv run tools/verify stop`, which signals only the process group recorded in `.verify/server.json`. Never kill uvicorn by name. Cleanup leaves `artifacts/verify/` in place; delete `.verify/<run_id>/` scratch dirs if disk matters. `make clean` removes both, so do not run it before you have reported evidence.

## Helpers

- `tools/verify` (executable; `uv run tools/verify --help`, `uv run tools/verify <command> --help`).
- `make verify` = `uv run tools/verify all --start --json`; `make fuzz` = `uv run tools/verify fuzz --start`.
- `make openapi` regenerates `docs/openapi.yaml` from the app; `tests/test_contract.py` fails if it is stale.
