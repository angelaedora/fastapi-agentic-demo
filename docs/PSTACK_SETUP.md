# pstack how-to: setting up and using Lauren Tan's skill stack (tasks-api edition)

pstack is Lauren Tan's (@poteto) Cursor plugin: a set of skills (slash commands), principles, and two subagents that encode her agentic-SDLC loop. The loop is: the agent proves its work against the running app, every correction becomes a check, and work fans out to parallel agents once verification can be trusted. This guide is based on the upstream README and `docs/guide/` at `cursor/plugins@ae5650f` (pstack 0.15.36, 2026-10-31). It uses the FastAPI `tasks-api` repo as the worked example.

Every command below comes from the upstream docs or from this repo. Each step is labelled:

- **[verified]**: run on a Linux box while setting up this repo.
- **[Cursor app]** or **[Claude Code app]**: only works inside that app's chat, so it was not run here.

## 1. Prerequisites

- Cursor (desktop app or CLI agent) with a plan that can use the models in the pstack model rule. Cloud subagents need Cursor's cloud agents enabled. Alternatively, Claude Code.
- A repo with a deterministic way to launch and drive the app. In this repo:
  - Python 3.11+.
  - `uv` (here 0.13.5).
  - `make`.
  - `git`.
  - `uv sync` installs everything else, including ruff, mypy, import-linter, pytest, openapi-core and schemathesis.
