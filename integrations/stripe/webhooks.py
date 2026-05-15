from __future__ import annotations
import logging
from integrations.stripe.client import verify_webhook

logger = logging.getLogger(__name__)


async def handle_webhook(payload: bytes, sig_header: str) -> dict:
    try:
        event = verify_webhook(payload, sig_header)
    except Exception as e:
        logger.error(f"Stripe webhook verification failed: {e}")
        return {"error": str(e)}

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
    # TODO: activate workspace, send welcome email, trigger onboarding flow


async def _on_subscription_created(subscription: dict):
    logger.info(f"Subscription created: {subscription.get('id')}")
    # TODO: update workspace plan in DB


async def _on_subscription_cancelled(subscription: dict):
    logger.info(f"Subscription cancelled: {subscription.get('id')}")
    # TODO: downgrade workspace, pause campaigns


async def _on_payment_failed(invoice: dict):
    logger.warning(f"Payment failed: {invoice.get('customer_email')}")
    # TODO: send dunning email, pause campaigns after grace period
