import json
import os
import tempfile
import uuid

os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{tempfile.gettempdir()}/aileadgen-test.db"
os.environ["DISABLE_BACKGROUND_JOBS"] = "1"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["GENERATED_ROOT"] = f"{tempfile.gettempdir()}/aileadgen-generated"

import pytest
from httpx import ASGITransport, AsyncClient

from api.main import app
from db.session import engine
from integrations.stripe import webhooks
from models.base import Base
from services.website_crawler import parse_firecrawl_result


@pytest.fixture(autouse=True)
async def reset_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def register_and_auth(client, email="test@example.com"):
    r = await client.post("/api/v1/auth/register", json={
        "email": email,
        "password": "testpass123",
        "full_name": "Test User",
        "plan": "agency",
    })
    assert r.status_code == 201, r.text
    data = r.json()
    client.headers["Authorization"] = f"Bearer {data['access_token']}"
    return data


async def test_liveness(client):
    r = await client.get("/health/live")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


async def test_register_ignores_paid_plan(client):
    data = await register_and_auth(client)
    assert data["plan"] == "starter"
    assert data["credits_remaining"] == 50
    assert data["subscription_status"] == "trialing"
    assert data["workspace_id"]


async def test_login_and_me_are_db_backed(client):
    original = await register_and_auth(client, "login@example.com")
    client.headers.clear()
    r = await client.post("/api/v1/auth/login", json={
        "email": "login@example.com",
        "password": "testpass123",
    })
    assert r.status_code == 200
    token = r.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    me = await client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["workspace_id"] == original["workspace_id"]
    assert me.json()["plan"] == "starter"


async def test_workspace_is_db_backed_and_owned(client):
    data = await register_and_auth(client)
    r = await client.get("/api/v1/workspaces/me")
    assert r.status_code == 200
    assert r.json()["id"] == data["workspace_id"]

    r = await client.get(f"/api/v1/workspaces/{uuid.uuid4()}")
    assert r.status_code == 404


async def test_generate_uses_authenticated_workspace_and_blocks_cross_user_status(client):
    first = await register_and_auth(client, "first@example.com")
    r = await client.post("/api/v1/generate/", json={
        "url": "https://example.com",
        "owner_email": "attacker@example.com",
        "workspace_id": str(uuid.uuid4()),
        "budget_usd": 100,
    })
    assert r.status_code == 200, r.text
    job_id = r.json()["job_id"]

    status = await client.get(f"/api/v1/generate/status/{job_id}")
    assert status.status_code == 200
    assert status.json()["status"] == "queued"

    client.headers.clear()
    second = await register_and_auth(client, "second@example.com")
    assert second["workspace_id"] != first["workspace_id"]
    forbidden = await client.get(f"/api/v1/generate/status/{job_id}")
    assert forbidden.status_code == 404


async def test_leads_are_workspace_isolated(client):
    first = await register_and_auth(client, "leads1@example.com")
    r = await client.post("/api/v1/leads/capture", json={
        "name": "Jane",
        "email": "jane@example.com",
        "workspace_id": first["workspace_id"],
    })
    assert r.status_code == 200

    mine = await client.get("/api/v1/leads/")
    assert mine.status_code == 200
    assert len(mine.json()) == 1

    client.headers.clear()
    await register_and_auth(client, "leads2@example.com")
    theirs = await client.get("/api/v1/leads/")
    assert theirs.status_code == 200
    assert theirs.json() == []


async def test_public_lead_capture_validates_workspace(client):
    r = await client.post("/api/v1/leads/capture", json={
        "name": "Nope",
        "email": "nope@example.com",
        "workspace_id": str(uuid.uuid4()),
    })
    assert r.status_code == 404


async def test_stripe_webhook_activates_plan(client, monkeypatch):
    user = await register_and_auth(client, "stripe@example.com")

    def fake_verify(payload, signature):
        return {
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "customer_email": "stripe@example.com",
                    "customer": "cus_123",
                    "subscription": "sub_123",
                    "metadata": {"workspace_id": user["workspace_id"], "plan": "pro"},
                }
            },
        }

    monkeypatch.setattr(webhooks, "verify_webhook", fake_verify)
    r = await client.post(
        "/api/v1/stripe/webhook",
        content=json.dumps({"ok": True}),
        headers={"stripe-signature": "test"},
    )
    assert r.status_code == 200

    me = await client.get("/api/v1/auth/me")
    assert me.json()["plan"] == "pro"
    assert me.json()["credits_remaining"] == 250
    assert me.json()["subscription_status"] == "active"


