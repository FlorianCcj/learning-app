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

# Same for the tests in a browser. Compose reads its project and settings from these variables.
E2E_STACK = COMPOSE_PROJECT_NAME=learning-app-e2e COMPOSE_ENV_FILES=.env.example \
  API_PORT=$(STACK_API_PORT) WEB_PORT=$(STACK_WEB_PORT) \
  RATE_LIMIT_SESSION=100000 RATE_LIMIT_ADDRESS=100000 SIGN_IN_RATE_LIMIT_ADDRESS=100000 \
  RECOVERY_RATE_LIMIT_ADDRESS=100000 # a test goes faster than a person
# make test-e2e E2E_FLAGS="--project=desktop -g clavier"
E2E_FLAGS ?=

CONTRACT = lib/api/openapi.json --output lib/api/schema.ts

TURSO = docker compose -p learning-app-turso -f tests/turso/docker-compose.yml

API_PORT ?= 8000
DEV_API_ENV = APP_ENV=development AUTH_MODE=mock PUBLIC_URL=http://localhost:3000 \
  DATABASE_URL=sqlite:///dev.db

TRIVY ?= trivy
TRIVY_FLAGS ?= --quiet --exit-code 1 --severity HIGH,CRITICAL
TRIVY_SKIP = --skip-dirs '**/node_modules' --skip-dirs '**/.venv' --skip-dirs '**/.next' --skip-files '**/.env'

.PHONY: help install up down check check-api check-web test-stack test-e2e test-turso dev-api contract migration rollback deadlines security audit security-images version deploy-tools

help: ## List the commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-16s %s\n", $$1, $$2}'

install: ## Install the dependencies, and the browser used by the tests
	cd api && uv sync --locked
	cd web && pnpm install --frozen-lockfile
	cd e2e && pnpm install --frozen-lockfile && pnpm exec playwright install --only-shell chromium

up: ## Build and start the whole app in Docker
	docker compose up --build $(UP_FLAGS)

down: ## Stop the app
	docker compose down

check: check-api check-web ## Everything that runs without Docker, before each commit (-j2: faster)

check-api: ## API: security rules, style, imports between layers, tests
	uv run --project api ruff check api tests
	uv run --project api ruff format --check api tests
	cd api && uv run lint-imports --no-logo && uv run pytest
	@uv run --project api python -m learning_app_api.contract | diff -u web/lib/api/openapi.json - \
	  || { echo "The contract changed: run 'make contract'."; exit 1; }

check-web: ## Site: style, types, tests, production build
	@cd web && pnpm -s openapi-typescript $(CONTRACT) --check \
	  || { echo "The generated types are out of date: run 'make contract'."; exit 1; }
	cd web && pnpm lint && pnpm typecheck && pnpm test && pnpm build

test-stack: ## Build the Docker stack, test it, remove it
	@trap '$(STACK) down --volumes --remove-orphans' EXIT; \
	$(STACK) up --build --wait && $(STACK_ENV) uv run --project api pytest -c api/pyproject.toml tests/stack

test-e2e: ## Start the app as `make up` does, use it in a real browser, remove it
	cd e2e && pnpm typecheck
	@trap '$(E2E_STACK) docker compose down --volumes --remove-orphans' EXIT; \
	$(E2E_STACK) $(MAKE) --no-print-directory up UP_FLAGS=--wait \
	  && $(E2E_STACK) E2E_BASE_URL=http://localhost:$(STACK_WEB_PORT) \
	    pnpm --dir e2e exec playwright test $(E2E_FLAGS)

test-turso: ## API tests again, on Turso's own database server, in Docker
	@trap '$(TURSO) down' EXIT; $(TURSO) run --rm --quiet-pull tests

dev-api: ## API alone, without Docker, restarted at each change
	cd api && $(DEV_API_ENV) uv run python -m learning_app_api.store.migrate \
	  && $(DEV_API_ENV) uv run fastapi dev --port $(API_PORT)

contract: ## Update the contract and the types the site is built on, after a change in the API
	uv run --project api python -m learning_app_api.contract > web/lib/api/openapi.json
	cd web && pnpm -s openapi-typescript $(CONTRACT)

migration: ## New migration from the tables in the code, to review: make migration NAME="add decks"
	cd api && $(DEV_API_ENV) uv run python -m learning_app_api.store.migrate \
	  && $(DEV_API_ENV) uv run alembic revision --autogenerate -m "$(NAME)"

rollback: ## Undo migrations, and lose the data they added: make rollback TO=0004
	docker compose run --rm migrate python -m learning_app_api.store.migrate --undo-to $(TO)

deadlines: ## Daily run on the app started by `make up` (Vercel calls it once a day)
	docker compose exec api python -m learning_app_api.deadlines

security: audit security-images ## Secrets, dependencies, Dockerfiles and images

audit: ## Secrets, dependencies and Dockerfiles
	$(TRIVY) fs $(TRIVY_FLAGS) --scanners secret,misconfig,vuln $(TRIVY_SKIP) .

security-images: ## Vulnerabilities in the two Docker images
	docker compose build
	$(TRIVY) image $(TRIVY_FLAGS) --ignore-unfixed --scanners vuln learning-app-api:$(APP_VERSION)
	$(TRIVY) image $(TRIVY_FLAGS) --ignore-unfixed --scanners vuln learning-app-web:$(APP_VERSION)

deploy-tools: ## Vercel and Turso command-line tools, in tools/ only
	cd tools && pnpm install --frozen-lockfile
	./tools/install-turso.sh

version: ## Print the version that a build would carry
	@echo "$(APP_VERSION) ($(APP_COMMIT))"
