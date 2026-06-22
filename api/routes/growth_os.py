from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.deps import get_current_workspace
from db.session import get_db
from models.growth import (
    AnalyticsSignal,
    Client,
    DailyReport,
    GrowthAgent,
    GrowthAsset,
    GrowthIntegrationEvent,
    GrowthMemoryFact,
    ScheduledGrowthAction,
)
from models.workspace import Workspace
from pipelines.growth_os_flow import run_growth_os_graph
from services.growth_os import (
    AGENT_DEFINITIONS,
    build_memory_facts,
    build_report_from_signal,
    build_scheduled_actions,
    default_client_payload,
    serialize_agent,
    serialize_asset,
    serialize_client,
    serialize_integration_event,
    serialize_memory_fact,
    serialize_report,
    serialize_scheduled_action,
    serialize_signal,
    write_artifacts,
)
from services.growth_automation import dispatch_to_n8n
from services.website_crawler import normalize_url

router = APIRouter(prefix="/api", tags=["growth-os"])


class ClientCreate(BaseModel):
    websiteUrl: str = Field(min_length=4, max_length=2048)
    businessName: str | None = None
    industry: str | None = None
    location: str | None = None


class AnalyticsIngest(BaseModel):
    provider: str = Field(default="manual", min_length=2, max_length=100)
    traffic: float = Field(default=0, ge=0)
    leads: float = Field(default=0, ge=0)
    impressions: float = Field(default=0, ge=0)
    ctr: float = Field(default=0, ge=0)
    cpa: float = Field(default=0, ge=0)
    rankings: dict = Field(default_factory=dict)
    voiceOpportunities: list[str] = Field(default_factory=list)
    videoOpportunities: list[str] = Field(default_factory=list)
    diagnosis: str | None = None


class ScheduledActionUpdate(BaseModel):
    status: str = Field(min_length=2, max_length=50)


class IntegrationWebhook(BaseModel):
    provider: str = Field(default="n8n", min_length=2, max_length=100)
    eventType: str = Field(default="workflow_event", min_length=2, max_length=100)
    payload: dict = Field(default_factory=dict)