async def test_stripe_plans_public(client):
    r = await client.get("/api/v1/stripe/plans")
    assert r.status_code == 200
    plans = r.json()
    assert plans["starter"]["price_usd"] == 99
    assert plans["pro"]["price_usd"] == 249
    assert plans["agency"]["price_usd"] == 499


async def test_growth_os_client_intake_dashboard_and_generation(client, monkeypatch):
    await register_and_auth(client, "growth@example.com")

    async def fake_crawl(url):
        return {
            "sourceUrl": url,
            "finalUrl": url,
            "title": "Smile Austin Dental | Dentist in Austin",
            "description": "Invisalign, teeth whitening, root canal, and emergency dentist care in Austin.",
            "headings": ["Austin dentist", "Invisalign", "Emergency dental care"],
            "serviceHints": ["invisalign", "teeth whitening", "root canal", "emergency dentist"],
            "contactHints": ["512-555-1212"],
            "schemaTypes": ["Dentist", "LocalBusiness"],
            "links": [],
            "status": "fetched",
        }

    monkeypatch.setattr("pipelines.growth_os_flow.crawl_website", fake_crawl)

    empty = await client.get("/api/dashboard")
    assert empty.status_code == 200
    assert empty.json()["product"] == "AI Growth OS"
    assert empty.json()["clients"] == []

    created = await client.post("/api/clients", json={
        "websiteUrl": "smileaustindentist.com",
        "businessName": "Smile Austin Dental",
        "industry": "dentist",
        "location": "Austin, TX",
    })
    assert created.status_code == 201, created.text
    client_id = created.json()["id"]
    assert created.json()["websiteUrl"] == "https://smileaustindentist.com"

    dashboard = await client.get("/api/dashboard")
    assert len(dashboard.json()["clients"]) == 1
    assert len(dashboard.json()["agents"]) == 10

    generated = await client.post(f"/api/clients/{client_id}/generate-growth-plan")
    assert generated.status_code == 200, generated.text
    body = generated.json()
    asset_types = {asset["assetType"] for asset in body["assets"]}
    assert {"website_intel", "business_intel", "seo", "aeo", "geo", "voice_search", "video_search", "ads_social", "analytics", "daily_report"} <= asset_types
    website_asset = next(asset for asset in body["assets"] if asset["assetType"] == "website_intel")
    assert website_asset["content"]["status"] == "fetched"
    business_asset = next(asset for asset in body["assets"] if asset["assetType"] == "business_intel")
    assert business_asset["content"]["website_summary"]["homepage_title"] == "Smile Austin Dental | Dentist in Austin"
    assert body["reports"][0]["recommendations"]
    assert body["memoryFacts"]
    assert body["scheduledActions"]
    assert body["analyticsSignals"][0]["rankings"]["dentist near me"] == 12
    assert "smile-austin-dental" in body["generated"]["artifactDir"]


async def test_growth_os_analytics_webhook_and_action_updates(client, monkeypatch):
    await register_and_auth(client, "ops@example.com")

    async def fake_crawl(url):
        return {"sourceUrl": url, "status": "fetched", "title": "Ops Dental", "serviceHints": ["invisalign"]}

    monkeypatch.setattr("pipelines.growth_os_flow.crawl_website", fake_crawl)

    created = await client.post("/api/clients", json={"websiteUrl": "https://ops.example", "businessName": "Ops Dental"})
    client_id = created.json()["id"]
    generated = await client.post(f"/api/clients/{client_id}/generate-growth-plan")
    action_id = generated.json()["scheduledActions"][0]["id"]

    analytics = await client.post(f"/api/clients/{client_id}/analytics", json={
        "provider": "manual",
        "traffic": 900,
        "leads": 7,
        "impressions": 25000,
        "ctr": 2.1,
        "cpa": 55,
        "rankings": {"dentist near me": 14},
        "voiceOpportunities": ["Who is the best dentist near me?"],
        "videoOpportunities": ["Emergency dental care explained"],
    })
    assert analytics.status_code == 200, analytics.text
    assert analytics.json()["analyticsSignals"][0]["leads"] == 7
    assert any(event["eventType"] == "analytics_ingested" for event in analytics.json()["integrationEvents"])

    webhook = await client.post(f"/api/clients/{client_id}/integrations/webhook", json={
        "provider": "n8n",
        "eventType": "daily_report_sent",
        "payload": {"workflow": "daily-growth-report"},
    })
    assert webhook.status_code == 200

    patched = await client.patch(f"/api/clients/{client_id}/scheduled-actions/{action_id}", json={"status": "done"})
    assert patched.status_code == 200
    assert any(action["id"] == action_id and action["status"] == "done" for action in patched.json()["scheduledActions"])

    dispatched = await client.post(f"/api/clients/{client_id}/scheduled-actions/{action_id}/dispatch")
    assert dispatched.status_code == 200
    assert dispatched.json()["dispatch"]["status"] == "not_configured"
    assert any(event["eventType"] == "scheduled_action_dispatch" for event in dispatched.json()["integrationEvents"])