- Read-once: upstream [README](https://github.com/cursor/plugins/tree/main/pstack) and [guide 01 Setup](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/01-setup.md). Vendored copies of both are in `vendor/pstack/`.

## 2. Install

### 2a. Cursor, official route (recommended) [Cursor app]

In any Cursor chat:

```
/add-plugin pstack
```

Marketplace page: <https://cursor.com/marketplace/cursor/pstack>. This installs pstack under `~/.cursor/plugins/` for every project and keeps it updated.

### 2b. Cursor, project-vendored copy (what this repo ships) [verified]

This repo commits a pinned copy so that every clone, CI run and cloud agent sees the same skills without installing anything:

| Path | Content |
|---|---|
| `.cursor/skills/<name>/` | all 58 upstream skills (project-scope skills) |
| `.cursor/agents/poteto-agent.md`, `comment-sicko.md` | the two upstream subagents |
| `vendor/pstack/` | upstream `README.md`, `LICENSE` (MIT), `plugin.json`, `.cursor-plugin/plugin.json`, `docs/` (guide + Claude Code adapter), `SOURCE.md` (provenance) |
| `.cursor/skills/verify-tasks-api/` | this repo's own verification skill (not upstream; see §3.2) |
| `tools/sync-pstack [ref]` | re-vendors from `cursor/plugins` at a pinned commit (default `ae5650f…`) |

To update, run `tools/sync-pstack <commit-or-branch>`, then `make check`, review the diff, and commit.

The skills are cross-linked with sibling-relative paths (`../poteto-mode/SKILL.md`), so they work from `.cursor/skills/` unchanged. **Pick one route.** If you also run `/add-plugin pstack`, every skill shows up twice (project and plugin). Either delete the vendored skills with `git rm -r .cursor/skills/<upstream names>` and keep only `verify-tasks-api`, or skip the plugin. Note that the vendored copy does not auto-update.

### 2c. Claude Code [Claude Code app]

Official route, from the upstream README:

```
/plugin marketplace add cursor/plugins
/plugin install pstack@cursor-plugins
```

Plugin commands are prefixed in Claude Code, for example `/pstack:setup-pstack` and `/pstack:poteto-mode`. Auto-update is off for third-party marketplaces. Turn it on in `/plugin` → marketplaces → `cursor-plugins` → enable auto-update, or update by hand with `claude plugin update pstack@cursor-plugins`. Other differences, such as the subagent tool and model names, are covered in `vendor/pstack/docs/harness/claude-code.md`.

Project route: this repo has `.claude/skills` and `.claude/agents` as symlinks to the `.cursor/` copies, plus `CLAUDE.md`, which imports `AGENTS.md`. Vendored skills are unprefixed, for example `/poteto-mode`. The symlink layout was created and committed, but it was not exercised inside Claude Code here. If your Claude Code version does not follow directory symlinks, replace them with copies.

### 2d. Other AGENTS.md-based agents (Codex, etc.)

pstack does not ship an adapter for these. The portable part is the repo itself:

- `AGENTS.md` (rules + `make check` + `tools/verify`).
- `.cursor/skills/verify-tasks-api/SKILL.md`.
- Any upstream `SKILL.md` you point the agent at by path, for example "follow .cursor/skills/tdd/SKILL.md".

Slash commands, subagent fan-out (`swarm`, `arena`, `interrogate`, `reflect`) and the model rule will not work as designed there.

## 3. First run

### 3.1 `/setup-pstack` [Cursor app]

Run `/setup-pstack` once per machine. It asks for a budget (unlimited / large / medium / small). It then writes `~/.cursor/rules/pstack-models.mdc`, an always-applied rule that maps roles such as "hardest tasks", "arena runners" and "reflect judgment" to model slugs. In Claude Code, `/pstack:setup-pstack` writes `~/.claude/rules/pstack-models.md`. Re-running it is idempotent and keeps your per-role overrides.

- The rule is user-level, not repo-level. That is why it is not committed here and was not run on the build box.
- If the project has no verification skill, setup offers `/create-verification-skill`. This repo already has one, so it should not.

### 3.2 `/create-verification-skill` [this repo: done by following the skill; the interactive run needs the Cursor app]

Upstream behaviour: the skill writes `.cursor/skills/verify-<app>/SKILL.md` with the sections Launch, Doctor, Drive, Evidence, Cleanup and Helpers. It also writes a `features/` map in which each feature file has exactly four H2s: `Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, `Gotchas`. It proves the skill once end to end.

In this repo, `.cursor/skills/verify-tasks-api/` was written by hand following `create-verification-skill/SKILL.md` and its `references/feature-map-example.md`:

- `SKILL.md` wraps `tools/verify`:
  - Launch: `serve` / `--start`.
  - Doctor: `doctor`.
  - Drive: `smoke --only`, `logs`, `fuzz`, plus curl.
  - Evidence: `artifacts/verify/<run_id>/`.
  - Cleanup: `stop`.
- `features/README.md` index, plus `health`, `create-task`, `read-task`, `list-tasks`, `update-task`, `delete-task` and `request-logs`.
- `docs/FEATURE_MAP.md` stays as the human-facing table.
- `tests/test_feature_map.py` fails if a feature file breaks the four-H2 shape, is missing from the index, or omits any check name or endpoint. This keeps the map from rotting silently.

The one-time proof was run on 2026-11-01 (Asia/Manila) **[verified]**:

```
uv run tools/verify serve --json                      # ok True, http://127.0.0.1:37827
uv run tools/verify doctor --json                     # healthy True, database ok, verify_server_alive True
uv run tools/verify smoke --only 'POST /tasks' --json # ok True, 3 passed / 0 failed
uv run tools/verify logs --status 409 --json          # the duplicate-title request id is in the log
uv run tools/verify stop --json                       # stopped True
# artifacts/verify/20261101T111515-ec157c/smoke.json still exists after stop
```

To regenerate interactively anyway, run `/create-verification-skill` in Cursor **[Cursor app]**. It should detect the existing skill. Prefer `/maintain-verification-skill` instead (§4).

### 3.3 `/poteto-mode` [Cursor app]

`/poteto-mode` is the main entry point. It classifies the task, picks a playbook, and runs it under the principles: prove it works, fix root causes, and encode lessons in structure. Type `/poteto-mode` followed by the task in the same message. Example prompts for this repo:

```
/poteto-mode add a `due_date` (optional ISO date) to tasks. README first, then openapi
(make openapi), then a thin slice with tests. Done means `make check` and
`uv run tools/verify all --start --json` are green and the feature map covers it.
```

```
/poteto-mode GET /tasks?status=doing sometimes returns tasks in insertion order and
sometimes not. Reproduce with tools/verify, find the root cause, fix it, and add a check
so it cannot come back.
```

```
/poteto-mode run `uv run tools/verify fuzz --start --max-examples 500` and close every
finding: README first, then code, then a regression test in tests/test_fuzz_regressions.py.
```

The first message must contain the task. If you type the mode alone, it waits.

## 4. Daily loop (only skills that exist in pstack 0.15.36)

Most pstack skills are `disable-model-invocation: true`, so they run only when you type the slash command. The exceptions in this repo are `setup-pstack` and `verify-tasks-api`, which an agent may pick up on its own.

| When | Command | What it does here |
|---|---|---|
| Start of day / resume | `/recall` | Rebuilds your recent working context from chat history and the shared record |
| Any change | `/poteto-mode <task>` | Main loop; it should end with `make check` + `tools/verify` evidence (AGENTS.md demands it) |
| You corrected the agent | `/correct` | Turns the repeated mistake into structure (architecture > types > lint > test > docs) and proves the check fails on the old mistake. Same rule as AGENTS.md's "every correction becomes a lint rule or test" |
| Weekly / after big API changes | `/maintain-verification-skill` | Parallel source readers per feature, one live session driving every feature, at most one PR of proven corrections to `verify-tasks-api` |
| Wide, independent work | `/swarm` | Fans out N workers and returns one report, e.g. "swarm: one worker per endpoint, fuzz with a different seed, report minimized failures" |
| Shape is uncertain | `/arena` | N candidates attempt the same task; it picks a base and grafts the best parts of the others, e.g. pagination design (offset vs cursor) |
| Before merging something risky | `/interrogate` | Adversarial review; only findings proven by a run survive, e.g. the PATCH null-handling or the duplicate-title race |
| End of a session | `/reflect` | Three reviewers over the transcript; each learning is routed to an edit on an existing skill (often `verify-tasks-api`) |
| Comments crept in | `/no-comments` | Comment Sicko subagent review; this repo also has `tests/test_repo_rules.py` |
| Explicit TDD | `/tdd` | Failing test first |
| Questions | `/how`, `/why`, `/poteto-help` | Code walkthroughs, rationale, pstack help |
| Long unattended work | `/show-me-your-work` | TSV decision log to audit later |

## 5. Cloud agents and parallelism [Cursor app]

- Several local agents in one checkout fight over the working tree, ports and build output. `tools/verify --start` already isolates the port, the SQLite file and the log per run under `.verify/<run_id>/`, so parallel verify runs in separate worktrees or clones are safe. Two agents editing the same working tree are still not safe.
- Cloud subagents are the cleanest isolation (guide 02): each gets its own VM and branch. Type `/in-cloud` before the task, or ask the parent chat to hand work to cloud subagents. The vendored `.cursor/skills` mean a cloud agent gets pstack and `verify-tasks-api` straight from the clone. It needs `uv sync` first; CI does exactly the same (`.github/workflows/ci.yml`).
- `/swarm` and `/arena` spawn the parallel workers for you. The model per role comes from `pstack-models.mdc`.
- Overnight runs (guide 07): give a checkable finish condition, an isolated worktree or cloud agent, and `/show-me-your-work`. `/loop` is Cursor's built-in wake mechanism, not a pstack skill. Example: "`/loop` until `make check` and `uv run tools/verify all --start --json` are green and fuzz with 1000 examples reports 0 failures; if truly stuck after a few hours, stop and write up why."
- See `docs/PROMPTS.md` → next steps for fuzz-swarm prompts tailored to this repo.

## 6. Pitfalls

- **Double install.** Vendored skills plus `/add-plugin pstack` gives duplicate commands. Pick one (§2b).
- **Vendored copies go stale.** Re-run `tools/sync-pstack` deliberately; it does not auto-update.
- **Model rule missing.** Without `/setup-pstack`, roles fall back to the chat model, so arena and reflect lose their cross-model diversity. The rule is per machine, so cloud VMs and teammates need their own.
- **Vague finish conditions.** "make it better" gives `/loop` and poteto-mode nothing to check. Name a command that passes or fails.
- **Trusting `make check` as proof.** It is the static and unit gate. Runtime proof is `tools/verify` evidence. The verification skill says so explicitly.
- **Typing the mode alone.** `/poteto-mode` with no task waits; put the task in the same message.
- **Killing servers by name.** Use `tools/verify stop`; it signals only the recorded process group.
- **`make clean` before reporting** deletes `artifacts/verify/` evidence.
- **SQLite is single-writer.** Parallel agents must each use `--start`, not share one `serve` instance and DB.
- **Box-specific (this build only):** `make` was not installed and was added to `~/.local/bin`. Docker files are untested.

## 7. Links

- pstack source: <https://github.com/cursor/plugins/tree/main/pstack> (vendored at `ae5650febf4320793844c12c4adaa937f417f8da`)
- Marketplace: <https://cursor.com/marketplace/cursor/pstack>
- Guide: <https://github.com/cursor/plugins/tree/main/pstack/docs/guide>. Most relevant: 01-setup, 02-poteto-mode, 06-verify-and-ship, 07-overnight, 10-recipes-and-pitfalls. Local copy: `vendor/pstack/docs/guide/`.
- Claude Code adapter: `vendor/pstack/docs/harness/claude-code.md`
- Cursor cloud subagents: <https://cursor.com/docs/subagents#cloud-subagents>
- This repo: `AGENTS.md`, `docs/FEATURE_MAP.md`, `docs/PROMPTS.md`, `.cursor/skills/verify-tasks-api/`
