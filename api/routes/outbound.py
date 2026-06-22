from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.deps import get_current_workspace
from db.session import get_db
from models.outbound import AuditReport, OutreachDraft, Prospect
from models.workspace import Workspace
from services.outbound_audit import (
    audit_file_name,
    build_audit_report,
    build_outreach_draft,
    serialize_audit,
    serialize_draft,
    serialize_prospect,
)
from services.website_crawler import crawl_website, normalize_url

router = APIRouter(prefix="/api/outbound", tags=["outbound-audit"])


class ProspectIn(BaseModel):
    businessName: str = Field(min_length=1, max_length=255)
    websiteUrl: str = Field(min_length=4, max_length=2048)
    industry: str = "local business"
    location: str = ""
    contactName: str = ""
    email: str = ""
    phone: str = ""
    source: str = "manual"
    notes: str = ""


class ProspectImport(BaseModel):
    prospects: list[ProspectIn] = Field(default_factory=list)


class ProspectStatusUpdate(BaseModel):
    status: str = Field(min_length=2, max_length=50)
    notes: str | None = None


@router.get("")
async def outbound_dashboard(
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    prospects = (await db.execute(select(Prospect).where(Prospect.workspace_id == workspace.id).order_by(Prospect.created_at.desc()))).scalars().all()
    prospect_ids = [p.id for p in prospects]
    audits = []
    drafts = []
    if prospect_ids:
        audits = (await db.execute(select(AuditReport).where(AuditReport.prospect_id.in_(prospect_ids)).order_by(AuditReport.created_at.desc()))).scalars().all()
        drafts = (await db.execute(select(OutreachDraft).where(OutreachDraft.prospect_id.in_(prospect_ids)).order_by(OutreachDraft.created_at.desc()))).scalars().all()
    statuses = {}
    for prospect in prospects:
        statuses[prospect.status] = statuses.get(prospect.status, 0) + 1
    return {
        "product": "WebCrew AI Outbound Audit Engine",
        "prospects": [serialize_prospect(p) for p in prospects],
        "audits": [serialize_audit(a) for a in audits],
        "outreachDrafts": [serialize_draft(d) for d in drafts],
        "stats": {
            "prospects": len(prospects),
            "audits": len(audits),
            "drafts": len(drafts),
            "statuses": statuses,
        },
    }


@router.post("/prospects", status_code=201)
async def create_prospect(
    req: ProspectIn,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    prospect = _prospect_from_input(req, workspace)
    db.add(prospect)
    await db.commit()
    await db.refresh(prospect)
    return serialize_prospect(prospect)


@router.post("/prospects/import", status_code=201)
async def import_prospects(
    req: ProspectImport,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    created = []
    for item in req.prospects[:250]:
        prospect = _prospect_from_input(item, workspace)
        db.add(prospect)
        created.append(prospect)
    await db.commit()
    for prospect in created:
        await db.refresh(prospect)
    return {"created": len(created), "prospects": [serialize_prospect(p) for p in created]}


@router.patch("/prospects/{prospect_id}")
async def update_prospect_status(
    prospect_id: str,
    req: ProspectStatusUpdate,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    prospect = await _owned_prospect(prospect_id, workspace, db)
    prospect.status = req.status
    if req.notes is not None:
        prospect.notes = req.notes
    await db.commit()
    return await outbound_dashboard(workspace, db)


@router.post("/prospects/{prospect_id}/audit")
async def generate_audit(
    prospect_id: str,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    prospect = await _owned_prospect(prospect_id, workspace, db)
    website_intel = await crawl_website(prospect.website_url)
    report = build_audit_report(prospect, website_intel)
    prospect.score = report["score"]
    prospect.status = "audited"

    base = Path(os.environ.get("GENERATED_ROOT", "generated")) / "audits"
    base.mkdir(parents=True, exist_ok=True)
    file_path = base / audit_file_name(prospect)
    file_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    audit = AuditReport(
        prospect_id=prospect.id,
        title=report["headline"],
        content=report,
        file_path=str(file_path),
    )
    db.add(audit)
    await db.commit()
    return await outbound_dashboard(workspace, db)


@router.post("/prospects/{prospect_id}/outreach-draft")
async def generate_outreach_draft(
    prospect_id: str,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    prospect = await _owned_prospect(prospect_id, workspace, db)
    audit = (await db.execute(select(AuditReport).where(AuditReport.prospect_id == prospect.id).order_by(AuditReport.created_at.desc()))).scalars().first()
    draft_payload = build_outreach_draft(prospect, audit)
    draft = OutreachDraft(prospect_id=prospect.id, **draft_payload)
    prospect.status = "drafted"
    db.add(draft)
    await db.commit()
    return await outbound_dashboard(workspace, db)


def _prospect_from_input(req: ProspectIn, workspace: Workspace) -> Prospect:
    try:
        website_url = normalize_url(req.websiteUrl)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return Prospect(
        workspace_id=workspace.id,
        business_name=req.businessName,
        website_url=website_url,
        industry=req.industry,
        location=req.location,
        contact_name=req.contactName,
        email=req.email,
        phone=req.phone,
        source=req.source,
        notes=req.notes,
    )


async def _owned_prospect(prospect_id: str, workspace: Workspace, db: AsyncSession) -> Prospect:
    try:
        prospect_uuid = uuid.UUID(prospect_id)
    except ValueError:
        raise HTTPException(404, "Prospect not found")
    prospect = (await db.execute(select(Prospect).where(Prospect.id == prospect_uuid, Prospect.workspace_id == workspace.id))).scalar_one_or_none()
    if not prospect:
        raise HTTPException(404, "Prospect not found")
    return prospect
