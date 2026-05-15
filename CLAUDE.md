# AILeadGenSystem — One-Stop AI Marketing & Lead Generation Platform

## Mission
**No leads = No business.** This system solves that. Full-stack AI-agentic orchestration for digital marketing, organic + paid lead generation, and social media growth — for any business vertical.

---

## Core Philosophy
- Every workflow is **AI-agentic**: orchestrate, execute, optimize autonomously
- **Multi-platform by default**: top 10 social platforms, no silos
- **Leads first**: every feature traces back to pipeline growth
- Organic growth + paid campaigns treated as one unified funnel

---

## Platform Integrations (Top 10 Social Media)

| # | Platform     | Use Cases                                      |
|---|--------------|------------------------------------------------|
| 1 | LinkedIn     | B2B leads, outreach, thought leadership posts  |
| 2 | Instagram    | Visual content, DM funnels, Reels growth       |
| 3 | Facebook     | Paid ads, groups, Messenger automation         |
| 4 | TikTok       | Short-form viral content, organic reach        |
| 5 | YouTube      | Long-form content, SEO, lead magnets           |
| 6 | X (Twitter)  | Real-time engagement, thread marketing         |
| 7 | Pinterest    | Visual SEO, product discovery funnels          |
| 8 | Reddit       | Community-led growth, niche targeting          |
| 9 | WhatsApp     | Direct outreach, broadcast lists, CRM sync     |
| 10| Snapchat     | Story ads, Gen-Z targeting, local businesses   |

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   AI Orchestration Layer                     │
│         (Multi-agent: planner → executor → evaluator)       │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  Lead Engine │  │ Content Engine   │  │  Analytics Engine│
│  (Organic +  │  │ (AI-generated    │  │  (Attribution +  │
│   Paid)      │  │  per platform)   │  │   ROI tracking)  │
└──────────────┘  └──────────────────┘  └──────────────────┘
        │                  │                  │
        └──────────────────┴──────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  CRM / Data  │  │  Platform APIs   │  │  Notification &  │
