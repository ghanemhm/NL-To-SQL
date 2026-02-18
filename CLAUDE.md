# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development commands

### Backend (from `backend/`)
```bash
# Setup (once)
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # then add ANTHROPIC_API_KEY

# Create DB and seed sample data
psql -U postgres -c "CREATE DATABASE nl_to_sql;"
python -m app.db.seed

# Run dev server
uvicorn app.main:app --reload          # http://localhost:8000

# Tests
pytest                                  # all tests
pytest tests/test_sql_validator.py      # single file
pytest -k "test_blocks_drop"            # single test by name

# Lint + format
ruff check . && black .
```

### Frontend (from `frontend/`)
```bash
npm install
npm run dev           # http://localhost:5173 (proxies /api to :8000)
npm run test          # Vitest one-shot
npm run test:watch    # Vitest watch
npm run lint          # ESLint
npm run build         # tsc + vite build
```

## Architecture

```
backend/app/
├── main.py              FastAPI app, CORS, lifespan (creates tables on startup)
├── config.py            Pydantic Settings — reads .env
├── api/
│   ├── routes.py        All endpoints: POST /api/query, GET /api/history, GET /api/schema, DELETE /api/history/{id}
│   └── schemas.py       Pydantic request/response models
├── services/
│   ├── llm_provider.py  LLMProvider ABC + ClaudeProvider (singleton: llm_provider)
│   ├── sql_generator.py Builds schema-aware prompt, calls llm_provider, extracts JSON
│   ├── sql_validator.py Safety guardrails — WHITELISTED_TABLES, blocked keywords, auto-LIMIT
│   └── chart_inference.py infer_chart_type() + build_chart_config() → Recharts-compatible dict
└── db/
    ├── database.py      SQLAlchemy engine/session, execute_user_query(), get_schema_info()
    ├── models.py        QueryHistory ORM model
    └── seed.py          Creates tables + seeds sales/users/marketing data (500/200/12 rows)

frontend/src/
├── App.tsx              Root layout: schema load, history load, query dispatch
├── lib/api.ts           Typed fetch wrapper for all backend endpoints
├── types/index.ts       Shared TS types (QueryResponse, HistoryItem, ChartConfig, …)
└── components/
    ├── QueryConsole     Question textarea + dataset picker + example chips
    ├── ResultsPanel     Tab switcher: Chart | Table | SQL | Debug
    ├── ChartRenderer    Recharts line/bar/pie with dark theme
    ├── SchemaBrowser    Collapsible left sidebar showing tables + columns
    ├── HistorySidebar   Right sidebar; click to re-run, hover to delete
    └── DebugPanel       Shows raw prompt, model response, validated SQL
```

## Key design decisions

**SQL safety** — `validate_sql()` in `services/sql_validator.py`:
- Rejects anything that isn't a `SELECT` at position 0
- Blocks a hard-coded set of DDL/DML keywords via token scan
- Checks all `FROM`/`JOIN` targets against `WHITELISTED_TABLES = {"sales", "users", "marketing"}`
- Auto-appends `LIMIT 1000` if not already present

**LLM layer** — `LLMProvider` ABC in `services/llm_provider.py` makes Claude swappable. The `ClaudeProvider` singleton is imported by `sql_generator.py`. To mock in tests, patch `app.services.sql_generator.llm_provider`.

**Chart inference** — `infer_chart_type()` in `services/chart_inference.py` inspects column names (date keywords → line) and value types (2 cols ≤10 rows → pie, categorical+numeric ≤50 rows → bar).

**Debug mode** — set `DEBUG_MODE=true` in `.env` to include `DebugInfo` (prompt, raw response, validated SQL) in every `/api/query` response. The frontend renders it in the "Debug" tab.

**Vite proxy** — `vite.config.ts` proxies `/api/*` and `/health` to `http://localhost:8000`, so no CORS issues in dev and no hardcoded backend URL in frontend code.

## Whitelisted datasets

| Table | Rows | Key columns |
|---|---|---|
| `sales` | 500 | customer, product, category, amount, quantity, sale_date, region |
| `users` | 200 | name, email, signup_date, plan, is_active, country |
| `marketing` | 12 | campaign_name, channel, spend, impressions, clicks, conversions, start_date, end_date |

To add a new dataset: (1) add a `CREATE TABLE` block to `seed.py`, (2) add the table name to `WHITELISTED_TABLES` in `sql_validator.py`, (3) add example questions to `EXAMPLE_QUESTIONS` in `QueryConsole.tsx`.
