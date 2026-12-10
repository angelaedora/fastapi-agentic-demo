import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from ontology_loop.paths import APP_DIRNAME, KIT_DIRNAME

BRANCH = "ontology/auto-update"
BOT_NAME = "living-ontology[bot]"
BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"


def git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return proc.stdout.strip()


def base_branch() -> str:
    return os.environ.get("ONTOLOGY_BASE", "main")


def make_worktree(repo: Path, where: Path) -> Path:
    base = base_branch()
    git(repo, "fetch", "--quiet", "origin", base)
    if where.exists():
        subprocess.run(["git", "worktree", "remove", "--force", str(where)], cwd=repo, check=False)
        shutil.rmtree(where, ignore_errors=True)
    git(repo, "worktree", "prune")
    git(repo, "worktree", "add", "--quiet", "--detach", str(where), f"origin/{base}")
    return where


def drop_worktree(repo: Path, where: Path) -> None:
    subprocess.run(["git", "worktree", "remove", "--force", str(where)], cwd=repo, check=False)


def _identity(cwd: Path) -> list[str]:
    has = subprocess.run(
        ["git", "config", "user.email"], cwd=cwd, capture_output=True, text=True, check=False
    )
    return (
        []
        if has.stdout.strip()
        else ["-c", f"user.name={BOT_NAME}", "-c", f"user.email={BOT_EMAIL}"]
    )


@dataclass(frozen=True)
class PullRequest:
    url: str
    created: bool


def commit_and_push(worktree: Path, title: str) -> None:
    git(worktree, "switch", "--quiet", "-C", BRANCH)
    git(worktree, "add", f"{KIT_DIRNAME}/{APP_DIRNAME}")
    git(worktree, *_identity(worktree), "commit", "--quiet", "-m", title)
    git(worktree, "push", "--quiet", "--force", "origin", f"HEAD:refs/heads/{BRANCH}")


def _gh(cwd: Path, *args: str) -> str:
    proc = subprocess.run(["gh", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return proc.stdout.strip()


def open_or_update(worktree: Path, title: str, body_file: Path) -> PullRequest:
    found = _gh(
        worktree,
        "pr",
        "list",
        "--head",
        BRANCH,
        "--state",
        "open",
        "--json",
        "url",
        "--jq",
        ".[0].url // empty",
    )
    if found:
        _gh(worktree, "pr", "edit", found, "--title", title, "--body-file", str(body_file))
        return PullRequest(found, created=False)
    url = _gh(
        worktree,
        "pr",
        "create",
        "--base",
        base_branch(),
        "--head",
        BRANCH,
        "--title",
        title,
        "--body-file",
        str(body_file),
    )
    return PullRequest(url.splitlines()[-1], created=True)