│  Layer       │  │  (10 platforms)  │  │  Alerts          │
└──────────────┘  └──────────────────┘  └──────────────────┘
```

---

## Agent Roles

### 1. Orchestrator Agent
- Master planner: receives business goal → breaks into sub-tasks
- Routes to specialist agents
- Evaluates results, loops for improvement
- Model: Claude claude-sonnet-4-6 (primary), Claude claude-opus-4-7 (complex reasoning)

### 2. Lead Hunter Agent
- Scrapes + qualifies leads (LinkedIn Sales Nav, Apollo.io, organic search)
- Enrichment via Vibe Prospecting MCP
- Scores leads, writes to CRM

### 3. Content Creator Agent
- Platform-native content: caption styles, hashtags, formats per platform
- A/B variant generation
- Schedule optimization (best-time-to-post logic)
- Image/video brief generation → Higgsfield/Canva/Gamma MCPs

### 4. Paid Ads Agent
- Meta Ads, Google Ads, LinkedIn Ads, TikTok Ads campaign creation
- Budget pacing, audience targeting, creative rotation
- ROAS optimization loop

### 5. Outreach Agent
- Personalized cold DMs/emails at scale
- Follow-up sequences (multi-touch)
- Reply handling with AI + human escalation

### 6. Analytics Agent
- UTM tracking, attribution modeling
- Weekly performance reports (auto-generated)
- Anomaly detection: drop in reach/leads triggers alert

### 7. SEO/Organic Agent
- Keyword research (Ahrefs MCP)
- Blog/article drafting for SEO
- YouTube SEO optimization
- Reddit/Quora community engagement

---

## Lead Types

### Organic Leads
- SEO content funnels
- Social media DM automation
- Community building (Reddit, LinkedIn groups, Discord)
- YouTube/TikTok organic + CTA funnels
- Referral programs

### Paid Leads
- Meta (Facebook + Instagram) Ads
- Google Search + Display Ads
- LinkedIn Sponsored Content + InMail
- TikTok Ads
- YouTube Pre-roll
- Retargeting across all platforms

---

## Tech Stack

| Layer            | Technology                          |
|------------------|-------------------------------------|
| AI Orchestration | Claude API (Anthropic), multi-agent |
| Backend          | Python 3.11+, FastAPI               |
| Database         | PostgreSQL (leads), Redis (queue)   |
| Queue/Tasks      | Celery + Redis                      |
| CRM              | Supabase / Airtable / HubSpot       |
| Analytics        | PostHog (BuiltAI org, proj: 358435) |
| Content AI       | Claude + Higgsfield + Canva MCP     |
| SEO Intel        | Ahrefs MCP                          |
| Prospecting      | Vibe Prospecting MCP                |
| Email            | Gmail MCP + SendGrid                |
| Scheduling       | n8n / Celery Beat                   |
| Hosting          | Vercel (frontend), Docker (backend) |
| Monitoring       | PostHog + Sentry MCP                |

---

## Directory Structure (planned)

```
AILeadGenSystem/
├── agents/
│   ├── orchestrator.py       # Master agent
│   ├── lead_hunter.py
│   ├── content_creator.py
│   ├── paid_ads.py
│   ├── outreach.py
│   ├── analytics.py
│   └── seo_organic.py
├── integrations/
│   ├── linkedin/
│   ├── instagram/
│   ├── facebook/
│   ├── tiktok/
│   ├── youtube/
│   ├── twitter/
│   ├── pinterest/
│   ├── reddit/
│   ├── whatsapp/
│   └── snapchat/
├── pipelines/
│   ├── organic_funnel.py
│   ├── paid_funnel.py
│   └── nurture_sequence.py
├── crm/
│   ├── lead_model.py
│   ├── scoring.py
│   └── sync.py
├── analytics/
│   ├── attribution.py
│   ├── reports.py
│   └── alerts.py
├── api/
│   ├── main.py               # FastAPI entrypoint
│   └── routes/
├── frontend/                 # Dashboard UI
├── config/
│   ├── platforms.yaml        # API keys + platform configs
│   └── agents.yaml           # Agent behavior configs
├── tests/
├── docker-compose.yml
├── .env.example
└── CLAUDE.md                 # This file
```

---

## Key Metrics to Track

| Metric                    | Target            |
|---------------------------|-------------------|
| Leads generated / week    | Business-specific |
| Cost per lead (CPL)       | Minimize          |
| Lead-to-customer rate     | Maximize          |
| Content reach / platform  | Platform-specific |
| Outreach reply rate       | > 15%             |
| Ad ROAS                   | > 3x              |
| Organic traffic growth    | > 20% MoM         |

---

## MCP Servers Available
- `mcp__claude_ai_Ahrefs` — SEO, keyword research, backlinks
- `mcp__claude_ai_Vibe_Prospecting` — lead enrichment + prospecting
- `mcp__claude_ai_Gmail` — email outreach + draft management
- `mcp__claude_ai_Google_Calendar` — scheduling outreach cadences
- `mcp__claude_ai_Google_Drive` — asset + report storage
- `mcp__claude_ai_Canva` — creative asset generation
- `mcp__claude_ai_Higgsfield` — AI video/image for social content
- `mcp__claude_ai_Gamma` — presentation + pitch deck generation
- `mcp__claude_ai_PostHog` — analytics + funnel tracking (org: BuiltAI)
- `mcp__claude_ai_Sentry` — error tracking
- `mcp__claude_ai_Vercel` — frontend deploy
- `mcp__perplexity` — real-time market + competitor research
- `mcp__playwright` — browser automation for scraping + testing

---

## Development Rules
- All agents use Claude API with **prompt caching** enabled (cost optimization)
- Every agent returns structured JSON: `{status, output, next_action, confidence}`
- Agentic loops cap at **10 iterations** max per task to prevent runaway
- All PII (lead data) encrypted at rest — NEVER log raw contact data
- Platform API rate limits handled via exponential backoff + queue
- Secrets in `.env` only — never hardcoded
- PostHog tracks every agent action as a custom event for observability
- Use `claude-sonnet-4-6` for speed, `claude-opus-4-7` for complex strategy tasks

---

## Vibiz-Style Flow (implemented)

Inspired by vibiz.ai — end-to-end business launch in minutes.

### Flow: URL/description → LIVE in one API call

```
POST /api/v1/generate/
  └─ BrandExtractorAgent      → scrapes URL via Firecrawl, builds brand kit JSON
  └─ CreativeGeneratorAgent   → social posts (A/B), ad creatives, UGC video briefs
  └─ LandingPageBuilderAgent  → full HTML landing page + Stripe checkout, no templates
  └─ CampaignLauncherAgent    → campaign configs for Meta/Google/LinkedIn/TikTok
  └─ PostSchedulerAgent       → optimal-time organic post schedule
