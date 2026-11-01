from sqlalchemy.orm import Session

from tasks_api.db.models import TaskRow
from tasks_api.schemas import TaskCreate, title_key


class TaskRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, data: TaskCreate) -> TaskRow:
        row = TaskRow(
            title=data.title,
            title_key=title_key(data.title),
            description=data.description,
            status=data.status.value,
        )
        self._session.add(row)
        self._session.flush()
        return row

    def get(self, task_id: int) -> TaskRow | None:
        return self._session.get(TaskRow, task_id)
