.PHONY: up down lock test lint check-gpu web e2e diagrams

UV_IMAGE := ghcr.io/astral-sh/uv:0.13.8-python3.12-trixie-slim
PLAYWRIGHT_IMAGE := mcr.microsoft.com/playwright:v1.65.1-noble
AS_ME := --user "$$(id -u):$$(id -g)" -e HOME=/tmp

up:
	docker compose up -d --build --wait

down:
	docker compose down

lock:
	docker run --rm --user "$$(id -u):$$(id -g)" -e UV_CACHE_DIR=/tmp/uv -v "$(CURDIR)":/app -w /app $(UV_IMAGE) uv lock

test:
	docker compose --profile test run --rm --build test pytest

lint:
	docker compose --profile test run --rm --build --no-deps test ruff check .

check-gpu:
	docker compose exec worker-gpu python -m worker check

web:
	cd web && npm ci --no-fund --no-audit && npm run build

e2e: web
	docker run --rm --ipc=host $(AS_ME) -e CI=1 -v "$(CURDIR)":/repo -w /repo/web $(PLAYWRIGHT_IMAGE) npx playwright test

diagrams:
	./scripts/check_mermaid.sh
