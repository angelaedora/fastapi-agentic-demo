import argparse
import json
import os
import sys
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any

from verify_cli import checks, fuzz, logs, server
from verify_cli.contract import Contract
from verify_cli.paths import ARTIFACTS_DIR, OPENAPI_PATH, REPO_ROOT

DEFAULT_BASE_URL = "http://127.0.0.1:8000"


class Target:
    def __init__(self, base_url: str, log_file: Path | None, started: server.ServerState | None):
        self.base_url = base_url
        self.log_file = log_file
        self.started = started


def add_common_options(parser: argparse.ArgumentParser, *, defaults: bool) -> None:
    def default(value: object) -> object:
        return value if defaults else argparse.SUPPRESS

    parser.add_argument("--base-url", default=default(None), help="target a running server")
    parser.add_argument("--log-file", type=Path, default=default(None), help="JSON log to read")
    parser.add_argument(
        "--json", action="store_true", default=default(False), help="emit one JSON document"
    )
    parser.add_argument(
        "--dry-run", action="store_true", default=default(False), help="plan only; no side effects"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tools/verify",
        description=(
            "Drive the tasks API like a client and prove behavior. "
            "Every command supports --json for machine-readable output and --dry-run "
            "to print what would happen without starting processes, sending requests, "
            "or writing files."
        ),
    )
    add_common_options(parser, defaults=True)
    common = argparse.ArgumentParser(add_help=False)
    add_common_options(common, defaults=False)
    sub = parser.add_subparsers(dest="command", required=True)
    original_add_parser = sub.add_parser

    def add_parser(name: str, **kwargs: Any) -> argparse.ArgumentParser:
        return original_add_parser(name, parents=[common], **kwargs)

    sub.add_parser = add_parser  # type: ignore[method-assign]

    serve = sub.add_parser("serve", help="start an isolated server (own port, db, log)")
    serve.add_argument("--port", type=int)
    sub.add_parser("stop", help="stop the server started by `serve`")
    sub.add_parser("doctor", help="read-only: is the target worth driving?")
    sub.add_parser("coverage", help="compare smoke checks against docs/openapi.yaml")

    for name, text in (
        ("smoke", "run endpoint smoke checks, validating every response against the contract"),
        ("all", "doctor + coverage + smoke + log correlation; the done-check for any change"),
    ):
        command = sub.add_parser(name, help=text)
        command.add_argument("--only", action="append", help="check name or 'METHOD /path'")
        command.add_argument("--start", action="store_true", help="start and stop own server")
        command.add_argument("--no-contract", action="store_true", help="skip schema checks")

    log_cmd = sub.add_parser("logs", help="tail/grep the app's structured JSON logs")
    log_cmd.add_argument("--grep", help="regex over the JSON line")
    log_cmd.add_argument("--request-id")
    log_cmd.add_argument("--status", type=int)
    log_cmd.add_argument("--tail", type=int, default=20)

    fuzz_cmd = sub.add_parser("fuzz", help="schemathesis property-based fuzz run")
    fuzz_cmd.add_argument("--start", action="store_true", help="start and stop own server")
    fuzz_cmd.add_argument("--max-examples", type=int, default=100)
    fuzz_cmd.add_argument("--seed", type=int)

    sub.add_parser("list", help="list smoke checks and the endpoint each covers")
    return parser


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, default=str))
        return
    for key, value in payload.items():
        if isinstance(value, list) and value and isinstance(value[0], dict):
            print(f"{key}:")
            for item in value:
                print("  " + "  ".join(f"{k}={v}" for k, v in item.items() if v not in ("", None)))
        else:
            print(f"{key}: {value}")


def resolve_log_file(args: argparse.Namespace, state: server.ServerState | None) -> Path | None:
    if args.log_file:
        return Path(args.log_file)
    if state:
        return Path(state.log_file)
    configured = os.environ.get("TASKS_LOG_FILE", "logs/app.jsonl")
    return REPO_ROOT / configured if configured else None


