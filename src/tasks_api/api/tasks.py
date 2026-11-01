from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from tasks_api.api.deps import get_task_service
from tasks_api.api.errors import CONFLICT, NOT_FOUND, Responses
from tasks_api.schemas import Task, TaskCreate
from tasks_api.services.tasks import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])

Service = Annotated[TaskService, Depends(get_task_service)]

LOCATION: Responses = {
    201: {
        "description": "Task created",
        "headers": {
            "Location": {"description": "Path of the new task", "schema": {"type": "string"}}
        },
    }
}


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    operation_id="createTask",
    responses={**LOCATION, **CONFLICT},
)
def create_task(body: TaskCreate, response: Response, service: Service) -> Task:
    task = service.create(body)
    response.headers["Location"] = f"/tasks/{task.id}"
    return task


@router.get("/{task_id}", operation_id="getTask", responses=NOT_FOUND)
def get_task(task_id: int, service: Service) -> Task:
    return service.get(task_id)
