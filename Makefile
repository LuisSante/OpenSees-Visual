# OpenSees Visual — tareas de desarrollo
PY      ?= python3
PORT    ?= 8000

.PHONY: help install dev backend frontend test test-backend test-frontend lint types build

help:            ## Lista las tareas
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-14s %s\n", $$1, $$2}'

install:         ## Instala dependencias del frontend (el backend usa tu Python actual)
	cd frontend && pnpm install

dev:             ## Levanta backend (:8000) y frontend (:5173) juntos
	$(MAKE) -j2 backend frontend

backend:         ## Solo la API con recarga automática
	cd backend && $(PY) -m uvicorn opensees_visual.main:app --app-dir src --reload --port $(PORT)

frontend:        ## Solo el frontend (Vite, con proxy /api → :8000)
	cd frontend && pnpm dev

types:           ## Regenera los tipos TypeScript desde el OpenAPI del backend
	cd backend && PYTHONPATH=src $(PY) -c "import json; from opensees_visual.main import app; print(json.dumps(app.openapi()))" > ../frontend/src/lib/api/openapi.json
	cd frontend && pnpm exec openapi-typescript src/lib/api/openapi.json -o src/lib/api/schema.d.ts

test: test-backend test-frontend  ## Todos los tests

test-backend:
	cd backend && $(PY) -m pytest -q

test-frontend:
	cd frontend && pnpm test

lint:            ## Ruff + svelte-check
	cd backend && ruff check src tests
	cd frontend && pnpm check

build:           ## Compila el frontend estático en frontend/build
	cd frontend && pnpm build
