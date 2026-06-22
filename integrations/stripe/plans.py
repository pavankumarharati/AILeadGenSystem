"""
Pricing tiers. Stripe Price IDs filled from env after creating products in Stripe dashboard.
"""
import os

PLANS = {
    "starter": {
        "name": "Starter",
        "price_usd": 99,
        "price_cents": 9900,
        "credits": 50,
        "features": [
            "50 AI campaigns/month",
            "5 platforms",
            "Lead capture",
            "Email support",
        ],
        "stripe_price_id": os.environ.get("STRIPE_PRICE_STARTER", ""),
    },
    "pro": {
        "name": "Pro",
        "price_usd": 249,
        "price_cents": 24900,
        "credits": 250,
        "features": [
            "250 AI campaigns/month",
            "All 10 platforms",
            "Lead scraping + enrichment",
            "Firecrawl URL extraction",
            "Priority support",
            "Competitor analysis",
        ],
        "stripe_price_id": os.environ.get("STRIPE_PRICE_PRO", ""),
    },
    "agency": {
        "name": "Agency",
        "price_usd": 499,
        "price_cents": 49900,
        "credits": 500,
        "features": [
            "500 AI campaigns/month",
            "All 10 platforms",
            "White-label",
            "API access",
            "Dedicated Slack support",
            "Custom agent training",
            "Multi-workspace",
        ],
        "stripe_price_id": os.environ.get("STRIPE_PRICE_AGENCY", ""),
    },
}


def get_plan(plan_name: str) -> dict:
    return PLANS.get(plan_name, PLANS["starter"])


def get_plan_by_price_id(price_id: str | None) -> tuple[str, dict] | tuple[None, None]:
    if not price_id:
        return None, None
    for name, plan in PLANS.items():
        if plan.get("stripe_price_id") == price_id:
            return name, plan
    return None, None
