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
.PHONY: pg-up pg-down pg-restart pg-recreate pg-logs

pg-up: ## Start PostgreSQL
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml up -d --wait postgres

pg-down: ## Stop PostgreSQL
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml stop postgres

pg-restart: ## Restart PostgreSQL
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml restart postgres

pg-recreate: ## Recreate PostgreSQL container
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml up -d --wait --force-recreate postgres

pg-logs: ## Show PostgreSQL logs
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml logs -f postgres

# ==========================
# ==== Redis ===============
# ==========================
.PHONY: redis-up redis-down redis-recreate redis-logs

redis-up: ## Start Redis
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml up -d --wait redis

redis-down: ## Stop Redis
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml stop redis

redis-recreate: ## Recreate Redis container
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml up -d --wait --force-recreate redis

redis-restart: ## Restart Redis
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml restart redis

redis-logs: ## Show Redis logs
	docker compose --env-file backend/.env.dev -f docker-compose.dev.yml logs -f redis


# ==========================
# ==== Background Worker Taskiq ===
# ==========================

WORKER_PID := /tmp/budgetai-worker.pid
WORKER_LOG := /tmp/budgetai-worker.log

.PHONY: taskiq-up taskiq-down taskiq-restart taskiq-logs taskiq-status

taskiq-up: ## Start Taskiq worker locally
	@if [ -f $(WORKER_PID) ] && kill -0 $$(cat $(WORKER_PID)) 2>/dev/null; then \
		echo "Worker is already running."; \
	else \
		rm -f $(WORKER_PID); \
		uv --directory backend run taskiq worker \
			app.core.tasks.broker:broker \
			app.features.notifications.tasks \
			--workers 1 \
			--max-async-tasks 5 \
			--max-prefetch 0 \
			>> $(WORKER_LOG) 2>&1 & \
		echo $$! > $(WORKER_PID); \
		echo "Worker started. PID: $$(cat $(WORKER_PID))"; \
	fi

taskiq-down: ## Stop Taskiq worker
	@if [ -f $(WORKER_PID) ]; then \
		kill $$(cat $(WORKER_PID)) 2>/dev/null || true; \
		rm -f $(WORKER_PID); \
		echo "Worker stopped."; \
	else \
		echo "Worker is not running."; \
	fi

taskiq-restart: ## Restart Taskiq worker
	@$(MAKE) taskiq-down
	@sleep 1
	@$(MAKE) taskiq-up

taskiq-logs: ## Follow Taskiq worker logs
	@touch $(WORKER_LOG)
	tail -f $(WORKER_LOG)

taskiq-status: ## Check Taskiq worker status
	@if [ -f $(WORKER_PID) ] && kill -0 $$(cat $(WORKER_PID)) 2>/dev/null; then \
		echo "Worker is running. PID: $$(cat $(WORKER_PID))"; \
	else \
		echo "Worker is not running."; \
	fi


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
# ==== Test ================
# ==========================
.PHONY: test-db-up test-db-down test-db-restart test-db-reset test-db-logs

test-db-up: ## Start test PostgreSQL and Redis
	docker compose --env-file backend/.env.test -f docker-compose.test.yml up -d --wait

test-db-down: ## Remove test containers and keep volumes
	docker compose --env-file backend/.env.test -f docker-compose.test.yml down

test-db-restart: ## Restart test PostgreSQL and Redis
	docker compose --env-file backend/.env.test -f docker-compose.test.yml restart

test-db-reset: ## Remove test containers and all test data
	docker compose --env-file backend/.env.test -f docker-compose.test.yml down -v

test-db-logs: ## Show test infrastructure logs
	docker compose --env-file backend/.env.test -f docker-compose.test.yml logs -f