@contextmanager
def target(args: argparse.Namespace, run_id: str) -> Iterator[Target]:
    if getattr(args, "start", False):
        state = server.start(run_id, None)
        try:
            yield Target(state.base_url, Path(state.log_file), state)
        finally:
            server.stop(state)
        return
    saved = server.ServerState.load()
    if args.base_url:
        yield Target(args.base_url.rstrip("/"), resolve_log_file(args, None), None)
    elif saved and server.pid_alive(saved.pid):
        yield Target(saved.base_url, resolve_log_file(args, saved), None)
    else:
        yield Target(DEFAULT_BASE_URL, resolve_log_file(args, None), None)


def save_evidence(run_id: str, name: str, payload: dict[str, Any]) -> Path:
    directory = ARTIFACTS_DIR / run_id
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}.json"
    path.write_text(json.dumps(payload, indent=2, default=str))
    return path


def doctor(base_url: str) -> dict[str, Any]:
    body = server.health(base_url)
    saved = server.ServerState.load()
    return {
        "base_url": base_url,
        "healthy": bool(body and body.get("status") == "ok"),
        "health": body,
        "contract_present": OPENAPI_PATH.exists(),
        "verify_server": asdict(saved) if saved else None,
        "verify_server_alive": bool(saved and server.pid_alive(saved.pid)),
    }


def run_smoke(args: argparse.Namespace, tgt: Target, run_id: str) -> dict[str, Any]:
    contract = None if args.no_contract or not OPENAPI_PATH.exists() else Contract(OPENAPI_PATH)
    ctx = checks.Context(base_url=tgt.base_url, run_id=run_id, contract=contract)
    results = [checks.run_check(ctx, c) for c in checks.select_checks(args.only)]
    return {
        "base_url": tgt.base_url,
        "contract": str(OPENAPI_PATH.relative_to(REPO_ROOT)) if contract else None,
        "passed": sum(r.ok for r in results),
        "failed": sum(not r.ok for r in results),
        "results": [asdict(r) for r in results],
    }


def correlate_logs(log_file: Path | None, results: list[dict[str, Any]]) -> dict[str, Any]:
    if log_file is None or not log_file.exists():
        return {"ok": None, "skipped": f"log file not found: {log_file}"}
    time.sleep(0.2)
    entries = logs.read_entries(log_file)
    by_id = {e.get("request_id"): e for e in entries if e.get("event") == "request"}
    missing = [
        r["request_id"]
        for r in results
        if r["request_id"] and by_id.get(r["request_id"], {}).get("status") != r["status"]
    ]
    return {"ok": not missing, "log_file": str(log_file), "missing_or_mismatched": missing}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run_id = time.strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]
    payload: dict[str, Any] = {"command": args.command, "run_id": run_id, "dry_run": args.dry_run}
    try:
        ok = dispatch(args, run_id, payload)
    except RuntimeError as exc:
        payload.update(ok=False, error=str(exc))
        emit(payload, args.json)
        return 2
    payload["ok"] = ok
    emit(payload, args.json)
    return 0 if ok else 1


def dispatch(args: argparse.Namespace, run_id: str, payload: dict[str, Any]) -> bool:
    local = LOCAL_COMMANDS.get(args.command)
    if local is not None:
        return local(args, run_id, payload)
    if args.dry_run:
        return plan_only(args, run_id, payload)
    with target(args, run_id) as tgt:
        return REMOTE_COMMANDS[args.command](args, tgt, run_id, payload)


def cmd_list(args: argparse.Namespace, run_id: str, payload: dict[str, Any]) -> bool:
    payload["checks"] = [c.plan() for c in checks.CHECKS]
    return True


def cmd_serve(args: argparse.Namespace, run_id: str, payload: dict[str, Any]) -> bool:
    cmd, env, data_dir, port = server.plan_start(run_id, args.port)
    if args.dry_run:
        payload.update(would_run=cmd, env=env, data_dir=str(data_dir), port=port)
        return True
    payload["server"] = asdict(server.start(run_id, args.port))
    return True