```

### Key agents added (Vibiz layer)
| Agent | File | Purpose |
|-------|------|---------|
| BrandExtractorAgent | `agents/brand_extractor.py` | URL → full brand kit JSON |
| CreativeGeneratorAgent | `agents/creative_generator.py` | On-brand posts + ad copy + UGC briefs |
| LandingPageBuilderAgent | `agents/landing_page_builder.py` | AI-generated HTML + Stripe |
| CampaignLauncherAgent | `agents/campaign_launcher.py` | Multi-platform ad campaign configs |
| PostSchedulerAgent | `agents/post_scheduler.py` | Best-time organic scheduling |

### LangGraph flow
- File: `pipelines/vibiz_flow.py`
- Entry: `run_vibiz(url, description, budget_usd, platforms, owner_email)`
- State machine with error routing at each step

### API Endpoints (v0.2.0)
| Method | Path | What |
|--------|------|------|
| POST | `/api/v1/generate/` | **Main endpoint** — full Vibiz flow async |
| GET | `/api/v1/generate/status/{job_id}` | Poll job result |
| POST | `/api/v1/brand/extract` | Brand kit only |
| POST | `/api/v1/brand/creatives` | Creatives from brand kit |
| POST | `/api/v1/brand/landing-page` | Landing page from brand kit |
| POST | `/api/v1/campaigns/launch` | Launch campaigns |
| POST | `/api/v1/campaigns/schedule-posts` | Schedule organic posts |
| POST | `/api/v1/leads/capture` | Lead form capture |
| POST | `/api/v1/leads/hunt` | AI lead scraping |
| POST | `/api/v1/stripe/checkout` | Create Stripe checkout session |
| POST | `/api/v1/stripe/webhook` | Stripe webhook handler |

### Database Models
- `Workspace` — one per business/client, plan-gated credits
- `BrandKit` — extracted brand identity, heart of everything
- `Project` — one campaign run (brand + creatives + campaigns + schedule)
- `Campaign` / `AdSet` / `Creative` — ad hierarchy
- `ScheduledPost` — organic post queue
- `Lead` — captured leads with scoring and attribution

### Stripe integration
- `integrations/stripe/client.py` — checkout sessions, subscriptions
- `integrations/stripe/webhooks.py` — payment events → workspace activation

### Vibiz vs our system
| Vibiz.ai | This system |
|----------|------------|
| Closed SaaS, $24-64/mo | Open source, self-hosted |
| Claude-powered | Claude claude-sonnet-4-6 / claude-opus-4-7 |
| Meta/TikTok/LinkedIn/X/Google | Same + Pinterest/Reddit/WhatsApp/YouTube |
| Stripe checkout | Stripe checkout |
| No lead scraping | Full lead hunter (Firecrawl + ScrapeGraphAI) |
| No CRM | Lead model + scoring |
| No agent dashboard | Paperclip UI |

---

## Owner
- User: Pavan Harati (pavan.harati@gmail.com)
- PostHog Org: BuiltAI (id: 019d2d81-eb97-0000-4bb3-0d3fad5a5540)
- Project start: 2026-05-12
