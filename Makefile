.PHONY: setup lint test check

setup:
	uv sync --locked

lint:
	uv run ruff check .

test:
	uv run pytest

check: lint test
	uv run python -m apcy.gates
