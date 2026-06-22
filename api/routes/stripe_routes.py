from fastapi import APIRouter, Request, HTTPException, Header, Depends
from pydantic import BaseModel
from typing import Optional
from integrations.stripe.plans import PLANS, get_plan
from auth.deps import get_current_user, get_current_workspace
from models.workspace import Workspace
import os

router = APIRouter(prefix="/api/v1/stripe", tags=["stripe"])

BASE_URL = os.environ.get("APP_BASE_URL", "http://localhost:8000")
FRONTEND_BASE_URL = os.environ.get("FRONTEND_BASE_URL", "http://localhost:5173")


@router.get("/plans")
async def list_plans():
    """Public — show pricing tiers."""
    return {k: {k2: v2 for k2, v2 in v.items() if k2 != "stripe_price_id"}
            for k, v in PLANS.items()}


@router.post("/checkout/{plan_name}")
async def checkout_plan(
    plan_name: str,
    user: dict = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
):
    """One-click plan upgrade — returns Stripe checkout URL."""
    plan = get_plan(plan_name)
    if plan_name not in PLANS:
        raise HTTPException(404, "Unknown plan")
    if not plan["stripe_price_id"]:
        raise HTTPException(503, f"Stripe price for {plan_name} is not configured")
    from integrations.stripe.client import create_subscription_session
    try:
        session = await create_subscription_session(
            price_id=plan["stripe_price_id"],
            success_url=f"{FRONTEND_BASE_URL}/dashboard?checkout=success&plan={plan_name}",
            cancel_url=f"{FRONTEND_BASE_URL}/pricing?checkout=cancelled",
            customer_email=user.get("email"),
            metadata={"workspace_id": str(workspace.id), "user_id": user.get("sub", ""), "plan": plan_name},
        )
        return session
    except Exception as e:
        raise HTTPException(500, str(e))


@router.post("/checkout")
async def create_checkout(
    request: Request,
    user: dict = Depends(get_current_user),
):
    """Custom one-off checkout (amount + product name in body)."""
    body = await request.json()
    from integrations.stripe.client import create_checkout_session
    try:
        session = await create_checkout_session(
            product_name=body.get("product_name", "AI Growth OS"),
            price_cents=body.get("price_cents", 9900),
            success_url=body.get("success_url", f"{BASE_URL}/dashboard"),
            cancel_url=body.get("cancel_url", f"{BASE_URL}/pricing"),
            customer_email=user.get("email"),
            metadata={"workspace_id": body.get("workspace_id", ""), "user_id": user.get("sub", "")},
        )
        return session
    except Exception as e:
        raise HTTPException(500, str(e))


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None),
):
    payload = await request.body()
    from integrations.stripe.webhooks import handle_webhook
    return await handle_webhook(payload, stripe_signature or "")
