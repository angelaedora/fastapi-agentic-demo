# List tasks

A client pages through tasks, optionally filtered by status.

## Sub-features

- `tasks.list` returns only `todo` tasks for `status=todo` and includes the task created in this run.
- `tasks.list.invalid` returns 422 for `limit=0`.

## How to get to it (user POV)

- `GET /tasks?status=<s>&limit=<1-100>&offset=<n>`.

## Driving it with tools/verify

Preconditions:

- Healthy instance; `tasks.create` runs first.

- **List.** Run `uv run tools/verify smoke --start --only 'GET /tasks' --json`. Results 201, 200, 422, all `ok: true`.

## Gotchas

- `total` counts all matches, not the page. On a shared server with more than 100 todo tasks, the created task may be off-page; the check tolerates that.
