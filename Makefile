.PHONY: help dev

# ==========================
# ==== Project =============
# ==========================
help: ## Show available commands
	@awk 'BEGIN {FS = ":.*?## "} \
		/^# ==== / {gsub(/^# ==== | ====$/, "", $$0); printf "\n==== %s ====\n", $$0; next} \
		/^[a-zA-Z0-9_-]+:.*?## / {printf "  %-16s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

dev: ## Start fullstack application
	@$(MAKE) -j2 back-up front-up

# ==========================
# ==== PostgreSQL ==========
# ==========================
.PHONY: pg-up pg-down pg-logs

pg-up: ## Start PostgreSQL
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml up -d --wait postgres

pg-down: ## Stop PostgreSQL
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml stop postgres

pg-logs: ## Show PostgreSQL logs
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml logs -f postgres

# ==========================
# ==== Redis ===============
# ==========================
.PHONY: redis-up redis-down redis-logs

redis-up: ## Start Redis
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml up -d --wait redis

redis-down: ## Stop Redis
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml stop redis

redis-logs: ## Show Redis logs
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml logs -f redis

# ==========================
# ==== Backend =============
# ==========================
.PHONY: back-up

back-up: ## Run FastAPI locally
	@$(MAKE) pg-up
	@$(MAKE) redis-up
	uv --directory backend run fastapi dev main.py

# ==========================
# ==== Frontend ============
# ==========================
.PHONY: front-up

front-up: ## Run Nuxt locally
	npm --prefix frontend run dev

# ==========================
# ==== Tests ===============
# ==========================
.PHONY: test-db-up test-db-down test-db-reset

test-db-up: ## Start test PostgreSQL and Redis
	docker compose --env-file backend/.env.test -f docker-compose.test.yml up -d --wait

test-db-down: ## Stop and remove test containers (keep volumes)
	docker compose --env-file backend/.env.test -f docker-compose.test.yml down

test-db-reset: ## Remove test containers and all test data
	docker compose --env-file backend/.env.test -f docker-compose.test.yml down -v