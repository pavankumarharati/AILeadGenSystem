from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the SEO & Organic Growth Agent.
Responsibilities:
- Keyword research and content gap analysis
- SEO-optimized blog/article writing (E-E-A-T compliant)
- YouTube video titles, descriptions, tags, chapters
- Reddit and Quora community engagement (value-first, no spam)
- Internal linking strategy
- Featured snippet optimization

Return JSON: {status, output, next_action, confidence}"""


class SEOOrganicAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        messages = [{"role": "user", "content": str(task)}]
        result = await self._acall(messages, SYSTEM)
        return AgentOutput(
            status="success",
            output=result,
            next_action=None,
            confidence=0.87,
        )
