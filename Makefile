.PHONY: ci up down lock hooks check-gpu \
	test-image lint typecheck test audit-python \
	web web-lint web-test e2e audit-web \
	diagrams secrets dockerfiles paper2-export paper2-load sections-sample

UV_IMAGE := ghcr.io/astral-sh/uv:0.13.8-python3.12-trixie-slim
PLAYWRIGHT_IMAGE := mcr.microsoft.com/playwright:v1.65.1-noble
GITLEAKS_IMAGE := zricethezav/gitleaks:v8.30.1
HADOLINT_IMAGE := hadolint/hadolint:v2.15.1
INTERFACE_REPO := /home/lb/astas-interface
AS_ME := --user "$$(id -u):$$(id -g)" -e HOME=/tmp
TEST := docker compose --profile test run --rm --no-deps test
TEST_DB := docker compose --profile test run --rm test

# Everything the GitHub workflow runs, in the same order.
ci: lint typecheck test audit-python web-lint web-test e2e audit-web diagrams secrets dockerfiles
	@echo "make ci: all checks passed"

up:
	docker compose up -d --build --wait

down:
	docker compose down

lock:
	docker run --rm $(AS_ME) -e UV_CACHE_DIR=/tmp/uv -v "$(CURDIR)":/app -w /app $(UV_IMAGE) uv lock

hooks:
	git config core.hooksPath .githooks

check-gpu:
	docker compose exec worker-gpu python -m worker check

test-image:
	docker compose --profile test build -q test

lint: test-image
	$(TEST) ruff check .

typecheck: test-image
	$(TEST) mypy

test: test-image
	$(TEST_DB) pytest --cov --cov-report=term

audit-python: test-image
	$(TEST) sh -c 'uv export --frozen --all-groups --format requirements-txt --no-emit-project -o /tmp/requirements.txt -q && pip-audit -r /tmp/requirements.txt --disable-pip --progress-spinner off'

web:
	cd web && npm ci --no-fund --no-audit && npm run build

web-lint: web
	cd web && npm run lint && npm run typecheck

web-test: web
	cd web && npm run test:unit

e2e: web
	docker run --rm --ipc=host $(AS_ME) -e CI=1 -v "$(CURDIR)":/repo -w /repo/web $(PLAYWRIGHT_IMAGE) npx playwright test

audit-web:
	cd web && npm audit --audit-level=moderate

diagrams:
	./scripts/check_mermaid.sh

secrets:
	docker run --rm $(AS_ME) -v "$(CURDIR)":/repo -w /repo $(GITLEAKS_IMAGE) git --redact --no-banner .

dockerfiles:
	for file in docker/*.Dockerfile; do docker run --rm -i $(HADOLINT_IMAGE) hadolint - < $$file || exit 1; done

# E2-13, one-off: Paper 2 data from astas-interface (mounted read-only) to data/fixtures/paper2/, then into pub.
paper2-export:
	docker run --rm $(AS_ME) -e UV_CACHE_DIR=/tmp/uv -v "$(INTERFACE_REPO)":/source:ro -v "$(CURDIR)":/app -w /app \
		$(UV_IMAGE) uv run --no-project -q --with duckdb==2.0.0 python scripts/export_paper2_fixtures.py

paper2-load:
	docker compose run --rm --no-deps -v "$(CURDIR)/scripts":/app/scripts:ro -v "$(CURDIR)/data/fixtures":/app/data/fixtures:ro \
		api python scripts/load_paper2_fixtures.py

# E4-03: 30 works stratified by catalogue group, in data/e4_03_sample.html (thesis text, so outside git).
sections-sample:
	docker compose run --rm --no-deps $(AS_ME) -v "$(CURDIR)/scripts":/app/scripts:ro -v "$(CURDIR)/data":/app/data \
		api python scripts/sections_sample.py
