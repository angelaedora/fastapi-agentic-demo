from fastapi import FastAPI

from tasks_api.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(title="tasks-api", version="0.1.0")
    app.state.settings = settings
    return app


app = create_app()