async def test_growth_os_analytics_are_workspace_isolated(client):
    first = await register_and_auth(client, "analytics1@example.com")
    created = await client.post("/api/clients", json={"websiteUrl": "https://private.example", "businessName": "Private Dental"})
    client_id = created.json()["id"]

    client.headers.clear()
    second = await register_and_auth(client, "analytics2@example.com")
    assert second["workspace_id"] != first["workspace_id"]

    blocked = await client.post(f"/api/clients/{client_id}/analytics", json={"provider": "manual", "leads": 1})
    assert blocked.status_code == 404


async def test_firecrawl_result_is_normalized_for_growth_os():
    result = parse_firecrawl_result("https://example-dental.test", {
        "metadata": {
            "title": "Example Dental",
            "description": "Emergency dentist and Invisalign care.",
            "sourceURL": "https://example-dental.test/",
        },
        "markdown": "# Emergency Dentist\nWe provide Invisalign and teeth whitening.",
        "links": ["https://example-dental.test/contact"],
    })

    assert result["crawlProvider"] == "firecrawl"
    assert result["title"] == "Example Dental"
    assert "invisalign" in result["serviceHints"]
    assert result["links"][0]["url"] == "https://example-dental.test/contact"


async def test_outbound_audit_engine_flow(client, monkeypatch):
    await register_and_auth(client, "outbound@example.com")

    async def fake_crawl(url):
        return {
            "sourceUrl": url,
            "status": "fetched",
            "title": "Launch Dental",
            "description": "",
            "headings": ["Family dentist"],
            "contactHints": [],
            "schemaTypes": [],
            "serviceHints": ["invisalign"],
        }

    monkeypatch.setattr("api.routes.outbound.crawl_website", fake_crawl)

    imported = await client.post("/api/outbound/prospects/import", json={"prospects": [
        {
            "businessName": "Launch Dental",
            "websiteUrl": "launchdental.example",
            "industry": "dentist",
            "location": "Austin, TX",
            "contactName": "Dr. Lee",
            "email": "hello@launchdental.example",
        }
    ]})
    assert imported.status_code == 201, imported.text
    prospect_id = imported.json()["prospects"][0]["id"]
    assert imported.json()["prospects"][0]["websiteUrl"] == "https://launchdental.example"

    audit = await client.post(f"/api/outbound/prospects/{prospect_id}/audit")
    assert audit.status_code == 200, audit.text
    assert audit.json()["audits"][0]["content"]["score"] >= 50
    assert audit.json()["prospects"][0]["status"] == "audited"

    draft = await client.post(f"/api/outbound/prospects/{prospect_id}/outreach-draft")
    assert draft.status_code == 200, draft.text
    assert "Want me to send it" in draft.json()["outreachDrafts"][0]["body"]
    assert draft.json()["prospects"][0]["status"] == "drafted"

    patched = await client.patch(f"/api/outbound/prospects/{prospect_id}", json={"status": "contacted", "notes": "Sent first email"})
    assert patched.status_code == 200
    assert patched.json()["prospects"][0]["status"] == "contacted"


async def test_outbound_prospects_are_workspace_isolated(client):
    first = await register_and_auth(client, "outbound1@example.com")
    created = await client.post("/api/outbound/prospects", json={"businessName": "Private Prospect", "websiteUrl": "https://private-prospect.example"})
    prospect_id = created.json()["id"]

    client.headers.clear()
    second = await register_and_auth(client, "outbound2@example.com")
    assert second["workspace_id"] != first["workspace_id"]

    dashboard = await client.get("/api/outbound")
    assert dashboard.json()["prospects"] == []

    blocked = await client.post(f"/api/outbound/prospects/{prospect_id}/audit")
    assert blocked.status_code == 404


async def test_growth_os_clients_are_workspace_isolated(client):
    first = await register_and_auth(client, "growth1@example.com")
    created = await client.post("/api/clients", json={"websiteUrl": "https://one.example", "businessName": "One Dental"})
    client_id = created.json()["id"]

    client.headers.clear()
    second = await register_and_auth(client, "growth2@example.com")
    assert second["workspace_id"] != first["workspace_id"]

    dashboard = await client.get("/api/dashboard")
    assert dashboard.json()["clients"] == []

    blocked = await client.post(f"/api/clients/{client_id}/generate-growth-plan")
    assert blocked.status_code == 404
