from tasks_api.schemas import Health
from tasks_api.services.storage import Storage


def check_health(storage: Storage) -> Health:
    return Health(status="ok", database="ok" if storage.healthy() else "unavailable")
