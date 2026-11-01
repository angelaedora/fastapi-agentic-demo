from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from tasks_api.api import health, tasks
from tasks_api.api.errors import install_error_handlers
from tasks_api.api.middleware import complete_allow_header, request_log
from tasks_api.log_config import configure_logging
from tasks_api.services.storage import Storage
from tasks_api.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        configure_logging(settings.log_file)
        app.state.storage = Storage(settings.db_url)
        yield
        app.state.storage.close()

    app = FastAPI(title="tasks-api", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.middleware("http")(complete_allow_header)
    app.middleware("http")(request_log)
    install_error_handlers(app)
    app.include_router(health.router)
    app.include_router(tasks.router)
    return app


app = create_app()
