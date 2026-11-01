from sqlalchemy import func, select
from sqlalchemy.orm import Session

from tasks_api.db.models import TaskRow
from tasks_api.schemas import TaskCreate, TaskStatus, TaskUpdate, title_key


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

    def list(self, status: TaskStatus | None, limit: int, offset: int) -> tuple[list[TaskRow], int]:
        query = select(TaskRow)
        if status is not None:
            query = query.where(TaskRow.status == status.value)
        total = self._session.scalar(select(func.count()).select_from(query.subquery())) or 0
        rows = self._session.scalars(query.order_by(TaskRow.id).limit(limit).offset(offset))
        return list(rows), total

    def update(self, row: TaskRow, changes: TaskUpdate) -> TaskRow:
        for field, value in changes.changes().items():
            setattr(row, field, value.value if isinstance(value, TaskStatus) else value)
        if "title" in changes.model_fields_set and changes.title is not None:
            row.title_key = title_key(changes.title)
        self._session.flush()
        return row

    def delete(self, row: TaskRow) -> None:
        self._session.delete(row)
        self._session.flush()
