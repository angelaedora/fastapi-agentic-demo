# tasks-api

A small HTTP API for managing tasks. Each task has a title, an optional description, a status (`todo`, `doing`, or `done`), and a server-assigned creation time. Data is stored in SQLite.

This README is the client contract. It was written before the code, and the machine-readable version lives in [`docs/openapi.yaml`](docs/openapi.yaml). A test fails if the two drift.

## Quick start

```bash
make install        # uv sync: creates .venv with runtime + dev deps
make run            # serves on http://127.0.0.1:8000
curl -s localhost:8000/health
```

Configuration (environment variables):

| Variable | Default | Meaning |
|---|---|---|
| `TASKS_DB_URL` | `sqlite:///./tasks.db` | SQLAlchemy database URL |
| `TASKS_LOG_FILE` | `logs/app.jsonl` | Structured JSON request log (one object per line) |

## Resource: Task

```json
{
  "id": 1,
  "title": "Write README",
  "description": "Client-facing usage doc first",
  "status": "todo",
  "created_at": "2026-11-01T03:04:05.123456Z"
}
```

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Assigned by the server. Path ids must be 1 to 9223372036854775807 (SQLite's 64-bit range); anything else is `422`. |
| `title` | string | Required, 1-200 characters after trimming whitespace. Unique (case-insensitive). |
| `description` | string or null | Optional, up to 2000 characters. |
| `status` | `"todo"` \| `"doing"` \| `"done"` | Defaults to `"todo"`. |
| `created_at` | string (RFC 3339, UTC) | Assigned by the server, never changes. |

Unknown fields in request bodies are rejected with `422`.

## Endpoints

| Method | Path | Success | Errors |
|---|---|---|---|
| `GET` | `/health` | `200` | |
| `POST` | `/tasks` | `201` + `Location` header | `400`, `409`, `422` |
| `GET` | `/tasks` | `200` | `422` |
| `GET` | `/tasks/{task_id}` | `200` | `404`, `422` |
| `PATCH` | `/tasks/{task_id}` | `200` | `400`, `404`, `409`, `422` |
| `DELETE` | `/tasks/{task_id}` | `204` | `404`, `422` |

### `GET /health`

```bash
curl -s localhost:8000/health
```

```json
{"status": "ok", "database": "ok"}
```

### `POST /tasks`

```bash
curl -s -i -X POST localhost:8000/tasks \
  -H 'content-type: application/json' \
  -d '{"title": "Write README", "description": "Client-facing usage doc first"}'
```

```
HTTP/1.1 201 Created
location: /tasks/1

{"id": 1, "title": "Write README", "description": "Client-facing usage doc first", "status": "todo", "created_at": "2026-11-01T03:04:05.123456Z"}
```

### `GET /tasks`

Query parameters, all optional:

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `status` | `todo` \| `doing` \| `done` | | Only tasks with this status |
| `limit` | integer 1-100 | `50` | Page size |
| `offset` | integer 0-9223372036854775807 | `0` | Items to skip |

Results are ordered by `id` ascending.

```bash
curl -s 'localhost:8000/tasks?status=todo&limit=10'
```

```json
{"items": [{"id": 1, "title": "Write README", "description": "Client-facing usage doc first", "status": "todo", "created_at": "2026-11-01T03:04:05.123456Z"}], "total": 1, "limit": 10, "offset": 0}
```

`total` counts every task matching the filter, ignoring `limit` and `offset`.

### `GET /tasks/{task_id}`

```bash
curl -s localhost:8000/tasks/1
```

```json
{"id": 1, "title": "Write README", "description": "Client-facing usage doc first", "status": "todo", "created_at": "2026-11-01T03:04:05.123456Z"}
```

### `PATCH /tasks/{task_id}`

Send only the fields to change. `title` and `status` cannot be set to `null`; `description` can.

```bash
curl -s -X PATCH localhost:8000/tasks/1 \
  -H 'content-type: application/json' \
  -d '{"status": "doing"}'
```

```json
{"id": 1, "title": "Write README", "description": "Client-facing usage doc first", "status": "doing", "created_at": "2026-11-01T03:04:05.123456Z"}
```

### `DELETE /tasks/{task_id}`

```bash
curl -s -i -X DELETE localhost:8000/tasks/1
```

```
HTTP/1.1 204 No Content
```

## Errors

`404` and `409` return a JSON body with a human-readable `detail`:

```bash
curl -s localhost:8000/tasks/999
```

```json
{"detail": "Task 999 not found"}
```

```bash
curl -s -X POST localhost:8000/tasks -H 'content-type: application/json' -d '{"title": "write readme"}'
```

```json
{"detail": "A task titled 'write readme' already exists"}
```

`422` is returned for any request that fails validation: a missing or empty `title`, an unknown `status`, an unknown field, a non-integer `task_id`, `limit` out of range, or a malformed JSON body. The body lists each problem:

```bash
curl -s -X POST localhost:8000/tasks -H 'content-type: application/json' -d '{"title": "", "status": "later"}'
```

```json
{"detail": [
  {"type": "string_too_short", "loc": ["body", "title"], "msg": "String should have at least 1 character", "input": "", "ctx": {"min_length": 1}},
  {"type": "enum", "loc": ["body", "status"], "msg": "Input should be 'todo', 'doing' or 'done'", "input": "later", "ctx": {"expected": "'todo', 'doing' or 'done'"}}
]}
```

`400` means the request body could not be decoded at all (for example, bytes that are not UTF-8):

```json
{"detail": "There was an error parsing the body"}
```

`405` is returned for a method a path does not support. Its `Allow` header lists every method the path does support, for example `Allow: GET, POST` on `/tasks`.

## Living ontology

The app keeps an OWL ontology of its own domain in [`ontology/tasks-app/`](ontology/tasks-app/), and that ontology grows from the app's live data. A loop reads only the tasks created since its last run. It counts recurring verbs, topics, status values and fields across records, and proposes new terms once a word has appeared in at least 3 records. It then runs the ontology gates and a privacy check, and opens a pull request. Merging the PR is what certifies the new terms. Only aggregate counts reach git, never task contents.

```mermaid
flowchart LR
    A["Trigger<br/>weekly / manual / make ontology-update"] --> B["Extract<br/>records with id > watermark"]
    B --> C["Aggregate<br/>scrub PII, count words per record"]
    C --> D["Propose<br/>reuse terms first; rules or LLM"]
    D --> E["Gate<br/>validate.py + privacy + leak check"]
    E --> F["PR<br/>ontology/auto-update"]
    F --> G["You merge = certified<br/>version + changelog"]
```

```bash
export ONTOLOGY_HASH_KEY=...   # generate once with `openssl rand -hex 32`, keep it secret, reuse it
make ontology-preview    # show what it would propose from ./tasks.db
make ontology-update     # open or update the PR
make ontology-check      # gates on the committed ontology (also part of make check)
```

Details, secrets and the review flow are in [`docs/LIVING_ONTOLOGY.md`](docs/LIVING_ONTOLOGY.md).

## Logs

Every request writes one JSON line to `TASKS_LOG_FILE` and stderr:

```json
{"ts": "2026-11-01T03:04:05.200000Z", "level": "INFO", "logger": "tasks_api.http", "event": "request", "request_id": "6f1c...", "method": "POST", "path": "/tasks", "status": 201, "duration_ms": 3.41}
```

Every response carries the same id in an `x-request-id` header. Send your own `x-request-id` to correlate.
