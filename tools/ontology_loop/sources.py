import json
import os
import re
import sqlite3
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from ontology_loop.config import SourceConfig

Record = dict[str, object]
IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass(frozen=True)
class Batch:
    records: list[Record]
    last_id: int


class Source(Protocol):
    def read_since(self, last_id: int) -> Batch: ...


def _batch(records: list[Record], cfg: SourceConfig, last_id: int) -> Batch:
    kept = [
        {k: v for k, v in r.items() if k not in cfg.internal_fields}
        for r in records
        if _record_id(r, cfg) > last_id
    ]
    kept.sort(key=lambda r: _record_id(r, cfg))
    newest = max((_record_id(r, cfg) for r in kept), default=last_id)
    return Batch(records=kept, last_id=newest)


def _record_id(record: Record, cfg: SourceConfig) -> int:
    value = record.get(cfg.id_field)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"record without an integer '{cfg.id_field}' field")
    return value


@dataclass(frozen=True)
class SqliteSource:
    cfg: SourceConfig
    name: str = "sqlite"

    def _path(self) -> Path:
        prefix = "sqlite:///"
        if not self.cfg.db_url.startswith(prefix):
            raise ValueError("the sqlite adapter needs TASKS_DB_URL=sqlite:///<path>")
        return Path(self.cfg.db_url.removeprefix(prefix))

    def read_since(self, last_id: int) -> Batch:
        for ident in (self.cfg.table, self.cfg.id_field):
            if not IDENTIFIER.match(ident):
                raise ValueError(f"unsafe SQL identifier: {ident}")
        path = self._path()
        if not path.exists():
            raise FileNotFoundError(f"database not found: {path}")
        sql = (
            f'SELECT * FROM "{self.cfg.table}" WHERE "{self.cfg.id_field}" > ? '  # noqa: S608
            f'ORDER BY "{self.cfg.id_field}"'
        )
        with sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True) as conn:
            conn.row_factory = sqlite3.Row
            rows = [dict(row) for row in conn.execute(sql, (last_id,))]
        return _batch(rows, self.cfg, last_id)


@dataclass(frozen=True)
class HttpSource:
    cfg: SourceConfig
    name: str = "http"

    def _get(self, url: str) -> dict[str, object]:
        if urllib.parse.urlparse(url).scheme not in {"http", "https"}:
            raise ValueError("ONTOLOGY_SOURCE_URL must be http(s)")
        request = urllib.request.Request(url, headers={"accept": "application/json"})  # noqa: S310
        token = os.environ.get("ONTOLOGY_SOURCE_TOKEN")
        if token:
            request.add_header("authorization", f"Bearer {token}")
        with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
            body: dict[str, object] = json.load(response)
            return body

    def _pages(self) -> Iterator[list[Record]]:
        offset = 0
        base = self.cfg.base_url.rstrip("/")
        while True:
            query = urllib.parse.urlencode({"limit": self.cfg.page_size, "offset": offset})
            page = self._get(f"{base}/{self.cfg.table}?{query}")
            items = page.get("items")
            total = page.get("total")
            if not isinstance(items, list) or not isinstance(total, int):
                raise ValueError("unexpected list response: need 'items' and 'total'")
            yield [item for item in items if isinstance(item, dict)]
            offset += len(items)
            if not items or offset >= total:
                return

    def read_since(self, last_id: int) -> Batch:
        records = [record for page in self._pages() for record in page]
        return _batch(records, self.cfg, last_id)


@dataclass(frozen=True)
class JsonlSource:
    cfg: SourceConfig
    name: str = "jsonl"

    def read_since(self, last_id: int) -> Batch:
        if not self.cfg.jsonl_path:
            raise ValueError("the jsonl adapter needs ONTOLOGY_SOURCE_FILE")
        lines = Path(self.cfg.jsonl_path).read_text().splitlines()
        records = [json.loads(line) for line in lines if line.strip()]
        return _batch([r for r in records if isinstance(r, dict)], self.cfg, last_id)


ADAPTERS: dict[str, Callable[[SourceConfig], Source]] = {
    "sqlite": SqliteSource,
    "http": HttpSource,
    "jsonl": JsonlSource,
}


def open_source(cfg: SourceConfig) -> Source:
    if cfg.adapter not in ADAPTERS:
        raise ValueError(f"unknown adapter '{cfg.adapter}', choose one of {sorted(ADAPTERS)}")
    return ADAPTERS[cfg.adapter](cfg)
