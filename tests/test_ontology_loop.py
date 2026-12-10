import json
import os
import shutil
import subprocess
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ontology_loop import pr
from ontology_loop.cli import Outcome, perform, reject
from ontology_loop.config import LoopConfig, load_config
from ontology_loop.gates import record_leaks, scan_text
from ontology_loop.paths import REPO_ROOT, Layout
from ontology_loop.propose import Candidate, Existing, HeuristicProposer, LlmProposer
from ontology_loop.registry import Registry
from ontology_loop.render import build
from tasks_api.settings import Settings

KEY = b"test-key-not-a-secret-0123456789"
BATCH_ONE = [
    ("Write README for the API", "Client-facing usage doc for the API"),
    ("Write tests for pagination", "Cover limit and offset in the API"),
    ("Write onboarding doc", "Explain the API and the verify skill to new agents"),
    ("Fix webhook retries", "Webhook client retries forever; ask Maria Santos"),
    ("Fix flaky webhook test", "Webhook signature test fails on CI"),
    ("Fix login timeout", "Contact angel.halili@example.com or call +63 917 555 1234"),
    ("Review webhook secret", "Rotate the webhook secret, see https://internal.example.net/x"),
]
BATCH_TWO = [
    ("Deploy the API to staging", "First deployment with a persistent volume"),
    ("Deploy monitoring dashboard", "Dashboard for latency metrics"),
    ("Deploy webhook relay", "Relay so the webhook reaches staging"),
    ("Add alert for latency", "Alert when latency metrics go up in staging"),
    ("Add alert for errors", "Alert on error metrics for the deployment"),
    ("Add metrics to the webhook", "Latency metrics for webhook calls in staging"),
]
PII = ["maria", "santos", "angel.halili", "example.com", "917 555", "internal.example"]


@pytest.fixture
def layout(tmp_path: Path) -> Layout:
    shutil.copytree(REPO_ROOT / "ontology", tmp_path / "repo" / "ontology")
    return Layout(tmp_path / "repo")


def seed(client: TestClient, rows: list[tuple[str, str]]) -> None:
    for title, description in rows:
        response = client.post("/tasks", json={"title": title, "description": description})
        assert response.status_code == 201, response.text


def config_for(layout: Layout, settings: Settings) -> LoopConfig:
    return load_config(
        layout.config, env={"ONTOLOGY_SOURCE": "sqlite", "TASKS_DB_URL": settings.db_url}
    )


def run_once(layout: Layout, cfg: LoopConfig, day: date) -> Outcome | None:
    return perform(layout, cfg=cfg, proposer=HeuristicProposer(), key=KEY, day=day, hermit=False)


def every_file(layout: Layout) -> str:
    return "\n".join(p.read_text() for p in layout.app.rglob("*") if p.is_file()).lower()


def test_two_iterations_grow_the_ontology_and_stay_valid(
    layout: Layout, client: TestClient, settings: Settings
) -> None:
    cfg = config_for(layout, settings)
    seed(client, BATCH_ONE)
    first = run_once(layout, cfg, date(2026, 12, 10))
    assert first is not None
    assert first.gate.ok, first.gate.log
    reg_one = Registry.load(layout.registry)
    assert reg_one.version == "0.2.0"
    assert reg_one.last_id == len(BATCH_ONE)
    assert {"WriteTask", "FixTask", "topic-webhook", "topic-api"} <= {t.id for t in reg_one.terms}

    seed(client, BATCH_TWO)
    second = run_once(layout, cfg, date(2026, 12, 17))
    assert second is not None
    assert second.gate.ok, second.gate.log
    reg_two = Registry.load(layout.registry)
    assert reg_two.version == "0.3.0"
    assert reg_two.last_id == len(BATCH_ONE) + len(BATCH_TWO)
    assert len(reg_two.terms) > len(reg_one.terms)
    assert {"DeployTask", "AddTask", "topic-staging", "topic-metric"} <= {
        t.id for t in reg_two.terms
    }
    assert any({r.a, r.b} == {"topic-latency", "topic-metric"} for r in reg_two.relations)

    text = every_file(layout) + second.body.lower() + first.body.lower()
    assert [p for p in PII if p in text] == []
    assert "## 0.3.0 (2026-12-17)" in layout.changelog.read_text()
    assert layout.ontology.read_text() == build(layout, reg_two)


