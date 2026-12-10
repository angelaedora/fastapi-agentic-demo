# Living ontology

The app's ontology grows from its own live data. A loop reads the tasks created since its last run, turns recurring words and shapes into proposed ontology terms, checks them, and opens a pull request. Nothing becomes part of the ontology until you merge that PR. Automatically built ontologies are drafts, and your review is what certifies them.

## The loop

```mermaid
flowchart LR
    T["Trigger<br/>weekly cron, manual dispatch,<br/>or make ontology-update"] --> X
    X["Extract<br/>adapter reads records with id > watermark<br/>(sqlite, http or jsonl)"] --> E
    E["Aggregate<br/>scrub emails, URLs, names, numbers<br/>count words per record"] --> H
    H{"Seen in at least<br/>3 records?"} -- no --> P["Keep only a keyed hash<br/>and a count in learned.json"]
    H -- yes --> R["Propose<br/>reuse existing terms first,<br/>then rules or an LLM name and define new ones"]
    R --> G["Gate<br/>validate.py (6 gates)<br/>privacy scan + raw-record leak check"]
    G -- fail --> S["Stop: nothing is pushed"]
    G -- pass --> PR["Open or update one PR<br/>branch ontology/auto-update<br/>summary + aggregate evidence"]
    PR --> M{"You review"}
    M -- merge --> C["Certified: version bump,<br/>CHANGELOG, new watermark"]
    M -- "reject a word" --> J["tools/ontology-update reject word<br/>never proposed again"]
    C -.-> T
```

| Step | What happens | Where |
|---|---|---|
| Trigger | Mondays 01:00 UTC (09:00 Manila), **Run workflow** in Actions, or `make ontology-update` on the machine where the app runs | `.github/workflows/ontology-update.yml`, `Makefile` |
| Extract | A pluggable adapter returns the records whose `id` is above the watermark in `learned.json`. Raw records stay in memory and are never written to disk. | `tools/ontology_loop/sources.py` |
| Aggregate | Emails, URLs, @handles, numbers and capitalised words in the middle of a sentence (likely names) are dropped. Then the loop counts, per record, the title's leading verb, the content words, the categorical values (`status`) and the field names and types. | `tools/ontology_loop/extract.py` |
| Threshold | A word becomes a candidate only once it has appeared in at least `min_records` records (default 3) across all runs. Until then it is stored only as an HMAC (keyed with `ONTOLOGY_HASH_KEY`) plus a count, so a rare word such as a person's name never appears in this public repo. | `tools/ontology_loop/update.py`, `loop.toml` |
| Propose | Candidates that match an existing term (by cue word, label or synonym) reinforce that term rather than creating a new one. The rest go to a proposer. The rule-based proposer is the default: it uses template labels and definitions. If `ONTOLOGY_LLM_API_KEY` and `ONTOLOGY_LLM_MODEL` are set, an OpenAI-compatible model (xAI by default) names, defines, merges or declines each candidate and can group topics under a broader topic. The model only sees words and counts, never records, and its output is sanitised. At most `max_new_terms` (default 12) terms are added per PR. | `tools/ontology_loop/propose.py` |
| Gate | `ontology/validate.py --dir tasks-app` (parse, label/definition lint, OWL-RL consistency, SHACL with negative tests, competency questions, links), a static privacy scan of every file and the PR body (emails, URLs outside the ontology namespaces, phone numbers, IPs, secret-like tokens, terms below the threshold), and a leak check against the batch it just read (no raw value verbatim, and no run of 6 consecutive words from a raw value). | `tools/ontology_loop/gates.py` |
| PR | The loop rebuilds `ontology.ttl`, bumps the version (minor if anything new was learned, patch if only counts and the watermark moved), adds a `CHANGELOG.md` entry, commits on `ontology/auto-update` from a fresh worktree of `main`, force-pushes, and opens the PR or updates the one already open. Your working copy is never touched. | `tools/ontology_loop/pr.py` |

## What the ontology learns

| From | Becomes | Example |
|---|---|---|
| Leading verb of task titles | a subclass of `:Task` | `:FixTask` "A task whose title starts with the verb 'fix'." |
| Recurring words in titles and descriptions | a `:Topic` (a `skos:Concept`) | `:topic-webhook` |
| Topics that co-occur in 3 or more records | `skos:related` | `:topic-latency skos:related :topic-metric` |
| A new value of a categorical field | a `:TaskStatus` individual | `:status-blocked` if the API ever allows it |
| A new field on task records | an `owl:DatatypeProperty` with the observed XSD type | `:priority` (`xsd:integer`) |
| LLM grouping (optional) | `skos:broader` to a broader topic | `:topic-webhook skos:broader :topic-integrations` |

The hand-written core (`ontology/tasks-app/core.ttl`) models the API contract: `Task`, `TaskStatus` with todo, doing and done, `Topic`, and the record fields. People own it. Every learned term carries `:cueWord`, `:learnedFrom` and `:firstSeenIn`, and two competency questions fail if any learned term is missing its provenance, label or definition.

## Files

