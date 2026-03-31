.PHONY: help install dev lint format test run docker-up docker-down clean

help:
	@echo "Comandos: install dev lint format test run docker-up docker-down clean"

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements.txt
	pip install pre-commit ruff black isort pytest-cov
	pre-commit install

lint:
	ruff check app tests scripts
	black --check app tests scripts
	isort --check-only app tests scripts

format:
	ruff check --fix app tests scripts
	black app tests scripts
	isort app tests scripts

test:
	pytest

test-cov:
	pytest --cov=app --cov-report=term-missing

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