def test_no_new_records_changes_nothing(
    layout: Layout, client: TestClient, settings: Settings
) -> None:
    cfg = config_for(layout, settings)
    seed(client, BATCH_ONE)
    assert run_once(layout, cfg, date(2026, 12, 10)) is not None
    before = layout.registry.read_text()
    assert run_once(layout, cfg, date(2026, 12, 11)) is None
    assert layout.registry.read_text() == before


def test_words_below_the_threshold_are_kept_only_as_keyed_hashes(
    layout: Layout, client: TestClient, settings: Settings
) -> None:
    cfg = config_for(layout, settings)
    seed(client, [("Fix one thing", "zebrafish"), ("Fix another", "zebrafish")])
    outcome = run_once(layout, cfg, date(2026, 12, 10))
    assert outcome is not None
    assert "zebrafish" not in every_file(layout)
    assert Registry.load(layout.registry).pending
    seed(client, [("Fix third", "zebrafish")])
    run_once(layout, cfg, date(2026, 12, 11))
    assert "topic-zebrafish" in {t.id for t in Registry.load(layout.registry).terms}


def test_new_fields_and_status_values_are_learned_from_any_source(
    layout: Layout, tmp_path: Path
) -> None:
    rows = [
        {"id": i, "title": f"Ship part {i}", "status": "blocked", "priority": 2}
        for i in range(1, 5)
    ]
    feed = tmp_path / "records.jsonl"
    feed.write_text("\n".join(json.dumps(r) for r in rows))
    cfg = load_config(
        layout.config, env={"ONTOLOGY_SOURCE": "jsonl", "ONTOLOGY_SOURCE_FILE": str(feed)}
    )
    outcome = run_once(layout, cfg, date(2026, 12, 10))
    assert outcome is not None
    assert outcome.gate.ok, outcome.gate.log
    terms = {t.id: t for t in Registry.load(layout.registry).terms}
    assert terms["priority"].xsd == "integer"
    assert terms["status-blocked"].kind == "status"
    assert "ShipTask" in terms


def test_rejected_words_are_removed_and_never_proposed_again(
    layout: Layout, client: TestClient, settings: Settings
) -> None:
    cfg = config_for(layout, settings)
    seed(client, BATCH_ONE)
    run_once(layout, cfg, date(2026, 12, 10))
    assert reject(layout, {"webhook"}, date(2026, 12, 11)) == ["topic-webhook"]
    seed(client, [(f"Fix webhook bug {n}", "webhook again") for n in ("a", "b", "c")])
    run_once(layout, cfg, date(2026, 12, 12))
    reg = Registry.load(layout.registry)
    assert "webhook" in reg.rejected
    assert "topic-webhook" not in {t.id for t in reg.terms}


def test_privacy_scan_flags_pii_and_secrets() -> None:
    text = "mail me at a.b@corp.io, call +1 415 555 0100, key sk-abcdefghijklmnop, host 10.1.2.3"
    kinds = {p.split(": ", 1)[1] for p in scan_text("x", text)}
    assert kinds == {"email-like text", "phone-like number", "secret-like token", "IP address"}
    assert scan_text("x", "## 0.3.0 (2026-12-17) see https://www.w3.org/ns/shacl#") == []


def test_raw_record_text_in_output_fails_the_leak_gate() -> None:
    cfg = load_config(REPO_ROOT / "ontology" / "tasks-app" / "loop.toml", env={})
    records: list[dict[str, object]] = [
        {"id": 1, "title": "Rotate the staging webhook secret", "description": None}
    ]
    leaked = {"ontology.ttl": 'rdfs:label "Rotate the staging webhook secret"'}
    assert record_leaks(leaked, records, cfg.source) == ["a raw 'title' value appears verbatim"]
    assert record_leaks({"ontology.ttl": "topic webhook"}, records, cfg.source) == []


def fake_llm(content: dict[str, object]) -> LlmProposer:
    def transport(
        url: str, payload: dict[str, object], headers: dict[str, str]
    ) -> dict[str, object]:
        assert url == "https://llm.test/v1/chat/completions"
        assert "zebra" not in json.dumps(payload["messages"]).lower()
        return {"choices": [{"message": {"content": json.dumps(content)}}]}

    return LlmProposer("k", "https://llm.test/v1", "m", transport)


