import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from ontology_loop.config import SourceConfig, Thresholds
from ontology_loop.paths import APP_DIRNAME, Layout
from ontology_loop.registry import Registry
from ontology_loop.sources import Record

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
URL = re.compile(r"https?://[^\s>\"')]+")
ALLOWED_URL_PREFIXES = (
    "http://www.w3.org/",
    "https://www.w3.org/",
    "http://purl.org/",
    "https://schema.org/",
    "https://github.com/angelaedora/fastapi-agentic-demo/ontology/",
)
PHONE = re.compile(r"(?<![\w.])\+?\d[\d ().-]{7,}\d(?![\w.])")
SECRET = re.compile(
    r"(sk-[A-Za-z0-9_-]{12,}|xai-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}"
    r"|AKIA[A-Z0-9]{16}|nvapi-[A-Za-z0-9_-]{12,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
PENDING_KEY = re.compile(r"^[0-9a-f]{32}$")
BENIGN_NUMBERS = re.compile(r"\d{4}-\d{2}-\d{2}(T[\d:.]+Z?)?|\b\d+\.\d+\.\d+\b")
SHINGLE = 6
MIN_VERBATIM = 12
MIN_VERBATIM_WORDS = 3


@dataclass
class GateResult:
    ok: bool
    log: str
    problems: list[str] = field(default_factory=list)


def run_validator(layout: Layout, hermit: bool = False) -> GateResult:
    cmd = [sys.executable, str(layout.validator), "--dir", APP_DIRNAME]
    if hermit:
        cmd.append("--hermit")
    proc = subprocess.run(cmd, cwd=layout.kit, capture_output=True, text=True, check=False)
    return GateResult(proc.returncode == 0, proc.stdout + proc.stderr)


def _phones(text: str) -> list[str]:
    cleaned = BENIGN_NUMBERS.sub(" ", text)
    return [m.group() for m in PHONE.finditer(cleaned) if sum(c.isdigit() for c in m.group()) >= 9]


def scan_text(name: str, text: str) -> list[str]:
    problems = [f"{name}: email-like text" for _ in EMAIL.finditer(text)]
    problems += [
        f"{name}: URL outside the allowed namespaces"
        for m in URL.finditer(text)
        if not m.group().startswith(ALLOWED_URL_PREFIXES)
    ]
    problems += [f"{name}: phone-like number" for _ in _phones(text)]
    problems += [f"{name}: secret-like token" for _ in SECRET.finditer(text)]
    problems += [f"{name}: IP address" for _ in IPV4.finditer(text)]
    return problems


def _registry_problems(reg: Registry, thresholds: Thresholds) -> list[str]:
    problems = [
        f"pending key {k[:8]}… is not a 32-hex keyed hash"
        for k in reg.pending
        if not PENDING_KEY.match(k)
    ]
    problems += [
        f"declined entry {k[:8]}… is not a 32-hex keyed hash"
        for k in reg.declined
        if not PENDING_KEY.match(k)
    ]
    for t in reg.terms:
        if t.kind != "group" and t.records < thresholds.min_records:
            problems.append(f"term :{t.id} has evidence from only {t.records} records")
        if t.kind != "group" and not re.fullmatch(r"[a-z][a-z0-9_-]{1,40}", t.cue):
            problems.append(f"term :{t.id} has an unsafe cue word")
    return problems


def committed_text(layout: Layout) -> dict[str, str]:
    return {
        str(p.relative_to(layout.root)): p.read_text()
        for p in sorted(layout.app.rglob("*"))
        if p.is_file()
    }


def static_privacy(layout: Layout, thresholds: Thresholds, extra: dict[str, str]) -> GateResult:
    texts = committed_text(layout) | extra
    problems = [p for name, text in texts.items() for p in scan_text(name, text)]
    problems += _registry_problems(Registry.load(layout.registry), thresholds)
    log = "privacy: no PII, secret or below-threshold term found" if not problems else ""
    return GateResult(not problems, log or "\n".join(problems), problems)


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def record_leaks(texts: dict[str, str], records: list[Record], cfg: SourceConfig) -> list[str]:
    haystack = "\n".join(texts.values()).lower()
    hay_words = " ".join(_words(haystack))
    problems: list[str] = []
    for record in records:
        for name in cfg.text_fields:
            value = record.get(name)
            if not isinstance(value, str):
                continue
            words = _words(value)
            long_enough = len(words) >= MIN_VERBATIM_WORDS and len(value.strip()) >= MIN_VERBATIM
            if long_enough and value.strip().lower() in haystack:
                problems.append(f"a raw '{name}' value appears verbatim")
            for i in range(len(words) - SHINGLE + 1):
                if " ".join(words[i : i + SHINGLE]) in hay_words:
                    problems.append(f"{SHINGLE} consecutive words of a raw '{name}' value appear")
                    break
    return sorted(set(problems))


def run_gates(
    layout: Layout,
    *,
    records: list[Record],
    cfg: SourceConfig,
    thresholds: Thresholds,
    extra: dict[str, str],
    hermit: bool = False,
) -> GateResult:
    validated = run_validator(layout, hermit)
    private = static_privacy(layout, thresholds, extra)
    leaks = record_leaks(committed_text(layout) | extra, records, cfg)
    leak_log = (
        f"no-raw-records: checked {len(records)} records, none leaked"
        if not leaks
        else "\n".join(leaks)
    )
    tail = validated.log.strip().splitlines()[-1:] if validated.log.strip() else []
    summary = "\n".join(
        [f"validate.py --dir {APP_DIRNAME}: " + " ".join(tail), private.log, leak_log]
    )
    ok = validated.ok and private.ok and not leaks
    return GateResult(
        ok, summary if ok else summary + "\n\n" + validated.log, private.problems + leaks
    )


def scan_paths(paths: list[Path]) -> list[str]:
    return [p for path in paths for p in scan_text(str(path), path.read_text())]
