# Porting this kit into another repo

Everything portable lives in **this folder** (`ontology/`). It has no dependency on the repo around it: docs use relative links,
`validate.py` finds its files relative to itself, and dependencies are pinned in `requirements.txt`.
(Gate 6 of `validate.py` fails if a doc link ever escapes the folder.)

## What you get after porting

- Docs and references (reusable as-is, or delete what you do not need).
- A working example ontology, SHACL shapes, sample data, competency questions.
- `validate.py`: parse, lint, reasoner, SHACL, competency questions, link check. One command.
- A reusable GitHub Actions workflow, and agent instructions (AGENTS snippet and a skill).

## Option A: copy the folder (simplest)

```bash
# from the root of your other repo
git clone --depth 1 https://github.com/angelaedora/semantic-ontologies /tmp/so
cp -R /tmp/so/ontology ./ontology          # pick any folder name you like
rm -rf /tmp/so
cd ontology && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python validate.py
```

## Option B: `npx degit` (no git history, easy to re-run)

```bash
npx degit angelaedora/semantic-ontologies/ontology ontology
# update later: npx degit angelaedora/semantic-ontologies/ontology ontology --force  (review the diff!)
```

Or with the GitHub CLI, no Node needed:

```bash
mkdir -p ontology && gh api repos/angelaedora/semantic-ontologies/tarball/main \
  | tar -xz --strip-components=2 -C ontology --wildcards '*/ontology/*'
```

## Option C: `git subtree` (keep pulling updates)

A plain `git subtree add` of this repo would nest the whole repo under your prefix. To get just the portable folder, use the
`ontology-only` branch, which CI in this repo rebuilds on every push to `main` (it is `git subtree split --prefix=ontology`):

```bash
git subtree add  --prefix=ontology https://github.com/angelaedora/semantic-ontologies ontology-only --squash
# later, to pull updates:
git subtree pull --prefix=ontology https://github.com/angelaedora/semantic-ontologies ontology-only --squash
```

Do not edit the files you want to keep customising inside the subtree if you plan to pull often; merge conflicts follow.
For a domain you own, Option A or B (copy once, then diverge) is usually better.

## After copying: what to rename

1. **Folder name**: `ontology/` can be anything. Nothing inside refers to it. If you rename it, change `path:` in the CI workflow (below).
2. **Namespace IRIs**: in `example/ontology.ttl`, `shapes.ttl`, `data/*.ttl` and `competency-questions/*.rq`, replace `https://example.org/agent-ops#` and `https://example.org/agent-ops/data/` with your own base IRI (find and replace; the prefix `:` can stay).
3. **Replace the example domain**: keep the *structure*: `ontology.ttl` (terms, definitions), `shapes.ttl` (rules), `data/valid.ttl` plus at least one `invalid-*.ttl` per rule, one `.rq` per competency question with `# CQ:` and `# expect:` lines.
4. **Several ontologies in one repo?** Put each under its own folder (for example `example/` becomes `my-domain/`) and run `python validate.py --dir my-domain` once per folder.
5. **Docs**: edit `README.md`, keep `references.md` honest. Delete `docs/` pages you do not want; Gate 6 will tell you which links broke.
6. **Licence**: this kit is MIT. Keep `LICENSE` or replace it with yours.

## Wire up CI (GitHub Actions)

### Easiest: call the reusable workflow from this repo

Create `.github/workflows/ontology.yml` in your repo:

```yaml
name: ontology
on:
  push:
    branches: [main]
  pull_request:
    paths: ["ontology/**"]
jobs:
  validate:
    uses: angelaedora/semantic-ontologies/.github/workflows/ontology-validate.yml@main
    with:
      path: ontology        # folder you copied into
      hermit: true          # also run HermiT via Java; set false for a fast Python-only run
```

Pin `@main` to a tag or commit SHA if you want it frozen.
Inputs: `path` (default `ontology`), `python-version` (default `3.12`), `hermit` (default `true`), `dir` (example folder inside `path`, default `example`).

### Or, no cross-repo dependency: copy the workflow

Copy `.github/workflows/ontology-validate.yml` from this repo into yours and call it with `uses: ./.github/workflows/ontology-validate.yml`.

### Or, just run the command

Any CI works: `cd ontology && pip install -r requirements.txt && python validate.py` (add `--hermit` with Java 11+ available).

## Make agents in the other repo ready

- Append [AGENTS.snippet.md](AGENTS.snippet.md) to your `AGENTS.md` (also read by Cursor, Codex and others; add `CLAUDE.md` if you use Claude Code).
- Copy [skills/ontology-engineering/SKILL.md](skills/ontology-engineering/SKILL.md) to `.cursor/skills/ontology-engineering/SKILL.md` (Cursor) or `.claude/skills/ontology-engineering/SKILL.md` (Claude Code). Adjust the folder name inside if you renamed `ontology/`.

## Updating later

Re-run Option B with `--force` into a scratch folder and diff, or use Option C. Your domain files (`example/`) are yours; upstream changes are mostly `validate.py`, `requirements.txt` and `docs/`.

## Verified (2026-12-10)

Each route below was run in a scratch repo on a clean checkout, and `python validate.py` ended with `OK: all gates passed`:

| Route | Result |
| --- | --- |
| Clone and copy, folder renamed to `knowledge/` | passed |
| `npx degit angelaedora/semantic-ontologies/ontology ontology` | passed |
| `gh api .../tarball/main \| tar ...` | passed |
| `git subtree add --prefix=docs-ontology ... ontology-only --squash` | passed |

The reusable workflow runs green from this repo's own `ci.yml` (including HermiT with Java 17). I did not test calling it from a different repository.