```
ontology/                    semantic-ontologies kit, ported with PORTING.md Option B (do not edit by hand)
ontology/tasks-app/
  core.ttl                   hand-written core (people edit this)
  learned.json               learned terms, relations, watermark, hashed pending counts, rejected words
  ontology.ttl               GENERATED from core.ttl + learned.json (uv run tools/ontology-update build)
  shapes.ttl, data/, competency-questions/   gates for validate.py
  loop.toml                  adapter and thresholds
  CHANGELOG.md               one entry per version
tools/ontology-update        CLI: run | build | check | reject
tools/ontology_loop/         the loop (typed, linted, tested in tests/test_ontology_loop.py)
.ontology-cache/             gitignored scratch: PR body, worktree
```

## Running it

The app has no deployment yet. Its live data is the SQLite file it writes (`./tasks.db` with `make run`, or `/data/tasks.db` in the Docker volume). GitHub's runners cannot reach that file, so the simplest correct setup is to run the loop where the app runs:

```bash
export ONTOLOGY_HASH_KEY=...                 # once: openssl rand -hex 32, then keep it in your shell profile or a password manager
make ontology-preview                        # read ./tasks.db and show the proposed PR, writing nothing
make ontology-update                         # same, then open or update the PR (needs `gh auth login`)

ONTOLOGY_SOURCE=http ONTOLOGY_SOURCE_URL=http://127.0.0.1:8000 make ontology-update   # app in Docker
TASKS_DB_URL=sqlite:////path/to/tasks.db make ontology-update                          # another database file
```

To run it on GitHub's schedule instead, deploy the app somewhere the runner can reach. The API has no authentication, so put it behind a proxy that checks a bearer token. Then add these:

| Name | Kind | Required | What it is for |
|---|---|---|---|
| `ONTOLOGY_HASH_KEY` | secret | yes | Keys the hashes of below-threshold words. Use the same value locally and in Actions so counts carry over. If you lose it, pending counts just start again. |
| `ONTOLOGY_SOURCE_URL` | secret | for the schedule | Base URL of the deployed tasks API. Without it the scheduled job logs a notice and exits. |
| `ONTOLOGY_SOURCE_TOKEN` | secret | optional | Bearer token sent to `ONTOLOGY_SOURCE_URL`. |
| `ONTOLOGY_PR_TOKEN` | secret | recommended | A fine-grained PAT for this repo only, with Contents and Pull requests set to read and write. See the next section. |
| `ONTOLOGY_LLM_API_KEY` | secret | optional | Enables the LLM proposer. Without it the rule-based proposer runs. |
| `ONTOLOGY_LLM_MODEL` | variable | with the key | The model name at your provider. |
| `ONTOLOGY_LLM_BASE_URL` | variable | optional | Any OpenAI-compatible `/v1` URL. Defaults to `https://api.x.ai/v1`. |

Locally, the same names work as environment variables. `gh` supplies the PR permissions.

## The GITHUB_TOKEN caveat

Two GitHub rules affect the scheduled job:

1. GitHub Actions can open PRs with the built-in `GITHUB_TOKEN` only if **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests** is on. It is currently off for this repo.
2. A PR or push made with `GITHUB_TOKEN` does not trigger other workflows, so `ci` and `ontology` would not run on the loop's PR.

The job handles the second rule by running every gate itself before it pushes. A PR that exists has therefore already passed validation and the privacy checks. To get normal CI and HermiT on the PR as well, add `ONTOLOGY_PR_TOKEN`; the job uses it for the push and the PR when it is set. Without it, you can close and reopen the PR, or push any commit to the branch, and CI will run.

## Reviewing a PR

- **Merge** to certify everything in it.
- **Drop a term:** on the PR branch, run `uv run tools/ontology-update reject <cue-word>`, then commit, push and merge. The term and its relations are removed, and the word is added to `rejected` so it is never proposed again.
- **Reword:** edit the label or definition in `learned.json`, run `uv run tools/ontology-update build`, and push.
- If a scheduled run happens before you merge, it rebuilds the branch from `main`, so hand edits on the branch are overwritten. Merge or reject first.

## Why not NVIDIA Auto Ontology

[NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) (Apache-2.0, v1.4.0) drafts a business ontology from database schemas, metadata and query history. It serves that ontology to text-to-SQL agents over MCP, CLI and API. It is not a good fit here:

- This app has one table with six columns and no query history. Auto Ontology's own README says that with one well-modeled source and a fixed set of questions, direct SQL may be enough.
- The meaning that changes over time lives in the free text of titles and descriptions. Auto Ontology does not model that yet: unstructured data is on its roadmap.
- It runs as a Docker stack (Postgres, a backend, ingestion and a web app) and needs an NVIDIA API key. That is far more than a weekly job for a single SQLite file needs.

Its core idea does carry over: an automatic draft, then expert certification. If this app grows into several databases with real query logs, revisit it.

## Known limits

- The rule-based proposer is deliberately simple. Expect some noise words, such as `check` or `keep`, which you can reject. Adding the LLM proposer cuts this down.
- Tokenisation assumes English. The name filter is a heuristic: a name that starts a sentence in 3 or more records could still be proposed, which is one reason a person reviews every PR.
- The watermark is the task `id`, because tasks have no `updated_at` field. New tasks are read once. Edits to older tasks (for example status changes) are not re-read.
- The `http` adapter pages through the whole list each run and filters by `id`. That is fine at this app's size.
