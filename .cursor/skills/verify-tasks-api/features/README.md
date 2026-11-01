# tasks-api verification map

The maintained source for verifying user-facing behavior of tasks-api. Read this index before driving the app, then use the matching feature file as the recipe. The human-facing summary is `docs/FEATURE_MAP.md`.

## Baseline preconditions

- Launch with `uv run tools/verify serve --json` (or pass `--start` to a single command). Each launch gets an empty SQLite file under `.verify/<run_id>/`.
- Run `uv run tools/verify doctor --json` and require `healthy: true` and `database: "ok"`.
- Never mutate an instance this run did not start.

## Driving conventions

- Every request carries `x-request-id`; use it to find the log line with `tools/verify logs --request-id`.
- Treat commands as literal; quote endpoint filters (`--only 'GET /tasks/{task_id}'`).
- Smoke titles are `verify <run_id>`, so runs against a shared dev server do not collide.

## Proof and skip reporting

- Report the command, `ok`, passed/failed counts, and the `evidence` path from the output.
- Mutation proof includes a second read: `tasks.update` re-reads the status, `tasks.delete` re-reads and expects 404.
- A check that could not run (server down, contract missing) is reported as failed with its `detail`, never as passed through another path.

## Feature entry contract

Each feature file has an H1, one paragraph, then exactly four H2s: `Sub-features`, `How to get to it (user POV)`, `Driving it with tools/verify`, `Gotchas`.

## Features

- [Health](./health.md) covers `GET /health`.
- [Create a task](./create-task.md) covers `POST /tasks`.
- [Read a task](./read-task.md) covers `GET /tasks/{task_id}`.
- [List tasks](./list-tasks.md) covers `GET /tasks`.
- [Update a task](./update-task.md) covers `PATCH /tasks/{task_id}`.
- [Delete a task](./delete-task.md) covers `DELETE /tasks/{task_id}`.
- [Request logs](./request-logs.md) covers the structured JSON log every request writes.
