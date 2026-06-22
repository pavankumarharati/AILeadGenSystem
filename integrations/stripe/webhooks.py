from __future__ import annotations
import logging
from sqlalchemy import select
from integrations.stripe.client import verify_webhook
from integrations.stripe.plans import PLANS, get_plan, get_plan_by_price_id
from db.session import AsyncSessionLocal
from models.workspace import Workspace

logger = logging.getLogger(__name__)


async def handle_webhook(payload: bytes, sig_header: str) -> dict:
    try:
        event = verify_webhook(payload, sig_header)
    except Exception as e:
        logger.error(f"Stripe webhook verification failed: {e}")
        return {"error": "invalid_signature"}

    event_type = event["type"]
    data = event["data"]["object"]

    handlers = {
        "checkout.session.completed": _on_checkout_complete,
        "customer.subscription.created": _on_subscription_created,
        "customer.subscription.deleted": _on_subscription_cancelled,
        "invoice.payment_failed": _on_payment_failed,
    }

    handler = handlers.get(event_type)
    if handler:
        await handler(data)
    else:
        logger.info(f"Unhandled Stripe event: {event_type}")

    return {"received": True}


async def _on_checkout_complete(session: dict):
    email = session.get("customer_email")
    metadata = session.get("metadata", {})
    workspace_id = metadata.get("workspace_id")
    logger.info(f"Checkout complete: {email}, workspace={workspace_id}")
    plan_name = metadata.get("plan")
    subscription_id = session.get("subscription")
    customer_id = session.get("customer")
    if plan_name not in PLANS:
        logger.warning("Checkout missing valid plan metadata: %s", metadata)
        return
    await _activate_workspace_plan(workspace_id, plan_name, customer_id, subscription_id, None, "active")


async def _on_subscription_created(subscription: dict):
    logger.info(f"Subscription created: {subscription.get('id')}")
    metadata = subscription.get("metadata", {}) or {}
    plan_name = metadata.get("plan")
    workspace_id = metadata.get("workspace_id")
    items = subscription.get("items", {}).get("data", [])
    price_id = items[0].get("price", {}).get("id") if items else None
    if not plan_name:
        plan_name, _ = get_plan_by_price_id(price_id)
    if plan_name:
        await _activate_workspace_plan(
            workspace_id,
            plan_name,
            subscription.get("customer"),
            subscription.get("id"),
            price_id,
            subscription.get("status") or "active",
        )


async def _on_subscription_cancelled(subscription: dict):
    logger.info(f"Subscription cancelled: {subscription.get('id')}")
    await _downgrade_by_subscription(subscription.get("id"), "cancelled")


async def _on_payment_failed(invoice: dict):
    logger.warning(f"Payment failed: {invoice.get('customer_email')}")
    subscription_id = invoice.get("subscription")
    await _downgrade_by_subscription(subscription_id, "past_due", keep_plan=True)


async def _activate_workspace_plan(
    workspace_id: str | None,
    plan_name: str,
    customer_id: str | None,
    subscription_id: str | None,
    price_id: str | None,
    subscription_status: str,
) -> None:
    if not workspace_id:
        logger.warning("Cannot activate Stripe plan without workspace_id")
        return
    plan = get_plan(plan_name)
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Workspace).where(Workspace.id == workspace_id))
        workspace = result.scalar_one_or_none()
        if not workspace:
            logger.warning("Stripe workspace not found: %s", workspace_id)
            return
        workspace.plan = plan_name
        workspace.credits_remaining = str(plan["credits"])
        workspace.subscription_status = subscription_status
        workspace.stripe_customer_id = customer_id or workspace.stripe_customer_id
        workspace.stripe_subscription_id = subscription_id or workspace.stripe_subscription_id
        workspace.stripe_price_id = price_id or plan.get("stripe_price_id") or workspace.stripe_price_id
        db.add(workspace)
        await db.commit()


async def _downgrade_by_subscription(
    subscription_id: str | None,
    subscription_status: str,
    keep_plan: bool = False,
) -> None:
    if not subscription_id:
        return
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Workspace).where(Workspace.stripe_subscription_id == subscription_id))
        workspace = result.scalar_one_or_none()
        if not workspace:
            logger.warning("Stripe subscription workspace not found: %s", subscription_id)
            return
        workspace.subscription_status = subscription_status
        if not keep_plan:
            workspace.plan = "starter"
            workspace.credits_remaining = "50"
        db.add(workspace)
        await db.commit()
