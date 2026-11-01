from sqlalchemy.exc import IntegrityError

from tasks_api.repository.tasks import TaskRepository
from tasks_api.schemas import Task, TaskCreate
from tasks_api.services.errors import DuplicateTitleError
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
