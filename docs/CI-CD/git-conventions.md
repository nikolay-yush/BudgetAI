## GIT rules

*Commit rules*
<type>(<layer>/<scope>): <summary>

<layer> - the part of the system that touching
    `backend` - API, domain logic, database models, migrations, and backend tests
    `frontend` - UI pages, state stores, components, and client logic
    `root` - root environment, containers, orchestration, configs, and CI/CD
    `tg-bot` -Telegram bot handlers, notifications, and commands
    `service` - standalone microservice or dedicated background worker
    `docs` - project documentation guides and templates
    `tests` - integration, E2E, and cross-service test suites

<scope> - which functionality of layer is affected


| <type>      | Purpose                        | Example 
| `feat`     | New functionality              | `feat(backend/wallets): add multi-currency wallet creation` |
| `fix`      | Bug fix                        | `fix(infra/docker): wait for postgres healthcheck before backend start` |
| `refactor` | Code restructuring without behavior change | `refactor(backend/users): move password verification to service layer` |
| `tests`     | Adding or updating tests       | `test(backend/wallets): cover negative balance validation` |
| `docs`     | Documentation updates          | `docs(docs/): update schema diagram and index notes` |
| `chore`    | Tooling conf libs dependencies | `chore(backend/): configured towl settings` |
| `perf`     | Performance optimization       | `perf(backend/transactions): add composite index on user_id and created_at` |
| `ci`       | CI/CD pipeline configuration   | `ci(infra/github): run pytest and ruff on pull requests` |
| `build`    | Build system or external dependencies | `build(infra/docker): pin python and node base image versions` |
| `tests`     | Adding or updating tests       | `test(backend/users): cover case-insensitive email uniqueness` |