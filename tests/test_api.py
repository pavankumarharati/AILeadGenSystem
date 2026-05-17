"""
Smoke tests — no DB, no external API keys needed for most.
Run: .venv/bin/pytest tests/test_api.py -v
"""
import uuid
import pytest
from httpx import AsyncClient, ASGITransport
from api.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest.fixture
async def auth_client(client):
    """Client with a registered+logged-in user JWT."""
    await client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User",
        "plan": "pro",
    })
    r = await client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "testpass123",
    })
    token = r.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


async def test_root(client):
    r = await client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert "generate_everything" in data["endpoints"]
    assert "auth" in data


async def test_register(client):
    unique_email = f"newuser-{uuid.uuid4().hex[:8]}@example.com"
    r = await client.post("/api/v1/auth/register", json={
        "email": unique_email,
        "password": "password123",
        "plan": "starter",
    })
    assert r.status_code == 201
    data = r.json()
    assert "access_token" in data
    assert data["plan"] == "starter"


async def test_register_duplicate_email(client):
    await client.post("/api/v1/auth/register", json={
        "email": "dup@example.com", "password": "password123"
    })
    r = await client.post("/api/v1/auth/register", json={
        "email": "dup@example.com", "password": "different123"
    })
    assert r.status_code == 400


async def test_login(client):
    await client.post("/api/v1/auth/register", json={
        "email": "login@example.com", "password": "mypassword123"
    })
    r = await client.post("/api/v1/auth/login", json={
        "email": "login@example.com", "password": "mypassword123"
    })
    assert r.status_code == 200
    assert "access_token" in r.json()


async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/register", json={
        "email": "wrong@example.com", "password": "correct123"
    })
    r = await client.post("/api/v1/auth/login", json={
        "email": "wrong@example.com", "password": "wrongpass"
    })
    assert r.status_code == 401


async def test_me_requires_auth(client):
    r = await client.get("/api/v1/auth/me")
    assert r.status_code == 401


async def test_me_with_token(auth_client):
    r = await auth_client.get("/api/v1/auth/me")
    assert r.status_code == 200
    assert r.json()["email"] == "test@example.com"


async def test_create_workspace(client):
    r = await client.post("/api/v1/workspaces/", json={
        "name": "Test Business",
        "owner_email": "test@example.com",
        "plan": "pro",
    })
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "Test Business"
    assert data["credits_remaining"] == 250


async def test_capture_lead(client):
    r = await client.post("/api/v1/leads/capture", json={
        "name": "Jane Doe",
        "email": "jane@example.com",
        "source": "landing_page",
        "utm_source": "google",
    })
    assert r.status_code == 200
    assert r.json()["status"] == "captured"


async def test_list_leads(auth_client):
    await auth_client.post("/api/v1/leads/capture", json={"name": "Bob", "email": "bob@example.com"})
    r = await auth_client.get("/api/v1/leads/")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


async def test_generate_requires_auth(client):
    r = await client.post("/api/v1/generate/", json={
        "url": "https://example.com", "owner_email": "x@x.com"
    })
    assert r.status_code == 401


async def test_generate_requires_url_or_description(auth_client):
    r = await auth_client.post("/api/v1/generate/", json={"owner_email": "x@x.com"})
    assert r.status_code == 400


async def test_generate_returns_job_id(auth_client):
    r = await auth_client.post("/api/v1/generate/", json={
        "url": "https://example.com",
        "owner_email": "test@example.com",
        "budget_usd": 100,
    })
    assert r.status_code == 200
    data = r.json()
    assert "job_id" in data
    assert data["status"] == "running"


async def test_status_unknown_job(client):
    r = await client.get("/api/v1/generate/status/nonexistent-job-id")
    assert r.status_code == 404


async def test_stripe_plans_public(client):
    r = await client.get("/api/v1/stripe/plans")
    assert r.status_code == 200
    plans = r.json()
    assert "starter" in plans
    assert "pro" in plans
    assert "agency" in plans
    assert plans["starter"]["price_usd"] == 99
    assert plans["pro"]["price_usd"] == 249
    assert plans["agency"]["price_usd"] == 499


async def test_post_scheduler_logic():
    from agents.post_scheduler import PostSchedulerAgent
    agent = PostSchedulerAgent()
    result = await agent.run({
        "social_posts": {
            "linkedin": [
                {"variant": "A", "hook": "Test hook", "body": "Body"},
                {"variant": "B", "hook": "Hook B", "body": "Body B"},
            ],
            "instagram": [{"variant": "A", "caption": "Caption A"}],
        }
    })
    assert result.status == "success"
    schedule = result.output["schedule"]
    assert len(schedule) == 3
    assert all(s["status"] == "scheduled" for s in schedule)
    times = [s["scheduled_at"] for s in schedule]
    assert times == sorted(times)


async def test_landing_page_template_fallback():
    from agents.landing_page_builder import LandingPageBuilderAgent
    agent = LandingPageBuilderAgent()
    brand_kit = {
        "name": "TestBiz", "tagline": "Do more with less",
        "description": "A great product.", "value_proposition": "Save 10 hours/week.",
        "colors": {"primary": "#6366f1", "secondary": "#4f46e5", "accent": "#f59e0b",
                   "background": "#fff", "text": "#111"},
        "target_audience": {"pain_points": ["too busy", "low leads"]},
        "unique_differentiators": ["AI-powered", "10x faster"],
        "social_proof": ["10k customers", "4.9/5 rating"],
        "cta_primary": "Start Free Trial", "cta_secondary": "See Demo",
        "products_services": [],
    }
    result = agent._build_from_template(brand_kit, brand_kit["colors"], [])
    assert "html" in result
    assert "TestBiz" in result["html"]
    assert "#6366f1" in result["html"]
