"""
Core Vibiz-style endpoint: one call → full marketing stack live.
POST /api/v1/generate  — autonomous, goal-oriented, persists to Postgres.
"""
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid

from slowapi import Limiter
from slowapi.util import get_remote_address
from auth.deps import get_current_user
from db.session import get_db, AsyncSessionLocal
from models.job import Job

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/api/v1/generate", tags=["generate"])


class GenerateRequest(BaseModel):
    url: Optional[str] = None
    description: Optional[str] = None
    budget_usd: float = 500
    platforms: list[str] = ["meta", "google", "linkedin", "tiktok"]
    owner_email: Optional[str] = None
    workspace_id: Optional[str] = None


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
    db: AsyncSession = Depends(get_db),
):
    if not req.url and not req.description:
        raise HTTPException(400, "Provide url or description")

    owner_email = req.owner_email or user["email"]

    job = Job(
        owner_email=owner_email,
        workspace_id=req.workspace_id or "",
        status="running",
        current_step="brand_extract",
        url=req.url or "",
        description=req.description or "",
        budget_usd=req.budget_usd,
        platforms=req.platforms,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    job_id = str(job.id)

    background_tasks.add_task(_run_autonomous, job_id, req, owner_email)

    return GenerateResponse(
        job_id=job_id,
        status="running",
        message=f"Autonomous pipeline started. Poll /api/v1/generate/status/{job_id}",
    )


@router.get("/status/{job_id}")
async def get_status(job_id: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Job).where(Job.id == uuid.UUID(job_id)))
        job = result.scalar_one_or_none()
    except Exception:
        raise HTTPException(404, "Invalid job ID")
    if not job:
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
        "created_at": job.created_at.isoformat() if job.created_at else None,
    }


@router.get("/status/{job_id}/landing-page")
async def get_landing_page(job_id: str, db: AsyncSession = Depends(get_db)):
    from fastapi.responses import HTMLResponse
    try:
        result = await db.execute(select(Job).where(Job.id == uuid.UUID(job_id)))
        job = result.scalar_one_or_none()
    except Exception:
        raise HTTPException(404, "Invalid job ID")
    if not job:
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
             "completed_steps": j.completed_steps or [], "created_at": j.created_at.isoformat()} for j in jobs]


async def _run_autonomous(job_id: str, req: GenerateRequest, owner_email: str):
    from pipelines.autonomous_runner import run_autonomous
    await run_autonomous(
        job_id=job_id,
        url=req.url or "",
        description=req.description or "",
        budget_usd=req.budget_usd,
        platforms=req.platforms,
        owner_email=owner_email,
        workspace_id=req.workspace_id or "",
        db_session_factory=AsyncSessionLocal,
    )
