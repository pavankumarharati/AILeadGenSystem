import os
from dotenv import load_dotenv
load_dotenv()  # load .env before anything else reads os.environ

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from api.routes.generate import router as generate_router
from api.routes.workspace import router as workspace_router
from api.routes.brand import router as brand_router
from api.routes.campaigns import router as campaigns_router
from api.routes.leads import router as leads_router
from api.routes.stripe_routes import router as stripe_router
from api.routes.auth import router as auth_router
from api.routes.health import router as health_router
from api.routes.growth_os import router as growth_os_router
from api.routes.outbound import router as outbound_router
from core.observability import init_sentry, init_posthog

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("static/images", exist_ok=True)
    init_sentry()
    init_posthog()
    _validate_env()
    await _recover_orphaned_jobs()
    yield


async def _recover_orphaned_jobs():
    """On startup: find jobs stuck in 'running'/'retrying' state and re-queue them."""
    import asyncio
    from db.session import AsyncSessionLocal
    from sqlalchemy import select, update
    from models.job import Job

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Job).where(Job.status.in_(["running", "retrying"]))
        )
        orphans = result.scalars().all()

    if not orphans:
        return

    print(f"[RECOVERY] Found {len(orphans)} orphaned job(s) — re-queuing...")

    async def _rerun(job: Job):
        from pipelines.autonomous_runner import run_autonomous
        from pydantic import BaseModel

        class _Req(BaseModel):
            url: str = ""
            description: str = ""
            budget_usd: float = 500
            platforms: list = []
            owner_email: str = ""
            workspace_id: str = ""

        try:
            await run_autonomous(
                job_id=str(job.id),
                url=job.url or "",
                description=job.description or "",
                budget_usd=job.budget_usd or 500,
                platforms=job.platforms or ["meta", "google"],
                owner_email=job.owner_email or "",
                workspace_id=job.workspace_id or "",
                db_session_factory=AsyncSessionLocal,
            )
        except Exception as e:
            print(f"[RECOVERY] job {job.id} failed: {e}")

    import asyncio
    for job in orphans:
        print(f"[RECOVERY] Re-queuing job {job.id} (was: {job.status}, step: {job.current_step})")
        asyncio.create_task(_rerun(job))


def _validate_env():
    warnings = []
    errors = []
    is_prod = os.environ.get("APP_ENV", "development").lower() == "production"
    if not os.environ.get("GOOGLE_API_KEY"):
        (errors if is_prod else warnings).append("GOOGLE_API_KEY missing — AI agents disabled")
    if not os.environ.get("JWT_SECRET") or os.environ.get("JWT_SECRET") == "change-me-in-prod-use-openssl-rand-hex-32":
        (errors if is_prod else warnings).append("JWT_SECRET using default — set a real secret before prod")
    if is_prod and not os.environ.get("DATABASE_URL"):
        errors.append("DATABASE_URL missing")
    if is_prod and not os.environ.get("REDIS_URL"):
        errors.append("REDIS_URL missing")
    if not os.environ.get("STRIPE_SECRET_KEY"):
        (errors if is_prod else warnings).append("STRIPE_SECRET_KEY missing — payments disabled")
    if is_prod and not os.environ.get("STRIPE_WEBHOOK_SECRET"):
        errors.append("STRIPE_WEBHOOK_SECRET missing")
    if is_prod:
        for key in ("STRIPE_PRICE_STARTER", "STRIPE_PRICE_PRO", "STRIPE_PRICE_AGENCY"):
            if not os.environ.get(key):
                errors.append(f"{key} missing")
        if os.environ.get("ALLOWED_ORIGINS", "*") == "*":
            errors.append("ALLOWED_ORIGINS cannot be '*' in production")
    for w in warnings:
        print(f"[WARN] {w}")
    if errors:
        raise RuntimeError("Unsafe production configuration: " + "; ".join(errors))


ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "*").split(",")

app = FastAPI(
    title="AI Growth OS",
    description="Operator MVP for local SEO, AEO, GEO, VSO, ads, social, analytics, and daily growth recommendations",
    version="0.4.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(generate_router)
app.include_router(workspace_router)
app.include_router(brand_router)
app.include_router(campaigns_router)
app.include_router(leads_router)
app.include_router(stripe_router)
app.include_router(growth_os_router)
app.include_router(outbound_router)


@app.get("/")
async def root():
    return {
        "name": "AI Growth OS",
        "tagline": "One client URL to a structured growth operating workspace.",
        "version": "0.4.0",
        "auth": {
            "register": "POST /api/v1/auth/register",
            "login": "POST /api/v1/auth/login",
            "me": "GET /api/v1/auth/me",
        },
        "endpoints": {
            "growth_dashboard": "GET /api/dashboard",
            "create_client": "POST /api/clients",
            "generate_growth_plan": "POST /api/clients/{id}/generate-growth-plan",
            "ingest_growth_analytics": "POST /api/clients/{id}/analytics",
            "dispatch_scheduled_action": "POST /api/clients/{id}/scheduled-actions/{action_id}/dispatch",
            "growth_integration_webhook": "POST /api/clients/{id}/integrations/webhook",
            "outbound_dashboard": "GET /api/outbound",
            "create_prospect": "POST /api/outbound/prospects",
            "import_prospects": "POST /api/outbound/prospects/import",
            "generate_audit": "POST /api/outbound/prospects/{id}/audit",
            "generate_outreach_draft": "POST /api/outbound/prospects/{id}/outreach-draft",
            "generate_everything": "POST /api/v1/generate/",
            "extract_brand": "POST /api/v1/brand/extract",
            "build_landing_page": "POST /api/v1/brand/landing-page",
            "launch_campaigns": "POST /api/v1/campaigns/launch",
            "schedule_posts": "POST /api/v1/campaigns/schedule-posts",
            "capture_lead": "POST /api/v1/leads/capture",
            "hunt_leads": "POST /api/v1/leads/hunt",
            "stripe_checkout": "POST /api/v1/stripe/checkout",
            "docs": "/docs",
        },
    }
