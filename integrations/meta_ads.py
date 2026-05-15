from __future__ import annotations
import os
import httpx


class MetaAdsClient:
    BASE = "https://graph.facebook.com/v21.0"

    def __init__(self):
        self.token = os.environ.get("META_ADS_ACCESS_TOKEN", "")
        self.account_id = os.environ.get("META_ADS_ACCOUNT_ID", "")

    async def create_campaign(self, config: dict) -> dict:
        if not self.token or not self.account_id:
            return {"platform": "meta", "status": "skipped", "reason": "no credentials"}
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.BASE}/act_{self.account_id}/campaigns",
                params={
                    "name": config.get("name", "AI Campaign"),
                    "objective": config.get("objective", "LEAD_GENERATION"),
                    "status": "PAUSED",
                    "special_ad_categories": [],
                    "access_token": self.token,
                },
            )
            data = resp.json()
            return {"platform": "meta", "status": "created", "campaign_id": data.get("id"), "raw": data}
