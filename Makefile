.PHONY: setup lint test check

# Test processes. PYTEST_WORKERS=1 runs the tests serially.
PYTEST_WORKERS ?= 8

setup:
	uv sync --locked

lint:
	uv run ruff check .

test:
	uv run pytest $(if $(filter-out 1,$(PYTEST_WORKERS)),-n $(PYTEST_WORKERS))

check: lint test
	uv run python -m apcy.gates
