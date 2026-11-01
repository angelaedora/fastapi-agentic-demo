FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
RUN uv sync --locked --no-dev
ENV TASKS_DB_URL=sqlite:////data/tasks.db TASKS_LOG_FILE=/data/app.jsonl
VOLUME /data
EXPOSE 8000
CMD ["/app/.venv/bin/uvicorn", "tasks_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
