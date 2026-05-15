from __future__ import annotations
import os
import httpx


class TikTokAdsClient:
    BASE = "https://business-api.tiktok.com/open_api/v1.3"

    def __init__(self):
        self.token = os.environ.get("TIKTOK_ADS_ACCESS_TOKEN", "")
        self.advertiser_id = os.environ.get("TIKTOK_ADS_ADVERTISER_ID", "")

    async def create_campaign(self, config: dict) -> dict:
        if not self.token or not self.advertiser_id:
            return {"platform": "tiktok", "status": "skipped", "reason": "no credentials"}
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.BASE}/campaign/create/",
                headers={"Access-Token": self.token},
                json={
                    "advertiser_id": self.advertiser_id,
                    "campaign_name": config.get("name", "AI Campaign"),
                    "objective_type": "LEAD_GENERATION",
                    "budget_mode": "BUDGET_MODE_DAY",
                    "budget": config.get("budget_daily_usd", 25),
                },
            )
            data = resp.json()
            return {"platform": "tiktok", "status": "created", "raw": data}
