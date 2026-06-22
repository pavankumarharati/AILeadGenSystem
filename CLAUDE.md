# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

WebCrew AI — founder-led AI growth agency platform for local businesses. The public offer is website + AI reception + growth, sold through a free AI Growth Audit. The operator product underneath is AI Growth OS: it accepts one client website URL, stores a client growth workspace, generates structured SEO/AEO/GEO/VSO/Ads/Social/Analytics outputs, writes artifacts to disk, and shows daily recommendations. The first demo/acquisition vertical is local dentists.

The earlier generic lead-generation/campaign flow still exists for compatibility, but WebCrew AI / AI Growth OS is now the primary product surface.

---

## Commands

```bash
# Initial setup
make setup-env   # copy .env.example → .env; then fill in API keys

# Start local infrastructure (Postgres + Redis via Docker)
make infra-up

# Run backend (loads .env, auto-reload)
make dev
# or: .venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# Run frontend dev server
cd frontend && npm run dev

# One-liner local stack
make launch-beta   # = infra-up + migrate + start

# Background workers (required for Celery task queue)
make worker   # Celery worker (concurrency=4)
make beat     # Celery beat scheduler (periodic tasks)

# Self-hosted Firecrawl (scraping engine used by BrandExtractorAgent)
make firecrawl-up
make firecrawl-down

# Paperclip — agent manager UI
make paperclip-dev   # starts pnpm dev in tools/paperclip

# Database migrations
make migrate                      # apply pending migrations
make migrate-gen msg="add_table"  # autogenerate new migration
make db-shell                     # psql into running Postgres container

# Tests (isolated async SQLite DB; no local Postgres required)
make test                         # all tests
.venv/bin/pytest tests/test_api.py::test_register -v  # single test

# Linting
make lint   # ruff check + format

# Install deps
make install   # uv pip install -r requirements.txt + playwright browsers

# Watchdog / observability
make health          # run watchdog health check once
make monitor-start   # install launchd watchdog (every 5 min, logs/watchdog.log)
make monitor-stop
make monitor-logs    # tail watchdog log

# Repo tracker (daily open-source repo monitor)
make tracker-start   # launchd job, runs daily at 9am, logs/repo_tracker.log
make tracker-stop
```

---

## Architecture

### Request Flow

```
HTTP request
  → FastAPI (api/main.py)             # slowapi rate limiting, JWT auth, CORS
    → api/routes/growth_os.py         # AI Growth OS client intake/read model/generation
      → services/growth_os.py         # deterministic MVP artifacts, no external integrations
        → models/growth.py            # clients, agents, assets, analytics signals, daily reports
```

Legacy campaign generation remains available at `POST /api/v1/generate/`.

### AI Layer

All agents inherit `BaseAgent` (`agents/base.py`). Key contract:
- `run(task: dict) → AgentOutput(status, output, next_action, confidence)`
- `_call(messages, system)` — synchronous Gemini/Groq call, converts anthropic-style message dicts to provider messages
- `_acall(messages, system)` — async-safe wrapper that runs blocking provider calls off the event loop
- Client is lazy-initialized (property), not in `__init__` — safe for tests without `GOOGLE_API_KEY`
- Model: `GEMINI_MODEL` env var, defaults to `gemini-2.5-flash`

### AI Growth OS MVP

Primary endpoints:
- `POST /api/clients` — create a client/business workspace from `websiteUrl`, optional `businessName`, `industry`, and `location`
- `GET /api/dashboard` — read clients, agents, generated growth assets, analytics signals, daily reports, and stats
- `POST /api/clients/{id}/generate-growth-plan` — crawl the submitted homepage, create local growth artifacts, and persist DB records
- `POST /api/clients/{id}/analytics` — ingest manual/API analytics metrics and generate an updated daily report
- `PATCH /api/clients/{id}/scheduled-actions/{action_id}` — update operator action status
- `POST /api/clients/{id}/scheduled-actions/{action_id}/dispatch` — dispatch an action to `N8N_WEBHOOK_URL` when configured
- `POST /api/clients/{id}/integrations/webhook` — receive n8n/automation events for the client workspace

