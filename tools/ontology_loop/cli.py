import argparse
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

from ontology_loop import pr
from ontology_loop.config import LoopConfig, load_config
from ontology_loop.core import load_core
from ontology_loop.extract import extract
from ontology_loop.gates import GateResult, run_gates, run_validator, static_privacy
from ontology_loop.paths import KIT_DIRNAME, REPO_ROOT, Layout
from ontology_loop.propose import Proposer, choose_proposer
from ontology_loop.registry import Registry, bump
from ontology_loop.render import (
    CHANGELOG_TITLE,
    build,
    changelog_entry,
    pr_body,
    prepend_changelog,
)
from ontology_loop.sources import open_source
from ontology_loop.update import Change, update

MIN_KEY_LENGTH = 16


@dataclass
class Outcome:
    change: Change
    gate: GateResult
    body: str

    @property
    def title(self) -> str:
        c = self.change
        what = f"learn {len(c.added)} terms" if c.grew else "advance evidence"
        return f"feat(ontology): {what} from {c.records} new records (v{c.version})"


def hash_key() -> bytes:
    key = os.environ.get("ONTOLOGY_HASH_KEY", "")
    if len(key) < MIN_KEY_LENGTH:
        raise SystemExit(
            "ONTOLOGY_HASH_KEY is missing or shorter than 16 characters. "
            "Create one with `openssl rand -hex 32` and keep it secret."
        )
    return key.encode()


def write_outputs(layout: Layout, reg: Registry, change: Change, day: date) -> None:
    reg.save(layout.registry)
    layout.ontology.write_text(build(layout, reg))
    old = layout.changelog.read_text() if layout.changelog.exists() else CHANGELOG_TITLE
    layout.changelog.write_text(prepend_changelog(old, changelog_entry(change, day)))


def perform(
    layout: Layout, *, cfg: LoopConfig, proposer: Proposer, key: bytes, day: date, hermit: bool
) -> Outcome | None:
    reg = Registry.load(layout.registry)
    batch = open_source(cfg.source).read_since(reg.last_id)
    if not batch.records:
        return None
    evidence = extract(batch.records, cfg.source)
    change = update(
        reg,
        core=load_core(layout.core),
        ev=evidence,
        last_id=batch.last_id,
        cfg=cfg,
        proposer=proposer,
        key=key,
    )
    write_outputs(layout, reg, change, day)
    draft = pr_body(change, "(gates pending)", day)
    gate = run_gates(
        layout,
        records=batch.records,
        cfg=cfg.source,
        thresholds=cfg.thresholds,
        extra={"PR body": draft},
        hermit=hermit,
    )
    return Outcome(change, gate, pr_body(change, gate.log, day))


def _report(outcome: Outcome | None, body_file: Path) -> int:
    if outcome is None:
        print("No new records since the last run; nothing to do.")
        return 0
    body_file.parent.mkdir(parents=True, exist_ok=True)
    body_file.write_text(outcome.body)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a") as fh:
            fh.write(outcome.body)
    print(outcome.title)
    print(outcome.gate.log)
    print(f"PR body: {body_file}")
    return 0 if outcome.gate.ok else 1


def cmd_run(args: argparse.Namespace) -> int:
    key = hash_key()
    proposer = choose_proposer()
    day = date.fromisoformat(args.today) if args.today else datetime.now(UTC).date()
    root = Layout(REPO_ROOT)
    body_file = root.cache / "pr-body.md"
    if args.dry_run:
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(root.kit, Path(tmp) / KIT_DIRNAME)
            layout = Layout(Path(tmp))
            outcome = perform(
                layout,
                cfg=load_config(layout.config),
                proposer=proposer,
                key=key,
                day=day,
                hermit=args.hermit,
            )
            return _report(outcome, body_file)
    if not args.open_pr:
        outcome = perform(
            root,
            cfg=load_config(root.config),
            proposer=proposer,
            key=key,
            day=day,
            hermit=args.hermit,
        )
        return _report(outcome, body_file)
    worktree = pr.make_worktree(REPO_ROOT, root.cache / "worktree")
    try:
        layout = Layout(worktree)
        outcome = perform(
            layout,
            cfg=load_config(layout.config),
            proposer=proposer,
            key=key,
            day=day,
            hermit=args.hermit,
        )
        code = _report(outcome, body_file)
        if outcome is None or code != 0:
            return code
        pr.commit_and_push(worktree, outcome.title)
        opened = pr.open_or_update(worktree, outcome.title, body_file)
        print(f"{'Opened' if opened.created else 'Updated'} {opened.url}")
        return 0
    finally:
        pr.drop_worktree(REPO_ROOT, worktree)


