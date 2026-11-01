# Request logs

Every request writes one JSON line with `request_id`, `method`, `path`, `status`, and `duration_ms`, and the response echoes `x-request-id`.

## Sub-features

- `logs.correlation` in `all`: every request id the smoke checks sent appears in the log with the same status.

## How to get to it (user POV)

- Operators read `TASKS_LOG_FILE` (default `logs/app.jsonl`; `.verify/<run_id>/app.jsonl` for verify instances).

## Driving it with tools/verify

Preconditions:

- Healthy instance launched by `serve` or `--start`, so the log path is known.

- **Correlate.** Run `uv run tools/verify all --start --json`. `logs.ok: true`, `logs.missing_or_mismatched: []`.
- **Filter.** Run `uv run tools/verify logs --status 404 --tail 5 --json` against a `serve` instance. Entries all have `status: 404`.

## Gotchas

- Against a server you did not start, pass `--log-file`; otherwise `logs` reads `logs/app.jsonl` in the repo.
