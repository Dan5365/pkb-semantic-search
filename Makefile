.PHONY: help install db-up db-down init-db index build-frontend dev-frontend api setup start run test benchmark

ifneq (,$(wildcard .env))
include .env
export
endif

ifeq ($(OS),Windows_NT)
PYTHON := .venv/Scripts/python.exe
else
PYTHON := .venv/bin/python
endif

PORT ?= 8002
HOST ?= 127.0.0.1
PKB_DATABASE_URL ?= postgresql://pkb:$(PKB_DB_PASSWORD)@127.0.0.1:5432/pkb
PKB_TEST_DATABASE_URL ?= postgresql://pkb:$(PKB_DB_PASSWORD)@127.0.0.1:5432/pkb_test
export PKB_DATABASE_URL
export PKB_TEST_DATABASE_URL

help: ## Show available commands
	@echo "Available targets:"
	@echo "  make setup           - Full first-time setup (venv, deps, DB, schema, index, frontend build)"
	@echo "  make start           - Start PostgreSQL and run API + UI on http://$(HOST):$(PORT)"
	@echo "  make run             - Alias for start"
	@echo "  make install         - Create .venv, install Python and frontend dependencies"
	@echo "  make db-up           - Start PostgreSQL (pgvector) via Docker Compose"
	@echo "  make db-down         - Stop Docker Compose services"
	@echo "  make init-db         - Initialize database schema (services.setup)"
	@echo "  make index           - Validate synthetic_v1 dataset and index corpus"
	@echo "  make build-frontend  - Build React frontend into frontend/dist"
	@echo "  make dev-frontend    - Run Vite dev server on http://127.0.0.1:5173"
	@echo "  make api             - Run FastAPI server only"
	@echo "  make test            - Create pkb_test DB (if needed) and run pytest"
	@echo "  make benchmark       - Run dev-split benchmark into pilot-dev.json"

install: ## Create .venv and install Python + frontend dependencies
	python -m venv .venv
	$(PYTHON) -m pip install -r requirements-mtr.txt
	cd frontend && npm ci

db-up: ## Start PostgreSQL with pgvector
	docker compose up -d

db-down: ## Stop PostgreSQL
	docker compose down

init-db: ## Initialize PostgreSQL schema
	$(PYTHON) -m services.setup

index: ## Validate dataset and index pilot corpus
	$(PYTHON) -m search_metrics.dataset_validator datasets/synthetic_v1
	$(PYTHON) -m search_metrics.pilot_demo --index

build-frontend: ## Build React frontend
	cd frontend && npm run build

dev-frontend: ## Start Vite dev server
	cd frontend && npm run dev

api: ## Start FastAPI backend (serves built React UI)
	$(PYTHON) -m uvicorn services.api:app --host $(HOST) --port $(PORT)

setup: install db-up init-db index build-frontend ## Full first-time setup

start: db-up api ## Start DB and run app

run: start ## Alias for start

test: db-up ## Run pytest against dedicated pkb_test database
	-docker compose exec -T database createdb -U pkb pkb_test
	$(PYTHON) -m pytest -q

benchmark: ## Run dev benchmark
	$(PYTHON) -m search_metrics.benchmark --split dev --output pilot-dev.json
