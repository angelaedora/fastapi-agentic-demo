# Update a task

A client changes some fields of a task.

## Sub-features

- `tasks.update` sets `status` to `doing` and the response shows it.
- `tasks.update.missing` returns 404.

## How to get to it (user POV)

- `PATCH /tasks/{task_id}` with only the fields to change.

## Driving it with tools/verify

Preconditions:

- Healthy instance; `tasks.create` runs first.

- **Update.** Run `uv run tools/verify smoke --start --only 'PATCH /tasks/{task_id}' --json`. Results 201, 200, 404, all `ok: true`.
- **Second view.** On a `serve` instance, `curl -s "$BASE/tasks/<id>"` shows the new status.

## Gotchas

- `title: null` and `status: null` are 422; `description: null` clears the description.
- Renaming onto another task's title is 409 and leaves the task unchanged.
