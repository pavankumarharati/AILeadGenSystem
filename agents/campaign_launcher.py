from __future__ import annotations
import json
import re
import os
from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the Campaign Launcher Agent. Given brand kit and ad creatives,
build precise campaign configurations for each ad platform.

Output ONLY valid JSON:
{
  "campaigns": [
    {
      "platform": "meta|google|linkedin|tiktok",
      "name": "Campaign name",
      "objective": "LEAD_GENERATION|CONVERSIONS|AWARENESS|TRAFFIC",
      "budget_daily_usd": 25,
      "duration_days": 14,
      "audiences": [
        {
          "name": "audience name",
          "type": "cold|lookalike|retargeting|interest",
          "targeting": {"interests": [], "age_min": 25, "age_max": 54, "geo": ["US"]}
        }
      ],
      "ad_sets": [
        {
          "name": "ad set name",
          "creative_ref": "meta_0",
          "bid_strategy": "LOWEST_COST",
          "placement": ["feed", "stories", "reels"]
        }
      ],
      "estimated_reach": "10000-50000",
      "estimated_cpl_usd": "2-8"
    }
  ],
  "total_budget_usd": 1000,
  "launch_sequence": ["meta", "google", "tiktok"],
  "optimization_schedule": "Review every 3 days, pause <0.5% CTR ads"
}"""


class CampaignLauncherAgent(BaseAgent):
    def __init__(self):
        super().__init__(max_iterations=5)

    async def run(self, task: dict) -> AgentOutput:
        brand_kit = task.get("brand_kit", {})
        creatives = task.get("creatives", {})
        budget_usd = task.get("budget_usd", 500)
        platforms = task.get("platforms", ["meta", "google"])
        landing_page_url = task.get("landing_page_url", "")

        prompt = f"""Build campaign configurations to launch immediately.

Brand Kit:
{json.dumps(brand_kit, indent=2)}

Available creative platforms: {list(creatives.get("ad_creatives", {}).keys())}
Total Budget: ${budget_usd}
Platforms: {', '.join(platforms)}
Landing Page: {landing_page_url}

Distribute budget optimally. Start with Meta + Google.
Target ICP from brand kit."""

        messages = [{"role": "user", "content": prompt}]
        raw = await self._acall(messages, SYSTEM)

        try:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            campaign_config = json.loads(match.group() if match else raw)
        except Exception:
            campaign_config = {"raw": raw, "parse_error": True}

        launch_results = []
        for campaign in campaign_config.get("campaigns", []):
            launch_results.append({
                "platform": campaign.get("platform"),
                "status": "configured",
                "config": campaign,
            })

        return AgentOutput(
            status="success",
            output={
                "campaign_config": campaign_config,
                "launch_results": launch_results,
                "total_campaigns": len(launch_results),
            },
            next_action="post_scheduler",
            confidence=0.85,
        )
