# Health

A client checks whether the service and its database are usable before sending real work.

## Sub-features

- `health` returns `{"status": "ok", "database": "ok"}` after a real database ping.

## How to get to it (user POV)

- `GET /health`.

## Driving it with tools/verify

Preconditions:

- None beyond a launched instance.

- **Check health.** Run `uv run tools/verify smoke --start --only health --json`. `ok: true`, result `health` has `status: 200`.
- **Doctor view.** Run `uv run tools/verify doctor --json` against a `serve` instance. `healthy: true`, `health.database: "ok"`.

## Gotchas

- `database: "unavailable"` still returns 200; the check asserts the body, not only the status.
