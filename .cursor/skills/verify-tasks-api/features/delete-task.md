# Delete a task

A client removes a task; its title becomes free again.

## Sub-features

- `tasks.delete` returns 204 with an empty body, then a read of the same id returns 404.
- `tasks.delete.missing` returns 404.

## How to get to it (user POV)

- `DELETE /tasks/{task_id}`.

## Driving it with tools/verify

Preconditions:

- Healthy instance; `tasks.create` runs first.

- **Delete.** Run `uv run tools/verify smoke --start --only 'DELETE /tasks/{task_id}' --json`. Results 201, 204, 404, all `ok: true`.

## Gotchas

- The 404 read-back after delete is part of `tasks.delete`; it is not a separate result.
