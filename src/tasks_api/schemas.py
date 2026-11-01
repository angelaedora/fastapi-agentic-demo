from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    WithJsonSchema,
    model_validator,
)

MAX_INT64 = 2**63 - 1

Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200, pattern=r"\S")
]
Description = Annotated[str, Field(max_length=2000)]


def as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


UtcDatetime = Annotated[datetime, AfterValidator(as_utc)]


class TaskStatus(StrEnum):
    TODO = "todo"
    DOING = "doing"
    DONE = "done"


class Health(BaseModel):
    status: Literal["ok"]
    database: Literal["ok", "unavailable"]


class ErrorDetail(BaseModel):
    detail: str


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title
    description: Description | None = None
    status: TaskStatus = TaskStatus.TODO


class Task(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: TaskStatus
    created_at: UtcDatetime


class TaskPage(BaseModel):
    items: list[Task]
    total: int
    limit: int
    offset: int


NON_NULL_TITLE = WithJsonSchema(
    {"type": "string", "minLength": 1, "maxLength": 200, "pattern": r"\S"}
)
NON_NULL_STATUS = WithJsonSchema({"type": "string", "enum": [s.value for s in TaskStatus]})


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[Title | None, NON_NULL_TITLE] = None
    description: Description | None = None
    status: Annotated[TaskStatus | None, NON_NULL_STATUS] = None

    @model_validator(mode="after")
    def reject_explicit_nulls(self) -> "TaskUpdate":
        for name in ("title", "status"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null")
        return self

    def changes(self) -> dict[str, object]:
        return self.model_dump(exclude_unset=True)


def title_key(title: str) -> str:
    return title.strip().casefold()