Artifact generation currently creates:
- Website Intel from the submitted homepage URL
- Business Intelligence
- SEO
- AEO
- GEO
- Voice Search
- Video Search
- Ads/Social
- Analytics
- Daily Report

Artifacts default to `generated/<client-slug>/`. Tests override this with `GENERATED_ROOT`. Homepage crawling uses open-source Firecrawl first (`FIRECRAWL_API_URL`, default `http://localhost:3002`; start locally with `make firecrawl-up`), parses Firecrawl markdown/html/links into `website_intel`, and falls back to a lightweight `httpx` + BeautifulSoup fetch if Firecrawl is unavailable.

Generation runs through `pipelines/growth_os_flow.py` as a LangGraph flow (`crawl -> plan -> package`) with a sequential fallback. The MVP persists memory facts, scheduled actions, and integration events in Postgres/SQLite; Qdrant/LlamaIndex can replace or augment this memory layer later.

### Outbound Audit Engine

This is the launch motion for the first 10 clients. It supports audit-led outbound rather than waitlists/surveys.

Primary endpoints:
- `GET /api/outbound` — read prospects, audits, outreach drafts, and CRM stats
- `POST /api/outbound/prospects` — add one prospect
- `POST /api/outbound/prospects/import` — bulk import prospects from structured JSON
- `POST /api/outbound/prospects/{id}/audit` — crawl the prospect site and generate a free growth audit
- `POST /api/outbound/prospects/{id}/outreach-draft` — generate a short audit-led email draft
- `PATCH /api/outbound/prospects/{id}` — update CRM status and notes

CRM statuses: `identified`, `audited`, `drafted`, `contacted`, `replied`, `booked`, `won`, `lost`.

First-10 workflow:
1. Pick one vertical/city, e.g. dentists in Austin.
2. Add/import 25-100 prospects.
3. Generate audits for the strongest prospects.
4. Generate outreach drafts.
5. Human-review and send.
6. Move statuses through contacted/replied/booked/won.

### Legacy LangGraph Pipelines

**`vibiz_flow.py`** — legacy brand kit / creative pipeline (triggered by `POST /api/v1/generate/`):
1. `brand_extract` → `BrandExtractorAgent` (Firecrawl scrape → brand kit JSON)
2. `generate_creatives` → `CreativeGeneratorAgent` (social posts A/B, ad copy)
3. `generate_images` → `ImageGeneratorAgent` (brand-consistent visuals)
4. `build_landing_page` → `LandingPageBuilderAgent` (full HTML + lead capture)
5. `launch_campaigns` → `CampaignLauncherAgent` (Meta/Google/LinkedIn/TikTok configs)
6. `schedule_posts` → `PostSchedulerAgent` (optimal-time calendar)

`run_vibiz()` streams via `astream()` so each completed node fires `on_step_complete` callback → live DB updates.

**`langgraph_flow.py`** — autonomous lead-gen pipeline (`LeadGenState`). Nodes run up to 10 iterations:
1. `orchestrate` → `OrchestratorAgent` (goal decomposition)
2. `hunt_leads` → `LeadHunterAgent` (scrape/qualify/enrich/score)
3. `create_content` → `ContentCreatorAgent` (platform-native content, A/B variants)
4. `outreach` → `OutreachAgent` (sequences per lead, max 10 leads/run)
5. `analytics` → `AnalyticsAgent` (counts + performance summary)

Exit condition: `iteration >= 10` or explicit `END` signal.

### Celery Task Queue (`pipelines/tasks.py`)

Lead-gen pipeline agents also have Celery task wrappers (`hunt_leads_task`, `create_content_task`, `send_outreach_task`, `run_analytics_task`). Tasks use `asyncio.run()` to call async agents from the sync Celery worker. All tasks have `max_retries=3` with per-task countdowns.

