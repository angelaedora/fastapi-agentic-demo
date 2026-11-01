from enum import StrEnum
from typing import Literal

from pydantic import BaseModel


class TaskStatus(StrEnum):
    TODO = "todo"
    DOING = "doing"
    DONE = "done"


class Health(BaseModel):
    status: Literal["ok"]
    database: Literal["ok", "unavailable"]
