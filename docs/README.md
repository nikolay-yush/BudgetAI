# Documentation Guide

This file defines how documentation is organized and maintained across **BudgetAI**.

## ! Never put in docs:
`Secrets, tokens, real user data, prod hosts/IPs!!!`

## 1. Where Docs Live ("Docs Near Code")

*Use these placeholders in documentation guides to show where files belong without repeating every path by hand:*

- **`<docs>`**: Documentation folder (`docs/`), either at the repository root or inside a layer (`<layer>/docs/`).
- **`<layer>`**: Monorepo layer or service name (`backend`, `frontend`, `infra`, `tg-bot`, `service`).
- **`<scope-folder>`**: Subfolder for a specific feature, module, or topic within that scope (`users`, `auth`, `wallets`, `receipts`).
- **`<assets>`**: stores text files, visual media for specific scope (screenshots, UI captures, exported diagrams, or sample images).

### Examples

- `docs/README.md` — documentation guide and conventions
- `docs/backend/auth/auth.md` — backend feature guide, descriptions, and architectural decision history
- `docs/backend/auth/troubleshooting.md` — backend bugs and fixes history for auth
- `docs/frontend/troubleshooting.md` — frontend bugs and fixes history
- `docs/backend/assets/diagram.png` — backend explanatory diagrams


## 2. Assets: diagrams, media, files...

*Save in `docs/<layer>/<scope-folder>/<assets>` folders paths where this assets needed*

  **Flows, ERDs, and sequence diagrams**
  **Screenshots and exported graphics** 
  **Specific files**

---

## 3. Troubleshooting.md

*Log real issues, root causes, and fixes discovered during development.*

### [YYYY-MM-DD] [<layer>/<scope>] Short problem summary
- **Symptom:** What error or unexpected behavior occurred.
- **Root Cause:** Why it happened.
- **Fix:** What solved it.

## 4. Features development docs

# Feature: <Feature Name>

## Overview
What the feature does, its scope, and the main flow.

## Technical essence of data:
- **Data representation:** Description of the data, storage method, and source of the data.
- **Processing & Flow:** Processing and transformation algorithm; which operations to perform.
- **Expected Result:** Expected output, response shape, state changes, or side effects.

## Notes & Rules & Edge Cases:
- Notes on behavior, conditions, and management.
- Restricted rules, resources, or execution sequence.
- Error cases, fallback behavior, pitfalls.

## Decisions:
- **[YYYY-MM-DD]** Short Decision Title
  - **Context:** Why a decision was needed.
  - **Decision:** What was chosen.
  - **Alternatives:** What else was considered and why it was not chosen.
  - **Consequences:** Constraints or follow-up rules for the team.

5. ## Tools choice docs
   # <Tool / Component Name> — <Role in Project>

  ## Overview
  What this tool/component is and what role it plays in the project.

  ## Why <Tool / Component Name>
  - Key advantages and trade-offs specifically for this project's domain, workload, or stack.

  ## Current Setup & Scope
  - How it is run, configured, or integrated right now.
  - What is already in place vs. what is planned or deferred.

  ## Notes & Rules & Edge Cases
  - Important operational constraints, conventions, or gotchas to watch out for.

  ## Decisions
  - **[Topic / YYYY-MM-DD]** Short Decision or Approach Title
    - **Context:** Why a choice or rule was needed.
    - **Decision:** What was chosen.
    - **Alternatives:** What else was considered and why it was skipped.
    - **Consequences:** Constraints or follow-up rules going forward.