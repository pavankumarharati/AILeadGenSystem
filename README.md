# AILeadGenSystem

**No leads = No business. Solved.**

Full-stack AI agent platform. Give it a URL or description → brand kit, landing page, ad campaigns, organic post schedule, and lead capture — in one API call. No agency. No code.

---

## What it does

```
POST /api/v1/generate/
  └─ BrandExtractorAgent    → scrapes URL, builds brand kit
  └─ CreativeGeneratorAgent → A/B social posts + ad copy + UGC briefs
  └─ LandingPageBuilderAgent→ full AI-generated HTML landing page + Stripe
  └─ CampaignLauncherAgent  → campaign configs for Meta/Google/LinkedIn/TikTok
  └─ PostSchedulerAgent     → best-time organic post calendar
```

Powered by **Gemini 2.5 Flash**. State machine via **LangGraph**.

---

## Quick start (beta)

```bash
# 1. Clone + install
git clone https://github.com/your-org/AILeadGenSystem.git
cd AILeadGenSystem
uv sync

# 2. Configure
cp .env.example .env
# Set GOOGLE_API_KEY (from aistudio.google.com)
# Set JWT_SECRET (openssl rand -hex 32)

# 3. Launch
make infra-up      # Postgres + Redis
make migrate       # run DB migrations
make start         # API on :8000
```

Swagger docs: http://localhost:8000/docs

---

## Beta flow

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"you@example.com","password":"yourpass","plan":"pro"}'

# Login → get token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"you@example.com","password":"yourpass"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Fire Vibiz flow
curl -X POST http://localhost:8000/api/v1/generate/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://yourbusiness.com",
    "budget_usd": 500,
    "platforms": ["meta","google","linkedin","tiktok"],
    "owner_email": "you@example.com"
  }'

# Poll status
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/generate/status/{job_id}
```

---

## Pricing

| Plan | Price | Credits | Platforms |
|------|-------|---------|-----------|
| Starter | $99/mo | 50 campaigns | 5 |
| Pro | $249/mo | 250 campaigns | All 10 |
| Agency | $499/mo | 500 campaigns | All 10 + white-label |

```bash
# See all plans
curl http://localhost:8000/api/v1/stripe/plans

# Upgrade
curl -X POST http://localhost:8000/api/v1/stripe/checkout/pro \
  -H "Authorization: Bearer $TOKEN"
```

---

## Architecture

```
agents/               # All AI agents (Gemini 2.5 Flash)
  brand_extractor.py  # URL → brand kit
  creative_generator.py
  landing_page_builder.py
  campaign_launcher.py
  post_scheduler.py
  lead_hunter.py
pipelines/
  vibiz_flow.py       # LangGraph state machine
api/
  main.py             # FastAPI + rate limiting + auth
  routes/             # All endpoints
auth/                 # JWT + plan gating
integrations/
  stripe/             # Payments
  meta_ads.py
  google_ads.py
  tiktok_ads.py
models/               # SQLAlchemy (Postgres)
core/
  observability.py    # PostHog + Sentry
```

---

## Keys needed

| Key | Where | Required |
|-----|-------|----------|
| `GOOGLE_API_KEY` | aistudio.google.com | YES — AI brain |
| `JWT_SECRET` | `openssl rand -hex 32` | YES — auth |
| `FIRECRAWL_API_KEY` | firecrawl.dev | for URL scraping |
| `STRIPE_SECRET_KEY` | stripe.com/dashboard | for payments |
| `POSTHOG_API_KEY` | posthog.com | analytics |
| `SENTRY_DSN` | sentry.io | error tracking |

---

## Run tests

```bash
make test
# or
GOOGLE_API_KEY=... JWT_SECRET=... .venv/bin/pytest tests/ -v
```

---

## vs Vibiz.ai

| | Vibiz.ai | This |
|--|---------|------|
| Price | $24-64/mo SaaS | Self-hosted, free |
| AI | Claude | Gemini 2.5 Flash |
| Platforms | 5 | 10 |
| Lead scraping | No | Yes (Firecrawl) |
| CRM | No | Built-in |
| Open source | No | Yes |

---

Built by Pavan Harati · pavan.harati@gmail.com
