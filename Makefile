.PHONY: help install dev test lint format clean docker-up docker-down docker-build run worker beat shell migrate

# Colors
BLUE := \033[34m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
RESET := \033[0m

# Default target
help:
	@echo "$(BLUE)Gatewallah AI - Available Commands$(RESET)"
	@echo ""
	@echo "$(GREEN)Setup & Installation$(RESET)"
	@echo "  make install      Install production dependencies"
	@echo "  make dev          Install all dependencies (including dev)"
	@echo ""
	@echo "$(GREEN)Development$(RESET)"
	@echo "  make run          Start FastAPI development server"
	@echo "  make worker       Start Celery worker"
	@echo "  make beat         Start Celery beat scheduler"
	@echo "  make shell        Open Python shell with app context"
	@echo ""
	@echo "$(GREEN)Code Quality$(RESET)"
	@echo "  make lint         Run linter (ruff check)"
	@echo "  make format       Format code (ruff format)"
	@echo "  make typecheck    Run type checker"
	@echo "  make check        Run all checks (lint + format + typecheck)"
	@echo ""
	@echo "$(GREEN)Testing$(RESET)"
	@echo "  make test         Run all tests"
	@echo "  make test-cov     Run tests with coverage"
	@echo "  make test-fast    Run tests without slow tests"
	@echo ""
	@echo "$(GREEN)Docker$(RESET)"
	@echo "  make docker-up    Start all services with Docker"
	@echo "  make docker-down  Stop all Docker services"
	@echo "  make docker-build Build Docker images"
	@echo "  make docker-logs  View Docker logs"
	@echo "  make docker-clean Remove all Docker resources"
	@echo ""
	@echo "$(GREEN)Utilities$(RESET)"
	@echo "  make clean        Remove cache and temporary files"
	@echo "  make env          Create .env from .env.example"

# ============== Setup & Installation ==============

install:
	uv sync --no-dev

dev:
	uv sync

# ============== Development ==============

run:
	uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

worker:
	uv run celery -A src.workers.celery_app worker -l info -Q documents,embeddings,questions

beat:
	uv run celery -A src.workers.celery_app beat -l info

shell:
	uv run python -i -c "from src.config import get_settings; settings = get_settings(); print('Settings loaded. Use `settings` to access configuration.')"

# ============== Code Quality ==============

lint:
	uv run ruff check src tests

lint-fix:
	uv run ruff check --fix src tests

format:
	uv run ruff format src tests

format-check:
	uv run ruff format --check src tests

typecheck:
	uv run python -m mypy src --ignore-missing-imports

check: lint format-check
	@echo "$(GREEN)All checks passed!$(RESET)"

# ============== Testing ==============

test:
	uv run pytest tests -v

test-cov:
	uv run pytest tests -v --cov=src --cov-report=html --cov-report=term

test-fast:
	uv run pytest tests -v -m "not slow"

test-watch:
	uv run pytest-watch -- tests -v

# ============== Docker ==============

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-build:
	docker-compose build --no-cache

docker-logs:
	docker-compose logs -f

docker-clean:
	docker-compose down -v --rmi all --remove-orphans

docker-shell:
	docker-compose exec api bash

docker-tools:
	docker-compose --profile tools up -d

# ============== Database ==============

db-shell:
	docker-compose exec mongodb mongosh gatewallah_ai

redis-cli:
	docker-compose exec redis redis-cli

# ============== Utilities ==============

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	@echo "$(GREEN)Cleaned up cache files$(RESET)"

env:
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "$(GREEN)Created .env from .env.example$(RESET)"; \
	else \
		echo "$(YELLOW).env already exists$(RESET)"; \
	fi

# ============== Production ==============

build-prod:
	docker build --target production -t gatewallah-ai:latest .

deploy:
	@echo "$(YELLOW)Deploying to production...$(RESET)"
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
	@echo "$(GREEN)Deployment complete!$(RESET)"
