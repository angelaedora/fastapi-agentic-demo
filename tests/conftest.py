from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tasks_api.main import create_app
from tasks_api.settings import Settings


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(db_url=f"sqlite:///{tmp_path / 'test.db'}", log_file=tmp_path / "app.jsonl")


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(settings)) as test_client:
        yield test_client
