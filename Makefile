PYTHON ?= python3

.PHONY: install install-dev lint test run compose-up compose-down

install:
	$(PYTHON) -m pip install -e .

install-dev:
	$(PYTHON) -m pip install -e ".[dev]"

lint:
	$(PYTHON) -m ruff check app_etl tests

test:
	$(PYTHON) -m pytest

run:
	$(PYTHON) run_etl.py

compose-up:
	docker compose up -d

compose-down:
	docker compose down
