from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from tasks_api.schemas import ErrorDetail
from tasks_api.services.errors import DuplicateTitleError, ServiceError, TaskNotFoundError

STATUS_BY_ERROR: dict[type[Exception], int] = {
    TaskNotFoundError: 404,
    DuplicateTitleError: 409,
}


async def service_error_handler(_: Request, exc: Exception) -> JSONResponse:
    status = STATUS_BY_ERROR.get(type(exc), 500)
    return JSONResponse(status_code=status, content=ErrorDetail(detail=str(exc)).model_dump())


def install_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ServiceError, service_error_handler)


Responses = dict[int | str, dict[str, Any]]

NOT_FOUND: Responses = {404: {"model": ErrorDetail, "description": "Task not found"}}
CONFLICT: Responses = {
    409: {"model": ErrorDetail, "description": "Another task already has this title"}
}
BAD_BODY: Responses = {
    400: {"model": ErrorDetail, "description": "Request body could not be decoded"}
}
