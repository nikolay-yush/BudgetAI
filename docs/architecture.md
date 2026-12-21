# System Architecture — BudgetAI

## 1. Overview

**BudgetAI** is an AI-assisted personal finance and budgeting platform designed around predictable, low-overhead services and a strict separation between core financial ledger operations and asynchronous AI processing.

### Core Capabilities
- **Multi-Wallet Accounting:** Track balances across multiple accounts, cards, and currencies (`Wallets`).
- **Categorized Cash Flow:** Structure income, expenses, and transfers under user-defined and system categories (`Categories`).
- **Transaction Ledger:** Maintain an auditable history of financial operations with balance consistency (`Transactions`).
- **AI Financial Analysis:** Analyze spending habits, detect anomalies, forecast budget burn rate, and generate actionable insights.
- **Receipt & Invoice Parsing:** Upload a receipt photo or PDF; extract merchant, date, line items, and total amount via OCR + LLM into a pre-filled transaction draft.

---

## 2. High-Level Component Architecture

```mermaid
flowchart LR
    Client[Frontend / Nuxt 4] -->|HTTPS / REST + Cookies| Gateway[Nginx / FastAPI API]
    Bot[Telegram Bot] -->|REST / Internal API| Gateway

    Gateway -->|Async SQLAlchemy| PG[(PostgreSQL)]
    Gateway -->|Sessions, Rate Limit, Cache| Redis[(Redis)]

    Gateway -->|Receipt Upload / Analysis Request| Worker[AI & OCR Service]
    Worker -->|Vision / LLM API| LLM[External or Local LLM]
    Worker -->|Draft Transaction / Report| PG
```