def cmd_stop(args: argparse.Namespace, run_id: str, payload: dict[str, Any]) -> bool:
    state = server.ServerState.load()
    if state is None:
        payload["detail"] = "no verify server recorded in .verify/server.json"
    elif args.dry_run:
        payload["would_stop_pid"] = state.pid
    else:
        payload.update(pid=state.pid, stopped=server.stop(state))
    return True


def cmd_logs(args: argparse.Namespace, run_id: str, payload: dict[str, Any]) -> bool:
    log_file = resolve_log_file(args, server.ServerState.load())
    if args.dry_run:
        payload["would_read"] = str(log_file)
        return True
    entries = logs.read_entries(log_file) if log_file else []
    payload.update(
        log_file=str(log_file),
        entries=logs.select(entries, args.grep, args.request_id, args.status, args.tail),
    )
    return True


def cmd_coverage(args: argparse.Namespace, run_id: str, payload: dict[str, Any]) -> bool:
    result = checks.coverage(Contract(OPENAPI_PATH))
    payload.update(result)
    return not any(result.values())


def cmd_doctor(args: argparse.Namespace, tgt: Target, run_id: str, payload: dict[str, Any]) -> bool:
    report = doctor(tgt.base_url)
    payload.update(report)
    return bool(report["healthy"])


def cmd_smoke(args: argparse.Namespace, tgt: Target, run_id: str, payload: dict[str, Any]) -> bool:
    report = run_smoke(args, tgt, run_id)
    payload.update(report)
    payload["evidence"] = str(save_evidence(run_id, "smoke", payload))
    return bool(report["failed"] == 0)


def cmd_fuzz(args: argparse.Namespace, tgt: Target, run_id: str, payload: dict[str, Any]) -> bool:
    report_dir = ARTIFACTS_DIR / run_id / "fuzz"
    cmd = fuzz.plan(tgt.base_url, report_dir, args.max_examples, args.seed)
    result = fuzz.run(cmd, report_dir)
    payload.update(base_url=tgt.base_url, command_line=cmd, **result)
    payload["evidence"] = str(save_evidence(run_id, "fuzz", payload))
    return result["exit_code"] == 0


def run_all(args: argparse.Namespace, tgt: Target, run_id: str, payload: dict[str, Any]) -> bool:
    payload["doctor"] = doctor(tgt.base_url)
    if not payload["doctor"]["healthy"]:
        payload["evidence"] = str(save_evidence(run_id, "all", payload))
        return False
    payload["coverage"] = checks.coverage(Contract(OPENAPI_PATH))
    payload["smoke"] = run_smoke(args, tgt, run_id)
    payload["logs"] = correlate_logs(tgt.log_file, payload["smoke"]["results"])
    payload["evidence"] = str(save_evidence(run_id, "all", payload))
    return bool(
        payload["smoke"]["failed"] == 0
        and not any(payload["coverage"].values())
        and payload["logs"]["ok"] is not False
    )


LOCAL_COMMANDS = {
    "list": cmd_list,
    "serve": cmd_serve,
    "stop": cmd_stop,
    "logs": cmd_logs,
    "coverage": cmd_coverage,
}


def plan_only(args: argparse.Namespace, run_id: str, payload: dict[str, Any]) -> bool:
    if getattr(args, "start", False):
        cmd, env, _, port = server.plan_start(run_id, None)
        payload["would_start"] = {"command": cmd, "env": env, "port": port}
        base_url = f"http://127.0.0.1:{port}"
    else:
        base_url = args.base_url or DEFAULT_BASE_URL
    payload["base_url"] = base_url
    if args.command in {"smoke", "all"}:
        payload["would_run"] = [c.plan() for c in checks.select_checks(args.only)]
    if args.command == "fuzz":
        report_dir = ARTIFACTS_DIR / run_id / "fuzz"
        payload["would_run"] = fuzz.plan(base_url, report_dir, args.max_examples, args.seed)
    if args.command == "doctor":
        payload["would_request"] = f"GET {base_url}/health"
    return True


REMOTE_COMMANDS = {
    "doctor": cmd_doctor,
    "smoke": cmd_smoke,
    "all": run_all,
    "fuzz": cmd_fuzz,
}


if __name__ == "__main__":
    sys.exit(main())
