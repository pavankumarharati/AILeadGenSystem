.PHONY: help install dev infra-up infra-down firecrawl-up firecrawl-down paperclip-dev test lint migrate db-shell

help:
	@echo "AILeadGenSystem — Commands"
	@echo ""
	@echo "  make start          Start API (loads .env, guards key)"
	@echo "  make install        Install all Python deps"
	@echo "  make dev            Run FastAPI dev server"
	@echo "  make infra-up       Start Postgres + Redis via Docker"
	@echo "  make infra-down     Stop infra"
	@echo "  make firecrawl-up   Start self-hosted Firecrawl"
	@echo "  make firecrawl-down Stop Firecrawl"
	@echo "  make paperclip-dev  Start Paperclip agent manager UI"
	@echo "  make worker         Start Celery worker"
	@echo "  make test           Run tests"
	@echo "  make lint           Run ruff linter"

start:
	./start.sh

install:
	uv pip install -r requirements.txt
	.venv/bin/playwright install chromium

dev:
	.venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

infra-up:
	docker compose up postgres redis -d

infra-down:
	docker compose down

firecrawl-up:
	cd tools/firecrawl && docker compose up -d

firecrawl-down:
	cd tools/firecrawl && docker compose down

paperclip-dev:
	cd tools/paperclip && pnpm dev

worker:
	.venv/bin/celery -A pipelines.celery_app worker --loglevel=info --concurrency=4

beat:
	.venv/bin/celery -A pipelines.celery_app beat --loglevel=info

test:
	.venv/bin/pytest tests/ -v

lint:
	.venv/bin/ruff check . && .venv/bin/ruff format --check .

setup-env:
	cp .env.example .env
	@echo ".env created — fill in your API keys"

migrate:
	.venv/bin/alembic upgrade head

migrate-gen:
	.venv/bin/alembic revision --autogenerate -m "$(msg)"

db-shell:
	docker compose exec postgres psql -U leadgen -d leadgen

launch-beta: infra-up migrate start

preview:
	open frontend/index.html
