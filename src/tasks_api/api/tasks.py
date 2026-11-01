from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status

from tasks_api.api.deps import get_task_service
from tasks_api.api.errors import BAD_BODY, CONFLICT, NOT_FOUND, Responses
from tasks_api.schemas import MAX_INT64, Task, TaskCreate, TaskPage, TaskStatus, TaskUpdate
from tasks_api.services.tasks import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])

Service = Annotated[TaskService, Depends(get_task_service)]
TaskId = Annotated[int, Path(ge=1, le=MAX_INT64)]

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
    responses={**LOCATION, **BAD_BODY, **CONFLICT},
)
def create_task(body: TaskCreate, response: Response, service: Service) -> Task:
    task = service.create(body)
    response.headers["Location"] = f"/tasks/{task.id}"
    return task


@router.get("/{task_id}", operation_id="getTask", responses=NOT_FOUND)
def get_task(task_id: TaskId, service: Service) -> Task:
    return service.get(task_id)


@router.get("", operation_id="listTasks")
def list_tasks(
    service: Service,
    status: TaskStatus | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0, le=MAX_INT64)] = 0,
) -> TaskPage:
    return service.list(status, limit, offset)


@router.patch(
    "/{task_id}", operation_id="updateTask", responses={**BAD_BODY, **NOT_FOUND, **CONFLICT}
)
def update_task(task_id: TaskId, body: TaskUpdate, service: Service) -> Task:
    return service.update(task_id, body)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="deleteTask",
    responses=NOT_FOUND,
)
def delete_task(task_id: TaskId, service: Service) -> Response:
    service.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
