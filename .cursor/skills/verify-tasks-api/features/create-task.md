# Create a task

A client creates a task with a title, optional description, and optional status; the server assigns `id` and `created_at`.

## Sub-features

- `tasks.create` returns 201, a `Location: /tasks/<id>` header, and default status `todo`.
- `tasks.create.duplicate` returns 409 when the title matches an existing one case-insensitively.
- `tasks.create.invalid` returns 422 for an empty title and an unknown status.

## How to get to it (user POV)

- `POST /tasks` with a JSON body.

## Driving it with tools/verify

Preconditions:

- Healthy instance. No task titled `verify <run_id>` (true on a fresh `--start` instance).

- **Create.** Run `uv run tools/verify smoke --start --only 'POST /tasks' --json`. Three results, all `ok: true`, statuses 201, 409, 422.
- **Ad-hoc.** `curl -s -i -X POST "$BASE/tasks" -H 'content-type: application/json' -d '{"title":"x"}'`. Status 201 and a `location` header.

## Gotchas

- Titles are trimmed; `"  x  "` is stored as `"x"` and collides with `"X"`.
- Unknown fields are 422, not ignored.
- A body that is not UTF-8 is 400, not 422.
