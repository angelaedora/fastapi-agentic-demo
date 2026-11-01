import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import requests

from verify_cli.contract import Contract

MISSING_ID = 2_147_483_000


@dataclass
class Context:
    base_url: str
    run_id: str
    contract: Contract | None
    session: requests.Session = field(default_factory=requests.Session)
    task_id: int | None = None
    request_ids: list[str] = field(default_factory=list)
    _counter: int = 0

    @property
    def title(self) -> str:
        return f"verify {self.run_id}"

    def call(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        self._counter += 1
        request_id = f"verify-{self.run_id}-{self._counter}"
        self.request_ids.append(request_id)
        headers = {"x-request-id": request_id, **kwargs.pop("headers", {})}
        return self.session.request(
            method, f"{self.base_url}{path}", headers=headers, timeout=10, **kwargs
        )


@dataclass
class CheckResult:
    name: str
    endpoint: str
    ok: bool
    status: int | None = None
    detail: str = ""
    contract_error: str | None = None
    request_id: str | None = None
    duration_ms: float = 0.0


@dataclass(frozen=True)
class Check:
    name: str
    endpoint: str
    method: str
    path: str
    expect: int
    run: Callable[[Context], tuple[requests.Response, str | None]]

    def plan(self) -> dict[str, object]:
        return {
            "check": self.name,
            "endpoint": self.endpoint,
            "request": f"{self.method} {self.path}",
            "expect_status": self.expect,
        }


def _require_id(ctx: Context) -> int:
    if ctx.task_id is None:
        raise RuntimeError("no task created yet; run tasks.create first")
    return ctx.task_id


def _health(ctx: Context) -> tuple[requests.Response, str | None]:
    response = ctx.call("GET", "/health")
    body = response.json()
    return response, None if body.get("status") == "ok" else f"unexpected body {body}"


def _create(ctx: Context) -> tuple[requests.Response, str | None]:
    response = ctx.call("POST", "/tasks", json={"title": ctx.title, "description": "smoke"})
    if response.status_code != 201:
        return response, None
    body = response.json()
    ctx.task_id = body["id"]
    if response.headers.get("location") != f"/tasks/{body['id']}":
        return response, f"bad Location header {response.headers.get('location')!r}"
    if body["status"] != "todo":
        return response, f"default status should be todo, got {body['status']!r}"
    return response, None


def _create_duplicate(ctx: Context) -> tuple[requests.Response, str | None]:
    return ctx.call("POST", "/tasks", json={"title": ctx.title.upper()}), None


def _create_invalid(ctx: Context) -> tuple[requests.Response, str | None]:
    return ctx.call("POST", "/tasks", json={"title": "", "status": "later"}), None


def _get(ctx: Context) -> tuple[requests.Response, str | None]:
    task_id = _require_id(ctx)
    response = ctx.call("GET", f"/tasks/{task_id}")
    if response.ok and response.json()["title"] != ctx.title:
        return response, "title mismatch"
    return response, None


def _get_missing(ctx: Context) -> tuple[requests.Response, str | None]:
    return ctx.call("GET", f"/tasks/{MISSING_ID}"), None


def _list(ctx: Context) -> tuple[requests.Response, str | None]:
    task_id = _require_id(ctx)
    response = ctx.call("GET", "/tasks", params={"status": "todo", "limit": 100})
    if not response.ok:
        return response, None
    body = response.json()
    if any(item["status"] != "todo" for item in body["items"]):
        return response, "status filter leaked other statuses"
    seen = {item["id"] for item in body["items"]}
    if task_id not in seen and body["total"] <= 100:
        return response, f"created task {task_id} missing from list"
    return response, None


def _list_invalid(ctx: Context) -> tuple[requests.Response, str | None]:
    return ctx.call("GET", "/tasks", params={"limit": 0}), None


def _update(ctx: Context) -> tuple[requests.Response, str | None]:
    task_id = _require_id(ctx)
    response = ctx.call("PATCH", f"/tasks/{task_id}", json={"status": "doing"})
    if response.ok and response.json()["status"] != "doing":
        return response, "status not updated"
    return response, None


def _update_missing(ctx: Context) -> tuple[requests.Response, str | None]:
    return ctx.call("PATCH", f"/tasks/{MISSING_ID}", json={"status": "done"}), None


def _delete(ctx: Context) -> tuple[requests.Response, str | None]:
    task_id = _require_id(ctx)
    response = ctx.call("DELETE", f"/tasks/{task_id}")
    if response.status_code == 204:
        after = ctx.call("GET", f"/tasks/{task_id}")
        if after.status_code != 404:
            return response, f"task still readable after delete ({after.status_code})"
    return response, None


def _delete_missing(ctx: Context) -> tuple[requests.Response, str | None]:
    return ctx.call("DELETE", f"/tasks/{MISSING_ID}"), None


CHECKS: tuple[Check, ...] = (
    Check("health", "GET /health", "GET", "/health", 200, _health),
    Check("tasks.create", "POST /tasks", "POST", "/tasks", 201, _create),
    Check("tasks.create.duplicate", "POST /tasks", "POST", "/tasks", 409, _create_duplicate),
    Check("tasks.create.invalid", "POST /tasks", "POST", "/tasks", 422, _create_invalid),
    Check("tasks.get", "GET /tasks/{task_id}", "GET", "/tasks/{id}", 200, _get),
    Check(
        "tasks.get.missing", "GET /tasks/{task_id}", "GET", "/tasks/{missing}", 404, _get_missing
    ),
    Check("tasks.list", "GET /tasks", "GET", "/tasks?status=todo&limit=100", 200, _list),
    Check("tasks.list.invalid", "GET /tasks", "GET", "/tasks?limit=0", 422, _list_invalid),
    Check("tasks.update", "PATCH /tasks/{task_id}", "PATCH", "/tasks/{id}", 200, _update),
    Check(
        "tasks.update.missing",
        "PATCH /tasks/{task_id}",
        "PATCH",
        "/tasks/{missing}",
        404,
        _update_missing,
    ),
    Check("tasks.delete", "DELETE /tasks/{task_id}", "DELETE", "/tasks/{id}", 204, _delete),
    Check(
        "tasks.delete.missing",
        "DELETE /tasks/{task_id}",
        "DELETE",
        "/tasks/{missing}",
        404,
        _delete_missing,
    ),
)


def select_checks(only: list[str] | None) -> list[Check]:
    if not only:
        return list(CHECKS)
    wanted = set(only)
    chosen = [c for c in CHECKS if c.name in wanted or c.endpoint in wanted]
    needs_task = any(c.name not in {"health"} and "missing" not in c.name for c in chosen)
    create = next(c for c in CHECKS if c.name == "tasks.create")
    if needs_task and create not in chosen:
        chosen.insert(0, create)
    return chosen


def run_check(ctx: Context, check: Check) -> CheckResult:
    started = time.perf_counter()
    try:
        response, problem = check.run(ctx)
    except (requests.RequestException, RuntimeError, ValueError, KeyError) as exc:
        return CheckResult(
            check.name, check.endpoint, ok=False, detail=f"{type(exc).__name__}: {exc}"
        )
    elapsed = round((time.perf_counter() - started) * 1000, 2)
    contract_error = ctx.contract.validate(response) if ctx.contract else None
    status_ok = response.status_code == check.expect
    detail = problem or (
        "" if status_ok else f"expected {check.expect}, got {response.status_code}"
    )
    return CheckResult(
        name=check.name,
        endpoint=check.endpoint,
        ok=status_ok and problem is None and contract_error is None,
        status=response.status_code,
        detail=detail,
        contract_error=contract_error,
        request_id=response.request.headers.get("x-request-id"),
        duration_ms=elapsed,
    )


def coverage(contract: Contract) -> dict[str, list[str]]:
    spec_ops = contract.operations()
    checked = {c.endpoint for c in CHECKS}
    return {
        "unchecked_operations": sorted(spec_ops - checked),
        "checks_without_operation": sorted(checked - spec_ops),
    }
