import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from verify_cli.paths import OPENAPI_PATH, REPO_ROOT


def plan(base_url: str, report_dir: Path, max_examples: int, seed: int | None) -> list[str]:
    exe = shutil.which("schemathesis") or f"{Path(sys.executable).parent / 'schemathesis'}"
    cmd = [
        exe,
        "run",
        str(OPENAPI_PATH.relative_to(REPO_ROOT)),
        "--url",
        base_url,
        "--checks",
        "all",
        "--max-examples",
        str(max_examples),
        "--report",
        "junit",
        "--report-dir",
        str(report_dir),
        "--generation-database",
        "none",
        "--no-color",
    ]
    if seed is not None:
        cmd += ["--seed", str(seed)]
    return cmd


def summarize_junit(path: Path) -> dict[str, int]:
    root = ET.parse(path).getroot()  # noqa: S314
    totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    for suite in suites:
        for key in totals:
            totals[key] += int(suite.get(key, "0"))
    return totals


def run(cmd: list[str], report_dir: Path) -> dict[str, object]:
    report_dir.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    output = completed.stdout + completed.stderr
    (report_dir / "schemathesis.out").write_text(output)
    junit = next(report_dir.glob("*.xml"), None)
    return {
        "exit_code": completed.returncode,
        "junit": summarize_junit(junit) if junit else None,
        "summary": [line for line in output.splitlines()[-25:] if line.strip()],
        "output_file": str(report_dir / "schemathesis.out"),
    }
