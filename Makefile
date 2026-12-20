# One command per need, the same locally and in CI. `make help` lists them.
.DEFAULT_GOAL := help

# Version of what is running, from git only (D-122). Overridable: make up APP_VERSION=...
APP_VERSION ?= $(shell git describe --tags --always --dirty 2>/dev/null || echo dev)
APP_COMMIT ?= $(shell git rev-parse --short HEAD 2>/dev/null)
APP_BUILD_DATE ?= $(shell date -u +%Y-%m-%dT%H:%M:%SZ)
export APP_VERSION APP_COMMIT APP_BUILD_DATE

# Throwaway stack for tests: its own name and ports, so it never touches the dev one.
STACK_PROJECT ?= learning-app-test
STACK_API_PORT ?= 18000
STACK_WEB_PORT ?= 13000
STACK_ENV = STACK_PROJECT=$(STACK_PROJECT) API_PORT=$(STACK_API_PORT) WEB_PORT=$(STACK_WEB_PORT)
STACK = $(STACK_ENV) docker compose -p $(STACK_PROJECT) --env-file .env.example

TRIVY ?= trivy
TRIVY_FLAGS ?= --quiet --exit-code 1 --severity HIGH,CRITICAL
TRIVY_SKIP = --skip-dirs '**/node_modules' --skip-dirs '**/.venv' --skip-dirs '**/.next' --skip-files '**/.env'

.PHONY: help install up down check check-api check-web test-stack security audit security-images version

help: ## List the commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-16s %s\n", $$1, $$2}'

install: ## Install API and web dependencies
	cd api && uv sync --locked
	cd web && pnpm install --frozen-lockfile

up: ## Build and start the whole app in Docker
	docker compose up --build

down: ## Stop the app
	docker compose down

check: check-api check-web ## Everything that runs without Docker, before each commit (-j2: faster)

check-api: ## API: security rules, style, tests
	uv run --project api ruff check api tests
	uv run --project api ruff format --check api tests
	cd api && uv run pytest

check-web: ## Site: style, types, tests, production build
	cd web && pnpm lint && pnpm typecheck && pnpm test && pnpm build

test-stack: ## Build the Docker stack, test it, remove it
	@trap '$(STACK) down --volumes --remove-orphans' EXIT; \
	$(STACK) up --build --wait && $(STACK_ENV) uv run --project api pytest -c api/pyproject.toml tests/stack

security: audit security-images ## Secrets, dependencies, Dockerfiles and images

audit: ## Secrets, dependencies and Dockerfiles
	$(TRIVY) fs $(TRIVY_FLAGS) --scanners secret,misconfig,vuln $(TRIVY_SKIP) .

security-images: ## Vulnerabilities in the two Docker images
	docker compose build
	$(TRIVY) image $(TRIVY_FLAGS) --ignore-unfixed --scanners vuln learning-app-api:$(APP_VERSION)
	$(TRIVY) image $(TRIVY_FLAGS) --ignore-unfixed --scanners vuln learning-app-web:$(APP_VERSION)

version: ## Print the version that a build would carry
	@echo "$(APP_VERSION) ($(APP_COMMIT))"