def cmd_build(args: argparse.Namespace) -> int:
    layout = Layout(REPO_ROOT)
    fresh = build(layout, Registry.load(layout.registry))
    if args.check:
        if layout.ontology.read_text() != fresh:
            print("ontology.ttl is stale: run `uv run tools/ontology-update build`")
            return 1
        print("ontology.ttl matches core.ttl + learned.json")
        return 0
    layout.ontology.write_text(fresh)
    print(f"wrote {layout.ontology.relative_to(REPO_ROOT)}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    layout = Layout(REPO_ROOT)
    cfg = load_config(layout.config)
    validated = run_validator(layout, args.hermit)
    private = static_privacy(layout, cfg.thresholds, {})
    print(validated.log.strip())
    print(private.log)
    return 0 if validated.ok and private.ok else 1


def reject(layout: Layout, words: set[str], day: date) -> list[str]:
    reg = Registry.load(layout.registry)
    gone = {t.id for t in reg.terms if t.cue in words}
    reg.terms = [t for t in reg.terms if t.id not in gone]
    for t in reg.terms:
        t.broader = [b for b in t.broader if b not in gone]
    reg.relations = [r for r in reg.relations if r.a not in gone and r.b not in gone]
    reg.rejected = sorted({*reg.rejected, *words})
    reg.version = bump(reg.version, minor=False)
    reg.save(layout.registry)
    layout.ontology.write_text(build(layout, reg))
    lines = [
        f"- Rejected the word '{w}' by hand; it will not be proposed again." for w in sorted(words)
    ]
    entry = f"## {reg.version} ({day.isoformat()})\n\n" + "\n".join(lines) + "\n"
    old = layout.changelog.read_text() if layout.changelog.exists() else CHANGELOG_TITLE
    layout.changelog.write_text(prepend_changelog(old, entry))
    return sorted(gone)


def cmd_reject(args: argparse.Namespace) -> int:
    words = {w.lower() for w in args.words}
    gone = reject(Layout(REPO_ROOT), words, datetime.now(UTC).date())
    print(f"removed {gone or 'nothing'}; rejected {sorted(words)}")
    return 0


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="ontology-update", description="Living ontology loop")
    sub = ap.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="read new records, propose terms, gate, optionally open a PR")
    mode = run.add_mutually_exclusive_group()
    mode.add_argument("--open-pr", action="store_true", help="commit on a branch and open a PR")
    mode.add_argument("--dry-run", action="store_true", help="work on a temp copy, write nothing")
    run.add_argument("--hermit", action="store_true", help="also run HermiT (needs Java)")
    run.add_argument("--today", help="override the date (YYYY-MM-DD)")
    run.set_defaults(func=cmd_run)
    b = sub.add_parser("build", help="rebuild ontology.ttl from core.ttl + learned.json")
    b.add_argument("--check", action="store_true", help="fail if ontology.ttl is stale")
    b.set_defaults(func=cmd_build)
    c = sub.add_parser("check", help="validate.py plus the static privacy gate (CI-safe)")
    c.add_argument("--hermit", action="store_true")
    c.set_defaults(func=cmd_check)
    r = sub.add_parser("reject", help="remove learned terms by cue word and never propose them")
    r.add_argument("words", nargs="+")
    r.set_defaults(func=cmd_reject)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    code: int = args.func(args)
    return code


if __name__ == "__main__":
    sys.exit(main())
