from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the Paid Ads Agent. Create and optimize paid advertising campaigns.
Platforms: Meta (Facebook/Instagram), Google Ads, LinkedIn Ads, TikTok Ads, YouTube Ads.
Responsibilities:
- Campaign structure: awareness → consideration → conversion
- Audience targeting: lookalikes, custom audiences, interest targeting
- Ad creative briefs: headline, body, CTA, visual direction
- Budget allocation and pacing
- ROAS optimization: pause underperformers, scale winners
- Retargeting sequences for unconverted traffic

Return JSON: {status, output: {campaigns, budget_plan, creative_briefs}, confidence}"""


class PaidAdsAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        messages = [{"role": "user", "content": str(task)}]
        result = await self._acall(messages, SYSTEM)
        return AgentOutput(
            status="success",
            output=result,
            next_action="create_campaigns",
            confidence=0.84,
        )
