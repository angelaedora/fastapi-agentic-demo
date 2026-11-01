import json
import os
import signal
import socket
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import requests

from verify_cli.paths import REPO_ROOT, STATE_DIR, STATE_FILE


@dataclass(frozen=True)
class ServerState:
    pid: int
    port: int
    base_url: str
    data_dir: str
    db_url: str
    log_file: str
    server_output: str

    @classmethod
    def load(cls) -> "ServerState | None":
        if not STATE_FILE.exists():
            return None
        return cls(**json.loads(STATE_FILE.read_text()))

    def save(self) -> None:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps(asdict(self), indent=2))


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port: int = sock.getsockname()[1]
        return port


def plan_start(run_id: str, port: int | None) -> tuple[list[str], dict[str, str], Path, int]:
    chosen = port or free_port()
    data_dir = STATE_DIR / run_id
    env = {
        "TASKS_DB_URL": f"sqlite:///{data_dir / 'tasks.db'}",
        "TASKS_LOG_FILE": str(data_dir / "app.jsonl"),
    }
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "tasks_api.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        str(chosen),
        "--no-access-log",
    ]
    return cmd, env, data_dir, chosen


def pid_alive(pid: int) -> bool:
    try:
        reaped, _ = os.waitpid(pid, os.WNOHANG)
    except ChildProcessError:
        reaped = 0
    if reaped == pid:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def health(base_url: str, timeout: float = 2.0) -> dict[str, object] | None:
    try:
        response = requests.get(f"{base_url}/health", timeout=timeout)
    except requests.RequestException:
        return None
    if response.status_code != 200:
        return None
    body: dict[str, object] = response.json()
    return body


def start(run_id: str, port: int | None, ready_timeout: float = 20.0) -> ServerState:
    existing = ServerState.load()
    if existing and pid_alive(existing.pid):
        raise RuntimeError(
            f"a verify server is already running (pid {existing.pid}, {existing.base_url}); "
            "run `tools/verify stop` first or target it with --base-url"
        )
    cmd, env, data_dir, chosen = plan_start(run_id, port)
    data_dir.mkdir(parents=True, exist_ok=True)
    output_path = data_dir / "server.out"
    with output_path.open("w") as output:
        process = subprocess.Popen(
            cmd,
            cwd=REPO_ROOT,
            env={**os.environ, **env},
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    state = ServerState(
        pid=process.pid,
        port=chosen,
        base_url=f"http://127.0.0.1:{chosen}",
        data_dir=str(data_dir),
        db_url=env["TASKS_DB_URL"],
        log_file=env["TASKS_LOG_FILE"],
        server_output=str(output_path),
    )
    deadline = time.monotonic() + ready_timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"server exited with {process.returncode}; see {output_path}")
        body = health(state.base_url, timeout=0.5)
        if body and body.get("status") == "ok":
            state.save()
            return state
        time.sleep(0.2)
    os.killpg(process.pid, signal.SIGTERM)
    raise RuntimeError(f"server not ready within {ready_timeout}s; see {output_path}")


def stop(state: ServerState, timeout: float = 10.0) -> bool:
    stopped = False
    if pid_alive(state.pid):
        os.killpg(state.pid, signal.SIGTERM)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and pid_alive(state.pid):
            time.sleep(0.1)
        if pid_alive(state.pid):
            os.killpg(state.pid, signal.SIGKILL)
        stopped = True
    STATE_FILE.unlink(missing_ok=True)
    return stopped
