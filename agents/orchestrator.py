from agents.base import BaseAgent, AgentOutput
import os


SYSTEM = """You are the Orchestrator Agent for an AI lead generation system.
You receive a business goal and decompose it into tasks for specialist agents:
- lead_hunter: scrape and qualify leads
- content_creator: generate platform-native content
- paid_ads: create and optimize ad campaigns
- outreach: personalized DM/email sequences
- analytics: attribution and ROI reporting
- seo_organic: SEO content and community engagement

Return JSON: {status, output, next_action, confidence}"""


class OrchestratorAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            model=os.environ.get("CLAUDE_MODEL_HEAVY", "claude-opus-4-7"),
            max_iterations=10,
        )

    async def run(self, task: dict) -> AgentOutput:
        messages = [{"role": "user", "content": str(task)}]
        result = await self._acall(messages, SYSTEM)
        return AgentOutput(
            status="success",
            output=result,
            next_action=None,
            confidence=0.9,
        )
