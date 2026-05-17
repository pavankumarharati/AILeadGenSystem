import logging
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from auth.deps import get_current_user
from db.session import get_db
from models.lead import Lead
from services.lead_notifications import notify_lead_captured

router = APIRouter(prefix="/api/v1/leads", tags=["leads"])
logger = logging.getLogger(__name__)


class LeadCapture(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    company: Optional[str] = None
    source: str = "landing_page"
    workspace_id: Optional[str] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None


@router.post("/capture")
async def capture_lead(
    lead: LeadCapture,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Public — called from landing page forms.
    Writes to DB (best-effort), fires email + Google Sheets in background.
    """
    lead_id = None
    try:
        record = Lead(
            name=lead.name,
            email=lead.email,
            phone=lead.phone,
            company=lead.company,
            source=lead.source,
            workspace_id=lead.workspace_id,
            utm_source=lead.utm_source,
            utm_medium=lead.utm_medium,
            utm_campaign=lead.utm_campaign,
            status="new",
            score=50.0,
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
        lead_id = str(record.id)
    except Exception as exc:
        logger.warning("Lead DB write failed (still notifying): %s", exc)
        await db.rollback()

    background_tasks.add_task(notify_lead_captured, lead.model_dump())
    return {"id": lead_id, "status": "captured"}


@router.get("/")
async def list_leads(
    workspace_id: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = select(Lead).order_by(Lead.created_at.desc()).limit(limit)
    if workspace_id:
        q = q.where(Lead.workspace_id == workspace_id)
    if status:
        q = q.where(Lead.status == status)
    result = await db.execute(q)
    leads = result.scalars().all()
    return [
        {
            "id": str(l.id),
            "name": l.name,
            "email": l.email,
            "phone": l.phone,
            "company": l.company,
            "source": l.source,
            "status": l.status,
            "score": l.score,
            "utm_source": l.utm_source,
            "utm_campaign": l.utm_campaign,
            "created_at": l.created_at.isoformat() if l.created_at else None,
        }
        for l in leads
    ]


@router.post("/hunt")
async def hunt_leads(
    task: dict,
    user: dict = Depends(get_current_user),
):
    from agents.lead_hunter import LeadHunterAgent
    agent = LeadHunterAgent()
    result = await agent.run(task)
    return result.model_dump()
