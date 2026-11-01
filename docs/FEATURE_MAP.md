# Feature map

Every user-facing feature of the tasks API and the exact `tools/verify` command that proves it. `tests/test_feature_map.py` fails if a smoke check or an OpenAPI operation is missing from this page.

Run everything against a fresh, isolated server (own port, SQLite file, and log file under `.verify/<run_id>/`), then tear it down:

```bash
uv run tools/verify all --start --json
```

Evidence for every run is written to `artifacts/verify/<run_id>/` and survives teardown.

## Conventions

- `--start` launches a private server and stops it afterwards. Without it, the CLI targets `--base-url`, else the server from `tools/verify serve`, else `http://127.0.0.1:8000`.
- Every response a check receives is validated against `docs/openapi.yaml` (status, headers, body schema).
- Every request carries `x-request-id: verify-<run_id>-<n>`; `all` asserts each one appears in the JSON log with the same status.
- `--dry-run` prints the plan (processes, requests, schemathesis command) and touches nothing.
- `--only` takes a check name or an endpoint (`'PATCH /tasks/{task_id}'`) and may repeat.

## Features

| Feature | Endpoint | Smoke checks | Exercise it |
|---|---|---|---|
| Health | `GET /health` | `health` | `uv run tools/verify smoke --start --only health` |
| Create task | `POST /tasks` | `tasks.create`, `tasks.create.duplicate` (409), `tasks.create.invalid` (422) | `uv run tools/verify smoke --start --only 'POST /tasks'` |
| Read task | `GET /tasks/{task_id}` | `tasks.get`, `tasks.get.missing` (404) | `uv run tools/verify smoke --start --only 'GET /tasks/{task_id}'` |
| List tasks | `GET /tasks` | `tasks.list`, `tasks.list.invalid` (422) | `uv run tools/verify smoke --start --only 'GET /tasks'` |
| Update task | `PATCH /tasks/{task_id}` | `tasks.update`, `tasks.update.missing` (404) | `uv run tools/verify smoke --start --only 'PATCH /tasks/{task_id}'` |
| Delete task | `DELETE /tasks/{task_id}` | `tasks.delete`, `tasks.delete.missing` (404) | `uv run tools/verify smoke --start --only 'DELETE /tasks/{task_id}'` |
| Structured logs | every request | log correlation in `all` | `uv run tools/verify logs --status 404 --tail 5` |
| Contract | `docs/openapi.yaml` | `coverage` | `uv run tools/verify coverage` |
| Fuzzing | all operations | schemathesis `--checks all` | `uv run tools/verify fuzz --start --max-examples 100` |

## Long-lived server for interactive work

```bash
uv run tools/verify serve            # prints base_url, pid, db and log paths
uv run tools/verify doctor           # read-only health of that instance
uv run tools/verify smoke            # drives it
uv run tools/verify logs --grep '"method": "DELETE"'
uv run tools/verify stop             # stops only the pid it started
```
