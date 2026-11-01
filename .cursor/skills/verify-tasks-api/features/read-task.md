# Read a task

A client fetches one task by id.

## Sub-features

- `tasks.get` returns the task created in the same run.
- `tasks.get.missing` returns 404 `{"detail": "Task <id> not found"}`.

## How to get to it (user POV)

- `GET /tasks/{task_id}`.

## Driving it with tools/verify

Preconditions:

- Healthy instance; `tasks.create` runs first (pulled in automatically by `--only`).

- **Read.** Run `uv run tools/verify smoke --start --only 'GET /tasks/{task_id}' --json`. Results `tasks.create` 201, `tasks.get` 200, `tasks.get.missing` 404.

## Gotchas

- Ids outside 1..9223372036854775807 and non-integers are 422, not 404.
