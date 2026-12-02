.PHONY: help
help: ## Show available commands
	@awk 'BEGIN {FS = ":.*?## "} \
		/^# ={5,}/ { \
			getline; \
			if ($$0 ~ /^#[[:space:]]*=+/) { \
				gsub(/^#[[:space:]=]+|[[:space:]=]+$$/, "", $$0); \
				if (length($$0) > 0) printf "\n==== %s ====\n", $$0; \
				getline; \
			} \
			next; \
		} \
		/^# ====/ { \
			gsub(/^# ====[[:space:]]*|[[:space:]=]+$$/, "", $$0); \
			if (length($$0) > 0) printf "\n==== %s ====\n", $$0; \
			next; \
		} \
		/^[a-zA-Z0-9_-]+:.*?## / {printf "  %-18s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==========================
# ==== Project =============
# ==========================
.PHONY: dev-local-up

dev-local-up: ## Start infrastructure, backend and frontend locally
	@$(MAKE) infra-up
	@$(MAKE) -j2 back-local-up front-local-up

# ==========================
# ==== Infrastructure ======
# ==========================
.PHONY: infra-up infra-down infra-logs infra-ps

infra-up: ## Start PostgreSQL and Redis in Docker
	docker compose --env-file backend/.env.dev -f compose.dev.yml up -d postgres redis

infra-down: ## Stop PostgreSQL and Redis (keep data)
	docker compose --env-file backend/.env.dev -f compose.dev.yml stop postgres redis

infra-logs: ## Follow PostgreSQL and Redis logs
	docker compose --env-file backend/.env.dev -f compose.dev.yml logs -f postgres redis

infra-ps: ## Show infrastructure container status
	docker compose --env-file backend/.env.dev -f compose.dev.yml ps

# ==========================
# ==== Backend FastAPI =====
# ==========================
.PHONY: back-local-up

back-local-up: ## Run FastAPI locally
	uv --directory backend run fastapi dev main.py

# ==========================
# ==== Frontend Nuxt =======
# ==========================
.PHONY: front-local-up

front-local-up: ## Run Nuxt frontend locally
	npm --prefix frontend run dev

# ==========================
# ==== Tests ===============
# ==========================
.PHONY: test test-down test-logs

test: ## Build and run backend tests in an isolated Docker stack, then remove it
	@docker compose --env-file backend/.env.test -f compose.test.yml up --build --abort-on-container-exit --exit-code-from tests tests; \
	status=$$?; \
	docker compose --env-file backend/.env.test -f compose.test.yml down -v; \
	exit $$status

test-down: ## Stop and remove test containers and test volumes
	docker compose --env-file backend/.env.test -f compose.test.yml down -v

test-logs: ## Show test stack logs
	docker compose --env-file backend/.env.test -f compose.test.yml logs -f
