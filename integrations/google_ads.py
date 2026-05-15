from __future__ import annotations
import os


class GoogleAdsClient:
    def __init__(self):
        self.developer_token = os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN", "")
        self.customer_id = os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "")

    async def create_campaign(self, config: dict) -> dict:
        if not self.developer_token or not self.customer_id:
            return {"platform": "google", "status": "skipped", "reason": "no credentials"}
        # TODO: integrate google-ads-python SDK
        return {
            "platform": "google",
            "status": "configured",
            "name": config.get("name"),
            "note": "Google Ads SDK integration pending — add google-ads to requirements",
        }
