from sqlalchemy.exc import IntegrityError

from tasks_api.repository.tasks import TaskRepository
from tasks_api.schemas import Task, TaskCreate, TaskPage, TaskStatus
from tasks_api.services.errors import DuplicateTitleError, TaskNotFoundError
from tasks_api.services.storage import Storage


class TaskService:
    def __init__(self, storage: Storage) -> None:
        self._storage = storage

    def create(self, data: TaskCreate) -> Task:
        try:
            with self._storage.session() as session:
                row = TaskRepository(session).add(data)
                return Task.model_validate(row)
        except IntegrityError as exc:
            raise DuplicateTitleError(data.title) from exc

    def get(self, task_id: int) -> Task:
        with self._storage.session() as session:
            row = TaskRepository(session).get(task_id)
            if row is None:
                raise TaskNotFoundError(task_id)
            return Task.model_validate(row)

    def list(self, status: TaskStatus | None, limit: int, offset: int) -> TaskPage:
        with self._storage.session() as session:
            rows, total = TaskRepository(session).list(status, limit, offset)
            items = [Task.model_validate(row) for row in rows]
        return TaskPage(items=items, total=total, limit=limit, offset=offset)
