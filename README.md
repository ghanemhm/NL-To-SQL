# NL → SQL Analytics Assistant

Ask questions about your data in plain English — get generated SQL, executed results, auto-built charts, and natural language explanations.

## Features

- **Natural language to SQL** — Claude generates safe, readable PostgreSQL queries from plain English questions
- **SQL safety guardrails** — blocks all mutating statements (DROP, DELETE, UPDATE, INSERT, etc.) and restricts to whitelisted tables
- **Live query execution** — runs SQL against your PostgreSQL database and streams results back
- **Auto chart detection** — infers the best chart type (line, bar, pie, or table) from your result shape
- **Query history** — stores past questions with "refine this query" drill-down
- **Schema browser** — shows available tables and columns in the sidebar
- **Debug panel** — developer view showing the exact prompt sent, raw model response, and validated SQL

## Tech stack

| Layer | Tech |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy, psycopg2 |
| LLM | Anthropic Claude (claude-sonnet-4-6) |
| Database | PostgreSQL |
| Frontend | React 18, TypeScript, Vite, Recharts |
| Tests | Pytest (backend), Vitest + React Testing Library (frontend) |

## Setup

### Prerequisites
- Python 3.11+
- Node 18+
- PostgreSQL running locally

### 1. Create the database

```bash
psql -U postgres -c "CREATE DATABASE nl_to_sql;"
```

### 2. Backend

```bash
cd backend

# Create and activate virtualenv
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env and paste your ANTHROPIC_API_KEY

# Seed sample data (sales, users, marketing tables)
python -m app.db.seed

# Start the API server
uvicorn app.main:app --reload
# → http://localhost:8000
# → http://localhost:8000/docs  (interactive API docs)
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## Development commands

### Backend

```bash
# Run all tests
pytest

# Run a single test file
pytest tests/test_sql_validator.py

# Lint
ruff check .

# Format
black .
```

### Frontend

```bash
npm run test        # run tests once
npm run test:watch  # watch mode
npm run lint        # ESLint
npm run build       # production build
```

## Environment variables

| Variable | Description | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | Your Anthropic API key | required |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/nl_to_sql` |
| `CLAUDE_MODEL` | Claude model to use | `claude-sonnet-4-6` |
| `DEBUG_MODE` | Expose prompt/response in API | `false` |

## Architecture

```
User question
    │
    ▼
FastAPI /api/query
    │
    ├─ get_schema_info()   ← reads whitelisted table schemas from Postgres
    │
    ├─ generate_sql()      ← builds schema-aware prompt → calls Claude API
    │
    ├─ validate_sql()      ← blocks DDL/DML, enforces whitelist, adds LIMIT
    │
    ├─ execute_user_query()← runs read-only SQL against Postgres
    │
    ├─ infer_chart_type()  ← detects line/bar/pie/table from result shape
    │
    └─ persist to query_history table
    │
    ▼
JSON response → React UI
    ├─ QueryConsole   (question input + dataset picker + example chips)
    ├─ ResultsPanel   (chart tab / table tab / SQL tab / debug tab)
    ├─ SchemaBrowser  (left sidebar, collapsible table/column tree)
    └─ HistorySidebar (right sidebar, click to re-run, delete)
```

## Sample datasets

| Table | Description |
|---|---|
| `sales` | 500 orders with product, category, amount, region, sale_date |
| `users` | 200 users with plan, country, signup_date, is_active |
| `marketing` | 12 campaigns with channel, spend, impressions, clicks, conversions |

## Built with AI pair programming

This project was built end-to-end using **Claude Code** as an AI pair programmer for:
- Initial architecture design and scaffolding
- Refactoring into clean service layers (API, LLM, validation, chart inference)
- Writing unit and integration tests
- SQL safety guardrail design
- Frontend component structure and UX polish