@router.post("/clients", status_code=201)
async def create_client(
    req: ClientCreate,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    try:
        website_url = normalize_url(req.websiteUrl)
    except ValueError as exc:
        raise HTTPException(422, str(exc))

    payload = default_client_payload(website_url, req.businessName, req.industry, req.location)
    client = Client(
        workspace_id=workspace.id,
        website_url=website_url,
        business_name=payload["business_name"],
        industry=payload["industry"],
        location=payload["location"],
        audience=payload["audience"],
        tone=payload["tone"],
        slug=payload["slug"],
        status="intake",
    )
    db.add(client)
    await db.flush()
    for name, focus in AGENT_DEFINITIONS:
        db.add(GrowthAgent(client_id=client.id, name=name, focus=focus, status="ready"))
    await db.commit()
    await db.refresh(client)
    return serialize_client(client)


@router.get("/dashboard")
async def dashboard(
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    clients = (await db.execute(select(Client).where(Client.workspace_id == workspace.id).order_by(Client.created_at.desc()))).scalars().all()
    client_ids = [c.id for c in clients]

    agents = []
    assets = []
    signals = []
    reports = []
    memory_facts = []
    scheduled_actions = []
    integration_events = []
    if client_ids:
        agents = (await db.execute(select(GrowthAgent).where(GrowthAgent.client_id.in_(client_ids)).order_by(GrowthAgent.name))).scalars().all()
        assets = (await db.execute(select(GrowthAsset).where(GrowthAsset.client_id.in_(client_ids)).order_by(GrowthAsset.created_at.desc()))).scalars().all()
        signals = (await db.execute(select(AnalyticsSignal).where(AnalyticsSignal.client_id.in_(client_ids)).order_by(AnalyticsSignal.created_at.desc()))).scalars().all()
        reports = (await db.execute(select(DailyReport).where(DailyReport.client_id.in_(client_ids)).order_by(DailyReport.created_at.desc()))).scalars().all()
        memory_facts = (await db.execute(select(GrowthMemoryFact).where(GrowthMemoryFact.client_id.in_(client_ids)).order_by(GrowthMemoryFact.created_at.desc()))).scalars().all()
        scheduled_actions = (await db.execute(select(ScheduledGrowthAction).where(ScheduledGrowthAction.client_id.in_(client_ids)).order_by(ScheduledGrowthAction.created_at.desc()))).scalars().all()
        integration_events = (await db.execute(select(GrowthIntegrationEvent).where(GrowthIntegrationEvent.client_id.in_(client_ids)).order_by(GrowthIntegrationEvent.created_at.desc()))).scalars().all()

    total_leads = int(sum(signal.leads or 0 for signal in signals))
    total_impressions = int(sum(signal.impressions or 0 for signal in signals))
    avg_ctr = round(sum(signal.ctr or 0 for signal in signals) / len(signals), 2) if signals else 0

    return {
        "product": "AI Growth OS",
        "vertical": "local dentist",
        "clients": [serialize_client(c) for c in clients],
        "agents": [serialize_agent(a) for a in agents],
        "assets": [serialize_asset(a) for a in assets],
        "analyticsSignals": [serialize_signal(s) for s in signals],
        "reports": [serialize_report(r) for r in reports],
        "memoryFacts": [serialize_memory_fact(f) for f in memory_facts],
        "scheduledActions": [serialize_scheduled_action(a) for a in scheduled_actions],
        "integrationEvents": [serialize_integration_event(e) for e in integration_events],
        "stats": {
            "clients": len(clients),
            "assets": len(assets),
            "reports": len(reports),
            "leads": total_leads,
            "impressions": total_impressions,
            "avgCtr": avg_ctr,
        },
    }


@router.post("/clients/{client_id}/generate-growth-plan")
async def generate_growth_plan(
    client_id: str,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    try:
        client_uuid = uuid.UUID(client_id)
    except ValueError:
        raise HTTPException(404, "Client not found")

    result = await db.execute(select(Client).where(Client.id == client_uuid, Client.workspace_id == workspace.id))
    client = result.scalar_one_or_none()
    if not client:
        raise HTTPException(404, "Client not found")

    graph_state = await run_growth_os_graph(client)
    if graph_state.get("errors") and not graph_state.get("plan"):
        raise HTTPException(500, "; ".join(graph_state["errors"]))
    plan = graph_state["plan"]
    written = write_artifacts(client, plan)

    await db.execute(delete(GrowthAsset).where(GrowthAsset.client_id == client.id))
    await db.execute(delete(AnalyticsSignal).where(AnalyticsSignal.client_id == client.id))
    await db.execute(delete(DailyReport).where(DailyReport.client_id == client.id))
    await db.execute(delete(GrowthMemoryFact).where(GrowthMemoryFact.client_id == client.id))
    await db.execute(delete(ScheduledGrowthAction).where(ScheduledGrowthAction.client_id == client.id))

    for item in written:
        db.add(GrowthAsset(client_id=client.id, **item))
    for item in build_memory_facts(client, plan):
        db.add(GrowthMemoryFact(client_id=client.id, **item))
    for item in build_scheduled_actions(plan):
        db.add(ScheduledGrowthAction(client_id=client.id, **item))

    analytics = plan["analytics"]
    db.add(AnalyticsSignal(
        client_id=client.id,
        traffic=analytics["traffic"],
        leads=analytics["leads"],
        impressions=analytics["impressions"],
        ctr=analytics["ctr"],
        cpa=analytics["cpa"],
        rankings=analytics["rankings"],
        voice_opportunities=analytics["voice_opportunities"],
        video_opportunities=analytics["video_opportunities"],
        diagnosis=analytics["diagnosis"],
    ))

    report = plan["daily_report"]
    db.add(DailyReport(
        client_id=client.id,
        summary=report["summary"],
        wins=report["wins"],
        risks=report["risks"],
        recommendations=report["recommendations"],
        next_actions=report["next_actions"],
    ))

    client.status = "growth_plan_generated"
    agents = (await db.execute(select(GrowthAgent).where(GrowthAgent.client_id == client.id))).scalars().all()
    for agent in agents:
        agent.status = "complete"
        agent.output_summary = f"{agent.name} package generated for {client.business_name}."

    await db.commit()

    dashboard_payload = await dashboard(workspace, db)
    artifact_dir = written[0]["file_path"].rsplit("/", 1)[0] if written else f"generated/{client.slug}"
    dashboard_payload["generated"] = {"client": serialize_client(client), "artifactDir": artifact_dir}
    return dashboard_payload


@router.post("/clients/{client_id}/analytics")
async def ingest_analytics(
    client_id: str,
    req: AnalyticsIngest,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    client = await _owned_client(client_id, workspace, db)
    signal = AnalyticsSignal(
        client_id=client.id,
        traffic=req.traffic,
        leads=req.leads,
        impressions=req.impressions,
        ctr=req.ctr,
        cpa=req.cpa,
        rankings=req.rankings,
        voice_opportunities=req.voiceOpportunities,
        video_opportunities=req.videoOpportunities,
        diagnosis=req.diagnosis or f"Analytics imported from {req.provider}.",
    )
    db.add(signal)
    db.add(GrowthIntegrationEvent(
        client_id=client.id,
        provider=req.provider,
        event_type="analytics_ingested",
        status="processed",
        payload=req.model_dump(),
    ))
    report_payload = build_report_from_signal(client, signal, req.provider)
    db.add(DailyReport(client_id=client.id, **report_payload))
    await db.commit()
    return await dashboard(workspace, db)


@router.patch("/clients/{client_id}/scheduled-actions/{action_id}")
async def update_scheduled_action(
    client_id: str,
    action_id: str,
    req: ScheduledActionUpdate,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    client = await _owned_client(client_id, workspace, db)
    try:
        action_uuid = uuid.UUID(action_id)
    except ValueError:
        raise HTTPException(404, "Scheduled action not found")
    result = await db.execute(select(ScheduledGrowthAction).where(ScheduledGrowthAction.id == action_uuid, ScheduledGrowthAction.client_id == client.id))
    action = result.scalar_one_or_none()
    if not action:
        raise HTTPException(404, "Scheduled action not found")
    action.status = req.status
    db.add(GrowthIntegrationEvent(
        client_id=client.id,
        provider="operator",
        event_type="scheduled_action_updated",
        status="processed",
        payload={"actionId": str(action.id), "status": req.status},
    ))
    await db.commit()
    return await dashboard(workspace, db)


@router.post("/clients/{client_id}/scheduled-actions/{action_id}/dispatch")
async def dispatch_scheduled_action(
    client_id: str,
    action_id: str,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    client = await _owned_client(client_id, workspace, db)
    try:
        action_uuid = uuid.UUID(action_id)
    except ValueError:
        raise HTTPException(404, "Scheduled action not found")
    result = await db.execute(select(ScheduledGrowthAction).where(ScheduledGrowthAction.id == action_uuid, ScheduledGrowthAction.client_id == client.id))
    action = result.scalar_one_or_none()
    if not action:
        raise HTTPException(404, "Scheduled action not found")

    payload = {
        "client": serialize_client(client),
        "action": serialize_scheduled_action(action),
    }
    dispatch_result = await dispatch_to_n8n(payload)
    action.status = "dispatched" if dispatch_result["status"] == "sent" else "dispatch_pending"
    db.add(GrowthIntegrationEvent(
        client_id=client.id,
        provider="n8n",
        event_type="scheduled_action_dispatch",
        status=dispatch_result["status"],
        payload={"request": payload, "result": dispatch_result},
    ))
    await db.commit()
    dashboard_payload = await dashboard(workspace, db)
    dashboard_payload["dispatch"] = dispatch_result
    return dashboard_payload


@router.post("/clients/{client_id}/integrations/webhook")
async def growth_integration_webhook(
    client_id: str,
    req: IntegrationWebhook,
    workspace: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    client = await _owned_client(client_id, workspace, db)
    db.add(GrowthIntegrationEvent(
        client_id=client.id,
        provider=req.provider,
        event_type=req.eventType,
        status="received",
        payload=req.payload,
    ))
    await db.commit()
    return {"status": "received", "provider": req.provider, "eventType": req.eventType}


async def _owned_client(client_id: str, workspace: Workspace, db: AsyncSession) -> Client:
    try:
        client_uuid = uuid.UUID(client_id)
    except ValueError:
        raise HTTPException(404, "Client not found")
    result = await db.execute(select(Client).where(Client.id == client_uuid, Client.workspace_id == workspace.id))
    client = result.scalar_one_or_none()
    if not client:
        raise HTTPException(404, "Client not found")
    return client
