.PHONY: help install test lint typecheck clean build publish

help:
	@echo "Available targets:"
	@echo "  install    - Install package in editable mode with dev dependencies"
	@echo "  test       - Run pytest with coverage"
	@echo "  lint       - Run black (check) and ruff"
	@echo "  typecheck  - Run mypy type checking"
	@echo "  all-checks - Run lint + typecheck + test"
	@echo "  clean      - Remove build artifacts and caches"
	@echo "  build      - Build sdist and wheel"
	@echo "  publish    - Publish to PyPI (requires twine credentials)"

install:
	pip install -e .
	pip install -r requirements-dev.txt

test:
	pytest --cov=reddit_monitor --cov-report=term --cov-report=html

lint:
	black --check --line-length=88 .
	ruff check .

typecheck:
	mypy reddit_monitor

all-checks: lint typecheck test

clean:
	rm -rf .nox dist build *.egg-info
	rm -rf .coverage htmlcov .mypy_cache .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

build:
	python -m build --sdist --wheel --outdir dist

publish: build
	twine upload dist/*
