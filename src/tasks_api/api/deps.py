from typing import Annotated

from fastapi import Depends, Request

from tasks_api.services.storage import Storage
from tasks_api.services.tasks import TaskService


def get_storage(request: Request) -> Storage:
    storage: Storage = request.app.state.storage
    return storage


def get_task_service(storage: Annotated[Storage, Depends(get_storage)]) -> TaskService:
    return TaskService(storage)
