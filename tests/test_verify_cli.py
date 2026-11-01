import json
from pathlib import Path

import pytest

from verify_cli import checks, cli, logs, paths


def run_json(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, dict[str, object]]:
    code = cli.main(["--json", *argv])
    return code, json.loads(capsys.readouterr().out)


def test_dry_run_smoke_plans_every_check_without_side_effects(
    capsys: pytest.CaptureFixture[str],
) -> None:
    before = sorted(paths.REPO_ROOT.glob(".verify/*")), sorted(paths.ARTIFACTS_DIR.glob("*"))
    code, payload = run_json(capsys, "--dry-run", "smoke", "--start")
    after = sorted(paths.REPO_ROOT.glob(".verify/*")), sorted(paths.ARTIFACTS_DIR.glob("*"))
    assert code == 0
    assert payload["dry_run"] is True
    planned = payload["would_run"]
    assert isinstance(planned, list)
    assert [p["check"] for p in planned] == [c.name for c in checks.CHECKS]
    assert "would_start" in payload
    assert before == after


def test_dry_run_fuzz_shows_schemathesis_command(capsys: pytest.CaptureFixture[str]) -> None:
    code, payload = run_json(capsys, "--dry-run", "--base-url", "http://x:1", "fuzz")
    assert code == 0
    command = payload["would_run"]
    assert isinstance(command, list)
    assert command[1:4] == ["run", "docs/openapi.yaml", "--url"]
    assert "http://x:1" in command


def test_only_filter_pulls_in_create_when_a_check_needs_a_task() -> None:
    names = [c.name for c in checks.select_checks(["PATCH /tasks/{task_id}"])]
    assert names == ["tasks.create", "tasks.update", "tasks.update.missing"]


def test_logs_select_filters_and_tails(tmp_path: Path) -> None:
    log_file = tmp_path / "app.jsonl"
    lines = [{"request_id": f"r{i}", "status": 200 if i % 2 else 404} for i in range(6)]
    log_file.write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
    entries = logs.read_entries(log_file)
    assert len(entries) == 6
    assert [e["request_id"] for e in logs.select(entries, status=404, tail=2)] == ["r2", "r4"]
    assert logs.select(entries, grep='"r5"') == [lines[5]]


def test_global_flags_work_after_the_subcommand(capsys: pytest.CaptureFixture[str]) -> None:
    code = cli.main(["list", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["command"] == "list"