### Autonomous Runner (pipelines/autonomous_runner.py)

Wraps `run_vibiz()` with goal-oriented retry: if any step raises or the graph returns partial/errors, retries full pipeline up to 3 times with 2/8/30s backoff. Writes live state to the `jobs` Postgres row after every node. Exhausted retries persist `status="failed"` and error details.

### Auth

JWT Bearer tokens. `auth/deps.py::get_current_user` decodes the token payload; tokens contain user identity only, not trusted plan state. `get_current_user_record` loads the DB user, and `get_current_workspace` loads the authenticated workspace. Plan gating must use DB workspace state via `require_plan(min_plan)`. Plans ordered: `starter < pro < agency`.

Registration always creates a `starter` workspace with trialing status. Paid plans are activated only through verified Stripe webhook state.

### Database

Async SQLAlchemy + asyncpg in production. Session factory in `db/session.py`; `DATABASE_URL` normalizes `postgres://` / `postgresql://` into asyncpg-compatible URLs for Neon and similar hosts. Tests use async SQLite through the shared SQLAlchemy models, so keep model types database-portable. All routes use `Depends(get_db)` for `AsyncSession`. Alembic manages migrations; prefer autogenerate, then review the migration carefully. Key models:
- `Job` — every `POST /generate/` run, persisted with live step state
- `User` + `Workspace` — one workspace per user, plan-gated credits and Stripe subscription state
- `Lead` — captured leads with ICP score and UTM attribution
- `BrandKit` / `Campaign` / `ScheduledPost` — pipeline outputs
- `Client` / `GrowthAgent` / `GrowthAsset` / `AnalyticsSignal` / `DailyReport` — AI Growth OS MVP entities

### Observability

`core/observability.py` initializes PostHog and Sentry at startup (called from `api/main.py`). Both are no-ops when env vars are absent — safe to omit in dev. PostHog org: BuiltAI (`019d2d81-eb97-0000-4bb3-0d3fad5a5540`). Optional env vars: `POSTHOG_API_KEY`, `POSTHOG_HOST`, `SENTRY_DSN`.

### Agent Config (`config/agents.yaml`)

Per-agent model, `max_iterations`, `temperature`, and source/platform lists. Orchestrator uses `claude-opus-4-7`; specialist agents use `claude-sonnet-4-6`. `BaseAgent` does not read this file automatically — agents currently hard-code their provider (Gemini default). This file is the intended source of truth for tuning.

### Frontend

Vite + React + React Router v7. No state management library — local `useState` + context only. `AuthContext.jsx` stores JWT/user in localStorage and can refresh `/auth/me` after Stripe checkout. `api.js` is an axios instance with JWT interceptor + 401 → `/login` redirect. In production, Cloudflare Pages should set `VITE_API_BASE_URL` to the Render API origin; local dev uses the Vite `/api` proxy. All pages use inline styles (no Tailwind classes at component level — Tailwind v4 via `@import "tailwindcss"` in `index.css`).

Primary dashboard tabs are rendered inside `frontend/src/pages/Dashboard.jsx`: Overview, Business Intel, SEO/AEO/GEO, VSO, Ads & Social, Analytics, Reports.

Protected routes: wrap in `<PrivateRoute>` → redirects to `/login` if no user. Public-only routes (login/register): wrap in `<PublicOnly>` → redirects to `/dashboard` if already authed.

---

## Key Conventions

**Agent outputs** — always return `AgentOutput`. Status must be one of: `success`, `partial`, `failed`, `needs_human`. The vibiz flow checks `result.status == "failed"` to route to error state.

**Route pattern** — protected routes should derive tenant access from the authenticated workspace:
```python
async def endpoint(
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
```

