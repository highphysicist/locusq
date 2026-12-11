.PHONY: install test lint typecheck check demo benchmark

install:
	python -m pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check .

typecheck:
	mypy src

check: lint typecheck test

demo:
	locusq demo

benchmark:
	python benchmarks/benchmark_search.py

