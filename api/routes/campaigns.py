from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/v1/campaigns", tags=["campaigns"])


class LaunchRequest(BaseModel):
    brand_kit: dict
    creatives: dict
    budget_usd: float = 500
    platforms: list[str] = ["meta", "google"]
    landing_page_url: Optional[str] = None


@router.post("/launch")
async def launch_campaigns(req: LaunchRequest):
    from agents.campaign_launcher import CampaignLauncherAgent
    agent = CampaignLauncherAgent()
    result = await agent.run(req.model_dump())
    return result.model_dump()


@router.post("/schedule-posts")
async def schedule_posts(payload: dict):
    from agents.post_scheduler import PostSchedulerAgent
    agent = PostSchedulerAgent()
    result = await agent.run(payload)
    return result.model_dump()
