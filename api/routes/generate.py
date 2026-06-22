"""
Core Vibiz-style endpoint: one call → full marketing stack live.
POST /api/v1/generate  — autonomous, goal-oriented, persists to Postgres.
"""
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, Depends
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
import os

from slowapi import Limiter
from slowapi.util import get_remote_address
from auth.deps import get_current_user, get_current_workspace
from db.session import get_db, AsyncSessionLocal
from models.job import Job
from models.workspace import Workspace

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/api/v1/generate", tags=["generate"])
SUPPORTED_PLATFORMS = {"meta", "google", "linkedin", "tiktok", "instagram", "twitter", "pinterest", "reddit", "youtube"}


class GenerateRequest(BaseModel):
    url: Optional[str] = None
    description: Optional[str] = None
    budget_usd: float = Field(default=500, ge=100, le=100000)
    platforms: list[str] = ["meta", "google", "linkedin", "tiktok"]

    @field_validator("platforms")
    @classmethod
    def validate_platforms(cls, platforms: list[str]) -> list[str]:
        cleaned = []
        for platform in platforms or []:
            p = platform.lower().strip()
            if p not in SUPPORTED_PLATFORMS:
                raise ValueError(f"Unsupported platform: {platform}")
            if p not in cleaned:
                cleaned.append(p)
        return cleaned or ["meta", "google"]


class GenerateResponse(BaseModel):
    job_id: str
    status: str
    message: str


@router.post("/", response_model=GenerateResponse)
@limiter.limit("10/hour")
async def generate(
    request: Request,
    req: GenerateRequest,
    background_tasks: BackgroundTasks,
    user: dict = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    if not (req.url and req.url.strip()) and not (req.description and req.description.strip()):
        raise HTTPException(400, "Provide url or description")

    credits_remaining = int(workspace.credits_remaining or 0)
    if credits_remaining <= 0:
        raise HTTPException(402, "No campaign credits remaining. Upgrade your plan.")
    workspace.credits_remaining = str(credits_remaining - 1)

    job = Job(
        owner_email=user["email"],
        workspace_id=str(workspace.id),
        status="running",
        current_step="brand_extract",
        url=(req.url or "").strip(),
        description=(req.description or "").strip(),
        budget_usd=req.budget_usd,
        platforms=req.platforms,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    job_id = str(job.id)

    if os.environ.get("DISABLE_BACKGROUND_JOBS") == "1":
        await _mark_job_queued(job_id)
    else:
        background_tasks.add_task(_run_autonomous, job_id, req, user["email"], str(workspace.id))

    return GenerateResponse(
        job_id=job_id,
        status="running",
        message=f"Autonomous pipeline started. Poll /api/v1/generate/status/{job_id}",
    )


@router.get("/status/{job_id}")
async def get_status(
    job_id: str,
    user: dict = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await db.execute(select(Job).where(Job.id == uuid.UUID(job_id)))
        job = result.scalar_one_or_none()
    except Exception:
        raise HTTPException(404, "Invalid job ID")
    if not job:
        raise HTTPException(404, "Job not found")
    if job.owner_email != user["email"] or job.workspace_id != str(workspace.id):
        raise HTTPException(404, "Job not found")
    return {
        "job_id": str(job.id),
        "status": job.status,
        "current_step": job.current_step,
        "completed_steps": job.completed_steps or [],
        "retry_count": job.retry_count,
        "errors": job.errors or [],
        "brand_kit": job.brand_kit,
        "creatives": job.creatives,
        "landing_page": job.landing_page,
        "campaigns": job.campaigns,
        "schedule": job.schedule,
        "budget_usd": job.budget_usd,
        "platforms": job.platforms or [],
        "created_at": job.created_at.isoformat() if job.created_at else None,
    }


@router.get("/status/{job_id}/landing-page")
async def get_landing_page(
    job_id: str,
    user: dict = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    from fastapi.responses import HTMLResponse
    try:
        result = await db.execute(select(Job).where(Job.id == uuid.UUID(job_id)))
        job = result.scalar_one_or_none()
    except Exception:
        raise HTTPException(404, "Invalid job ID")
    if not job:
        raise HTTPException(404, "Job not found")
    if job.owner_email != user["email"] or job.workspace_id != str(workspace.id):
        raise HTTPException(404, "Job not found")
    html = (job.landing_page or {}).get("html", "<html><body><h1>Landing page not yet generated</h1></body></html>")
    return HTMLResponse(content=html)


@router.get("/list")
async def list_jobs(user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Job).where(Job.owner_email == user["email"]).order_by(Job.created_at.desc()).limit(20)
    )
    jobs = result.scalars().all()
    return [{"job_id": str(j.id), "status": j.status, "current_step": j.current_step,
             "completed_steps": j.completed_steps or [], "created_at": j.created_at.isoformat(),
             "campaigns": j.campaigns or {}, "brand_kit": j.brand_kit or {}, "budget_usd": j.budget_usd,
             "platforms": j.platforms or []} for j in jobs]


async def _run_autonomous(job_id: str, req: GenerateRequest, owner_email: str, workspace_id: str):
    from pipelines.autonomous_runner import run_autonomous
    try:
        await run_autonomous(
            job_id=job_id,
            url=req.url or "",
            description=req.description or "",
            budget_usd=req.budget_usd,
            platforms=req.platforms,
            owner_email=owner_email,
            workspace_id=workspace_id,
            db_session_factory=AsyncSessionLocal,
        )
    except Exception as exc:
        from pipelines.autonomous_runner import _update_job
        await _update_job(AsyncSessionLocal, job_id, {
            "status": "failed",
            "current_step": "failed",
            "errors": [str(exc)],
        })


async def _mark_job_queued(job_id: str):
    from pipelines.autonomous_runner import _update_job
    await _update_job(AsyncSessionLocal, job_id, {"status": "queued", "current_step": "queued"})
