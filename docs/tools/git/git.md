# GIT 

# 🎯 Short overview
  **Git** is a distributed version control system that tracks every change in your codebase locally, while **GitHub** is the cloud platform built around Git for hosting repositories, code review, and CI/CD automation.

  **What problems it solves:**
    *No more "final_v2_really_final" backups:* keeps a complete, searchable history of every change with the ability to roll back broken code in seconds.
  
    *Safe parallel development:* isolated branches let you build features or fix bugs without breaking the working main branch.

    *Seamless collaboration & review:* pull requests, inline comments, and conflict resolution keep team changes transparent and controlled.
    
    *Automation & reliability:* GitHub Actions runs tests, linters, and security checks automatically on every push.

# ⚙️ Technical overwiew

  ## Commit Format
   <type>(<app-folder>/<module>): <summary>

   ## Commit Types
   * **`feat`** — adds new functionality or a user-facing feature.
   * **`fix`** — resolves a bug or unexpected behavior.
   * **`refactor`** — restructures existing code without changing its behavior.
   * **`test`** — adds, updates, or fixes unit/integration/E2E tests.
   * **`docs`** — updates documentation, guides, comments, or templates.
   * * **`chore`** — handles tooling, configs, dependencies, or routine maintenance.
   * * **`perf`** — improves performance, speed, or resource usage.
   * * **`ci`** — configures or updates CI/CD pipelines and workflows.
   * * **`build`** — modifies the build system, Docker images, or external dependencies.
     

   *Examples:*
   - feat(backend/wallets): add multi-currency wallet creation
   
   - fix(root/docker): wait for postgres healthcheck before backend start
   - 
    refactor(backend/users): move password verification to service layer

   - test(backend/wallets): cover negative balance validation
   
   - docs(docs/auth): update session and refresh token schema notes
   - chore(backend/tooling): configure ruff and mypy settings