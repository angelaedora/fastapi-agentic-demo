import os
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SourceConfig:
    adapter: str
    table: str
    id_field: str
    title_field: str
    text_fields: tuple[str, ...]
    categorical_fields: tuple[str, ...]
    internal_fields: tuple[str, ...]
    page_size: int
    db_url: str
    base_url: str
    jsonl_path: str


@dataclass(frozen=True)
class Thresholds:
    min_records: int
    max_new_terms: int
    related_min_records: int


@dataclass(frozen=True)
class LoopConfig:
    source: SourceConfig
    thresholds: Thresholds


def load_config(path: Path, env: dict[str, str] | None = None) -> LoopConfig:
    environ = dict(os.environ) if env is None else env
    raw = tomllib.loads(path.read_text())
    src = raw["source"]
    limits = raw["thresholds"]
    source = SourceConfig(
        adapter=environ.get("ONTOLOGY_SOURCE") or src["adapter"],
        table=src["table"],
        id_field=src["id_field"],
        title_field=src["title_field"],
        text_fields=tuple(src["text_fields"]),
        categorical_fields=tuple(src["categorical_fields"]),
        internal_fields=tuple(src["internal_fields"]),
        page_size=int(src["page_size"]),
        db_url=environ.get("TASKS_DB_URL", "sqlite:///./tasks.db"),
        base_url=environ.get("ONTOLOGY_SOURCE_URL", "http://127.0.0.1:8000"),
        jsonl_path=environ.get("ONTOLOGY_SOURCE_FILE", ""),
    )
    thresholds = Thresholds(
        min_records=int(limits["min_records"]),
        max_new_terms=int(limits["max_new_terms"]),
        related_min_records=int(limits["related_min_records"]),
    )
    return LoopConfig(source=source, thresholds=thresholds)
