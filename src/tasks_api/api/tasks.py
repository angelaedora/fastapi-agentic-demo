from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from tasks_api.api.deps import get_task_service
from tasks_api.api.errors import CONFLICT, NOT_FOUND, Responses
from tasks_api.schemas import Task, TaskCreate, TaskPage, TaskStatus, TaskUpdate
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


@router.get("", operation_id="listTasks")
def list_tasks(
    service: Service,
    status: TaskStatus | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> TaskPage:
    return service.list(status, limit, offset)


@router.patch("/{task_id}", operation_id="updateTask", responses={**NOT_FOUND, **CONFLICT})
def update_task(task_id: int, body: TaskUpdate, service: Service) -> Task:
    return service.update(task_id, body)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="deleteTask",
    responses=NOT_FOUND,
)
def delete_task(task_id: int, service: Service) -> Response:
    service.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
