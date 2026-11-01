class ServiceError(Exception):
    pass


class TaskNotFoundError(ServiceError):
    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task {task_id} not found")


class DuplicateTitleError(ServiceError):
    def __init__(self, title: str) -> None:
        super().__init__(f"A task titled '{title}' already exists")
