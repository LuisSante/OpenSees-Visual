# OpenSees Visual — tareas de desarrollo
UV      ?= uv
PORT    ?= 8000

.PHONY: help install dev backend frontend test test-backend test-frontend lint types build

help:            ## Lista las tareas
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-14s %s\n", $$1, $$2}'

install:         ## Instala dependencias: backend (uv sync → backend/.venv) y frontend (pnpm)
	cd backend && $(UV) sync
	cd frontend && pnpm install

dev:             ## Levanta backend (:8000) y frontend (:5173) juntos
	$(MAKE) -j2 backend frontend

backend:         ## Solo la API con recarga automática
	cd backend && $(UV) run uvicorn opensees_visual.main:app --reload --port $(PORT)

frontend:        ## Solo el frontend (Vite, con proxy /api → :8000)
	cd frontend && pnpm dev

types:           ## Regenera los tipos TypeScript desde el OpenAPI del backend
	cd backend && $(UV) run python -c "import json; from opensees_visual.main import app; print(json.dumps(app.openapi()))" > ../frontend/src/lib/api/openapi.json
	cd frontend && pnpm exec openapi-typescript src/lib/api/openapi.json -o src/lib/api/schema.d.ts

test: test-backend test-frontend  ## Todos los tests

test-backend:
	cd backend && $(UV) run pytest -q

test-frontend:
	cd frontend && pnpm test

lint:            ## Ruff + svelte-check
	cd backend && $(UV) run ruff check src tests
	cd frontend && pnpm check

build:           ## Compila el frontend estático en frontend/build
	cd frontend && pnpm build
