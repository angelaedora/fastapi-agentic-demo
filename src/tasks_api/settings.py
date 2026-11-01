import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    db_url: str
    log_file: Path | None

    @classmethod
    def from_env(cls) -> "Settings":
        log_file = os.environ.get("TASKS_LOG_FILE", "logs/app.jsonl")
        return cls(
            db_url=os.environ.get("TASKS_DB_URL", "sqlite:///./tasks.db"),
            log_file=Path(log_file) if log_file else None,
        )
