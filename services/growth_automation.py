from __future__ import annotations

import os

import httpx


async def dispatch_to_n8n(payload: dict) -> dict:
    webhook_url = os.environ.get("N8N_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return {
            "status": "not_configured",
            "provider": "n8n",
            "message": "N8N_WEBHOOK_URL is not set.",
        }

    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        response = await client.post(webhook_url, json=payload)
        response.raise_for_status()
        try:
            body = response.json()
        except Exception:
            body = {"text": response.text[:1000]}
    return {
        "status": "sent",
        "provider": "n8n",
        "statusCode": response.status_code,
        "response": body,
    }
