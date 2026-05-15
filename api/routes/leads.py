from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import uuid

router = APIRouter(prefix="/api/v1/leads", tags=["leads"])

_leads: dict = {}


class LeadCapture(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    source: str = "landing_page"
    workspace_id: Optional[str] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None


@router.post("/capture")
async def capture_lead(lead: LeadCapture):
    lid = str(uuid.uuid4())
    record = {"id": lid, **lead.model_dump(), "status": "new", "score": 50.0}
    _leads[lid] = record
    # TODO: write to DB, trigger enrichment task, notify via PostHog
    return {"id": lid, "status": "captured"}


@router.get("/")
async def list_leads(workspace_id: Optional[str] = None):
    leads = list(_leads.values())
    if workspace_id:
        leads = [l for l in leads if l.get("workspace_id") == workspace_id]
    return leads


@router.post("/hunt")
async def hunt_leads(task: dict):
    from agents.lead_hunter import LeadHunterAgent
    agent = LeadHunterAgent()
    result = await agent.run(task)
    return result.model_dump()