def test_llm_proposer_output_is_sanitized() -> None:
    cands = [
        Candidate("topic:doc", "topic", "doc", "docs", 5),
        Candidate("topic:maria", "topic", "maria", "maria", 3),
        Candidate("topic:api", "topic", "api", "api", 4),
    ]
    existing = [Existing("topic-documentation", "topic", "documentation")]
    proposer = fake_llm(
        {
            "decisions": [
                {"key": "topic:doc", "action": "merge", "merge_into": "topic-documentation"},
                {"key": "topic:maria", "action": "decline"},
                {
                    "key": "topic:api",
                    "action": "accept",
                    "label": "<script>",
                    "broader": "Interfaces",
                },
            ]
        }
    )
    decisions = {d.key: d for d in proposer.decide(cands, existing)}
    assert decisions["topic:doc"].merge_into == "topic-documentation"
    assert decisions["topic:maria"].action == "decline"
    assert decisions["topic:api"].label == "api"
    assert decisions["topic:api"].broader == "Interfaces"


def test_llm_failure_falls_back_to_rules() -> None:
    proposer = fake_llm({"unexpected": True})
    decisions = proposer.decide([Candidate("topic:api", "topic", "api", "api", 4)], [])
    assert [d.action for d in decisions] == ["accept"]
    assert "fell back" in proposer.note


def test_committed_ontology_matches_core_and_registry() -> None:
    layout = Layout(REPO_ROOT)
    assert layout.ontology.read_text() == build(layout, Registry.load(layout.registry))


def test_committed_registry_starts_from_the_hand_written_core() -> None:
    reg = Registry.load(Layout(REPO_ROOT).registry)
    assert (reg.terms, reg.relations, reg.pending) == ([], [], {})


def test_raw_sample_cache_is_gitignored() -> None:
    probe = subprocess.run(
        ["git", "check-ignore", "-q", ".ontology-cache/pr-body.md"], cwd=REPO_ROOT, check=False
    )
    assert probe.returncode == 0


def test_open_pr_pushes_one_branch_and_creates_then_updates_one_pr(
    tmp_path: Path, client: TestClient, settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    remote, work = tmp_path / "remote.git", tmp_path / "work"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
    subprocess.run(["git", "clone", "-q", str(remote), str(work)], check=True)
    shutil.copytree(REPO_ROOT / "ontology", work / "ontology")
    ident = ["-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "add", "."], cwd=work, check=True)
    subprocess.run(["git", *ident, "commit", "-qm", "init"], cwd=work, check=True)
    subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=work, check=True)
    calls = tmp_path / "gh-calls.txt"
    fake = tmp_path / "bin" / "gh"
    fake.parent.mkdir()
    fake.write_text(
        "#!/bin/sh\n"
        f'echo "$@" >> {calls}\n'
        'case "$*" in *"pr list"*) [ -e ' + f"{calls}.made" + " ] && echo https://pr/1 ;; "
        '*"pr create"*) touch ' + f"{calls}.made" + "; echo https://pr/1 ;; esac\nexit 0\n"
    )
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
    seed(client, BATCH_ONE)
    for expected_created in (True, False):
        tree = pr.make_worktree(work, tmp_path / "wt")
        layout = Layout(tree)
        cfg = replace(config_for(layout, settings))
        outcome = run_once(layout, cfg, date(2026, 12, 10))
        assert outcome is not None
        assert outcome.gate.ok
        body = tmp_path / "body.md"
        body.write_text(outcome.body)
        pr.commit_and_push(tree, outcome.title)
        opened = pr.open_or_update(tree, outcome.title, body)
        pr.drop_worktree(work, tree)
        assert opened == pr.PullRequest("https://pr/1", created=expected_created)
    heads = subprocess.run(
        ["git", "ls-remote", "--heads", str(remote)], capture_output=True, text=True, check=True
    ).stdout
    assert "refs/heads/ontology/auto-update" in heads
    log = calls.read_text()
    assert log.count("pr create") == 1
    assert log.count("pr edit") == 1
