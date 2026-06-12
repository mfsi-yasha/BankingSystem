.PHONY: dev lint test db-init migrate

# Development Server
dev:
	poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 3001

# Formatting and Linting
lint:
	poetry run ruff check .
	poetry run ruff format .

# Testing
test:
	poetry run pytest

# Database Migrations
db-init:
	poetry run alembic revision --autogenerate -m "init_schema"

migrate:
	poetry run alembic upgrade head