**Tenancy** — never trust client-supplied `owner_email` or `workspace_id` on authenticated endpoints. Use the DB user/workspace from dependencies. Job status, generated landing pages, and lead listing must enforce workspace ownership.

**Growth OS artifacts** — `POST /api/clients/{id}/generate-growth-plan` should keep generated output local and inspectable. Firecrawl, analytics ingestion, and n8n dispatch are integrated but must fail gracefully when local services or credentials are unavailable.

**Billing** — users cannot self-select paid plans at registration. Stripe checkout must include workspace/user/plan metadata, and verified webhooks update `Workspace.plan`, `credits_remaining`, `subscription_status`, `stripe_customer_id`, `stripe_subscription_id`, and `stripe_price_id`.

**Migrations** — after changing any model, run `make migrate-gen msg="description"` then review and apply with `make migrate`. The `alembic/env.py` imports all models for autogenerate to work — add new models there if created.

**Env vars** — `GOOGLE_API_KEY` is required for agents to run. `JWT_SECRET` must be set to a real secret (`openssl rand -hex 32`) in prod. For near-zero launch, use Neon for `DATABASE_URL` and Upstash for `REDIS_URL`. The app normalizes standard Neon `postgresql://` URLs automatically. Use open-source Firecrawl via `make firecrawl-up` with `FIRECRAWL_API_URL=http://localhost:3002` and `FIRECRAWL_API_KEY=fc-local-key`; hosted Firecrawl can use its real API key later. `N8N_WEBHOOK_URL` enables outbound scheduled-action dispatch. Optional: `POSTHOG_API_KEY`, `SENTRY_DSN`, GA4/GSC/GBP/ad account IDs.

**Rate limiting** — `POST /api/v1/generate/` is capped at 10/hour via slowapi. The limiter is on `app.state.limiter` — pass `request: Request` as first arg to rate-limited endpoints.

---

## Deploy

**Near-zero launch stack:** Cloudflare Pages (frontend) + Render free web service (API only) + Neon free Postgres + Upstash free Redis.

```bash
# Backend → Render free web service
# Connect GitHub → Render reads render.yaml
# Set DATABASE_URL from Neon and REDIS_URL from Upstash
# Do not provision Render Postgres, Render Redis, or a Render worker for near-zero launch

# Frontend → Cloudflare Pages
# Build command: npm run build
# Build output directory: dist
# Set VITE_API_BASE_URL to the Render API URL in Cloudflare Pages settings
cd frontend && npm run build
```

`render.yaml` intentionally does not provision Render Postgres, Redis, or a worker to keep launch cost near zero.

Required production env:
- Render API: `APP_ENV=production`, `DATABASE_URL`, `REDIS_URL`, `GOOGLE_API_KEY`, `JWT_SECRET`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_STARTER`, `STRIPE_PRICE_PRO`, `STRIPE_PRICE_AGENCY`, `FRONTEND_BASE_URL`, `ALLOWED_ORIGINS`
- Optional integrations: `FIRECRAWL_API_URL`, `FIRECRAWL_API_KEY`, `N8N_WEBHOOK_URL`, GA4/GSC/GBP/ad platform IDs
- Cloudflare Pages: `VITE_API_BASE_URL`

Health checks:
- `/health/live` is liveness and is used by Render.
- `/health` and `/health/ready` check DB + Redis readiness.

Future architecture target after MVP validation: LangGraph for agents, MCP for tools, Firecrawl + Playwright for crawling, Qdrant + Postgres for memory/system of record, LlamaIndex for RAG, Langfuse for observability, n8n for schedules/webhooks/notifications, BigQuery for analytics, Vertex AI Gemini for model execution, and GCP Cloud Run/Cloud SQL/Redis/Cloud Storage/Pub/Sub/Secret Manager for deployment.

---

## Owner

Pavan Harati (pavan.harati@gmail.com) · PostHog org: BuiltAI (id: 019d2d81-eb97-0000-4bb3-0d3fad5a5540)
