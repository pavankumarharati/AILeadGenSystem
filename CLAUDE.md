# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

AILeadGenSystem — open source AI-agentic marketing platform. One API call (`POST /api/v1/generate/`) takes a business URL or description and autonomously produces: brand kit → ad creatives → landing page → campaign configs → scheduled social posts. Inspired by vibiz.ai but fully open source and self-hosted.

---

## Commands

```bash
# Start infrastructure (Postgres + Redis via Docker)
make infra-up

# Run backend (loads .env, auto-reload)
make dev
# or: .venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# Run frontend dev server
cd frontend && npm run dev

# One-liner local stack
make launch-beta   # = infra-up + migrate + start

# Database migrations
make migrate                      # apply pending migrations
make migrate-gen msg="add_table"  # autogenerate new migration
make db-shell                     # psql into running Postgres container

# Tests
make test                         # all tests
.venv/bin/pytest tests/test_api.py::test_register -v  # single test

# Linting
make lint   # ruff check + format

# Install deps
make install   # uv pip install -r requirements.txt + playwright browsers
```

---

## Architecture

### Request Flow

```
HTTP request
  → FastAPI (api/main.py)          # slowapi rate limiting, JWT auth, CORS
    → api/routes/generate.py       # creates Job row in Postgres, returns job_id
      → background task
        → pipelines/autonomous_runner.py   # retry loop (max 3, backoff 2/8/30s)
          → pipelines/vibiz_flow.py        # LangGraph StateGraph, 5 nodes
            → agents/*.py                  # each node calls one agent
              → agents/base.py._call()     # Gemini 2.5 Flash via google-genai SDK
```

### AI Layer

All agents inherit `BaseAgent` (`agents/base.py`). Key contract:
- `run(task: dict) → AgentOutput(status, output, next_action, confidence)`
- `_call(messages, system)` — synchronous Gemini call, converts anthropic-style message dicts to `types.Content`
- Client is lazy-initialized (property), not in `__init__` — safe for tests without `GOOGLE_API_KEY`
- Model: `GEMINI_MODEL` env var, defaults to `gemini-2.5-flash`

### Pipeline (vibiz_flow.py)

LangGraph `StateGraph` with `VibizState` TypedDict. Nodes run sequentially:
1. `brand_extract` → `BrandExtractorAgent` (Firecrawl scrape → brand kit JSON)
2. `generate_creatives` → `CreativeGeneratorAgent` (social posts A/B, ad copy)
3. `build_landing_page` → `LandingPageBuilderAgent` (full HTML + Stripe checkout)
4. `launch_campaigns` → `CampaignLauncherAgent` (Meta/Google/LinkedIn/TikTok configs)
5. `schedule_posts` → `PostSchedulerAgent` (optimal-time calendar)

`run_vibiz()` streams via `astream()` so each completed node fires `on_step_complete` callback → live DB updates.

### Autonomous Runner (pipelines/autonomous_runner.py)

Wraps `run_vibiz()` with goal-oriented retry: if any step raises, retries full pipeline up to 3 times with 2/8/30s backoff. Writes live state to the `jobs` Postgres row after every node. Never stops until success or retries exhausted.

### Auth

JWT Bearer tokens. `auth/deps.py::get_current_user` — FastAPI dependency, decodes token, returns payload dict `{sub, email, plan}`. `require_plan(min_plan)` — factory dependency for plan-gating endpoints. Plans ordered: `starter < plus < pro < agency`.

### Database

Async SQLAlchemy + asyncpg. Session factory in `db/session.py`. All routes use `Depends(get_db)` for `AsyncSession`. Alembic manages migrations — always autogenerate from model changes, never write migrations by hand. Key models:
- `Job` — every `POST /generate/` run, persisted with live step state
- `User` + `Workspace` — one workspace per user, plan-gated credits
- `Lead` — captured leads with ICP score and UTM attribution
- `BrandKit` / `Campaign` / `ScheduledPost` — pipeline outputs

### Frontend

Vite + React 18 + React Router v7. No state management library — local `useState` + context only. `AuthContext.jsx` stores JWT in localStorage. `api.js` is an axios instance with JWT interceptor + 401 → `/login` redirect. All pages use inline styles (no Tailwind classes at component level — Tailwind v4 via `@import "tailwindcss"` in `index.css`). Vite proxies `/api` → `localhost:8000`.

Protected routes: wrap in `<PrivateRoute>` → redirects to `/login` if no user. Public-only routes (login/register): wrap in `<PublicOnly>` → redirects to `/dashboard` if already authed.

---

## Key Conventions

**Agent outputs** — always return `AgentOutput`. Status must be one of: `success`, `partial`, `failed`, `needs_human`. The vibiz flow checks `result.status == "failed"` to route to error state.

**Route pattern** — every protected route:
```python
async def endpoint(user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
```

**Migrations** — after changing any model, run `make migrate-gen msg="description"` then `make migrate`. The `alembic/env.py` imports all models for autogenerate to work — add new models there if created.

**Env vars** — `GOOGLE_API_KEY` is required for agents to run. `JWT_SECRET` must be set to a real secret (`openssl rand -hex 32`) in prod. `DATABASE_URL` uses `postgresql+asyncpg://` scheme (not `postgresql://`).

**Rate limiting** — `POST /api/v1/generate/` is capped at 10/hour via slowapi. The limiter is on `app.state.limiter` — pass `request: Request` as first arg to rate-limited endpoints.

---

## Deploy

**Free stack:** Vercel (frontend) + Railway (backend + Postgres) + Upstash (Redis).

```bash
# Backend → Railway
# Connect GitHub → Railway reads railway.json
# startCommand: alembic upgrade head && uvicorn api.main:app ...

# Frontend → Vercel
# Update frontend/vercel.json rewrites to point to Railway API URL
vercel --cwd frontend
```

`render.yaml` and `Procfile` also present for Render/Heroku/Fly alternatives.

---

## Owner

Pavan Harati (pavan.harati@gmail.com) · PostHog org: BuiltAI (id: 019d2d81-eb97-0000-4bb3-0d3fad5a5540)
