from typing import Annotated

from fastapi import APIRouter, Depends

from tasks_api.api.deps import get_storage
from tasks_api.schemas import Health
from tasks_api.services.health import check_health
from tasks_api.services.storage import Storage

router = APIRouter(tags=["system"])


@router.get("/health", operation_id="health")
def health(storage: Annotated[Storage, Depends(get_storage)]) -> Health:
    return check_health(storage)
