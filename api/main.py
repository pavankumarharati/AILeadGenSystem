import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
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
from core.observability import init_sentry, init_posthog

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_sentry()
    init_posthog()
    _validate_env()
    yield


def _validate_env():
    warnings = []
    if not os.environ.get("GOOGLE_API_KEY"):
        warnings.append("GOOGLE_API_KEY missing — AI agents disabled")
    if not os.environ.get("JWT_SECRET") or os.environ.get("JWT_SECRET") == "change-me-in-prod-use-openssl-rand-hex-32":
        warnings.append("JWT_SECRET using default — set a real secret before prod")
    if not os.environ.get("STRIPE_SECRET_KEY"):
        warnings.append("STRIPE_SECRET_KEY missing — payments disabled")
    for w in warnings:
        print(f"[WARN] {w}")


ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "*").split(",")

app = FastAPI(
    title="AILeadGenSystem",
    description="AI-agentic one-stop marketing & lead generation — Vibiz-style, open source",
    version="0.3.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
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


app.include_router(auth_router)
app.include_router(generate_router)
app.include_router(workspace_router)
app.include_router(brand_router)
app.include_router(campaigns_router)
app.include_router(leads_router)
app.include_router(stripe_router)


@app.get("/health")
@limiter.limit("60/minute")
async def health(request: Request):
    return {"status": "ok", "version": "0.3.0"}


@app.get("/")
async def root():
    return {
        "name": "AILeadGenSystem",
        "tagline": "No leads = No business. Solved.",
        "version": "0.3.0",
        "auth": {
            "register": "POST /api/v1/auth/register",
            "login": "POST /api/v1/auth/login",
            "me": "GET /api/v1/auth/me",
        },
        "endpoints": {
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
