.PHONY: up down lock test lint check-gpu

UV_IMAGE := ghcr.io/astral-sh/uv:0.13.8-python3.12-trixie-slim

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
