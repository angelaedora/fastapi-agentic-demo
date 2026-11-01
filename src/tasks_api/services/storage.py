from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from tasks_api.db.engine import make_engine, make_session_factory, ping


class Storage:
    def __init__(self, db_url: str) -> None:
        self._engine = make_engine(db_url)
        self._sessions = make_session_factory(self._engine)

    @contextmanager
    def session(self) -> Iterator[Session]:
        with self._sessions.begin() as session:
            yield session

    def healthy(self) -> bool:
        try:
            return ping(self._engine)
        except SQLAlchemyError:
            return False

    def close(self) -> None:
        self._engine.dispose()
