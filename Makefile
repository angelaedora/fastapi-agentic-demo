UV ?= uv
RUN := $(UV) run
HOST ?= 127.0.0.1
PORT ?= 8000

.PHONY: install fmt lint format-check typecheck imports test check run openapi verify fuzz clean \
	ontology-check ontology-preview ontology-update

install:
	$(UV) sync

fmt:
	$(RUN) ruff format .
	$(RUN) ruff check --fix .

lint:
	$(RUN) ruff check .

format-check:
	$(RUN) ruff format --check .

typecheck:
	$(RUN) mypy

imports:
	$(RUN) lint-imports

test:
	$(RUN) pytest

check: lint format-check typecheck imports test ontology-check

run:
	$(RUN) uvicorn tasks_api.main:app --host $(HOST) --port $(PORT)

openapi:
	$(RUN) python tools/export_openapi.py

verify:
	$(RUN) tools/verify all --start --json

fuzz:
	$(RUN) tools/verify fuzz --start

ontology-check:
	$(RUN) tools/ontology-update build --check
	$(RUN) tools/ontology-update check

ontology-preview:
	$(RUN) tools/ontology-update run --dry-run

ontology-update:
	$(RUN) tools/ontology-update run --open-pr

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache .hypothesis logs artifacts .verify tasks.db .ontology-cache
