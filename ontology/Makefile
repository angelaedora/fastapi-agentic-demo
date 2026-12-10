# Run from inside this folder.  make validate | make validate-hermit | make venv
PY ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
VENV ?= .venv

.PHONY: validate validate-hermit venv
validate:
	$(PY) validate.py

validate-hermit:
	$(PY) validate.py --hermit

venv:
	$(PY) -m venv $(VENV) && $(VENV)/bin/pip install -r requirements.txt
	@echo "Now run: $(VENV)/bin/python validate.py"
