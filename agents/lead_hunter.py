from agents.base import BaseAgent, AgentOutput
from firecrawl import FirecrawlApp
import os


SYSTEM = """You are the Lead Hunter Agent. Your job:
1. Scrape target websites and LinkedIn profiles for prospect data
2. Qualify leads against ICP (ideal customer profile)
3. Enrich with contact details, company info, social profiles
4. Score leads 0-100 based on fit and intent signals
5. Return structured lead records

Return JSON: {status, output: [leads], next_action, confidence}"""


class LeadHunterAgent(BaseAgent):
    def __init__(self):
        super().__init__(max_iterations=10)
        self.firecrawl = FirecrawlApp(
            api_url=os.environ.get("FIRECRAWL_API_URL", "http://localhost:3002"),
            api_key=os.environ.get("FIRECRAWL_API_KEY", "fc-local-key"),
        )

    async def run(self, task: dict) -> AgentOutput:
        messages = [{"role": "user", "content": str(task)}]
        result = await self._acall(messages, SYSTEM)
        return AgentOutput(
            status="success",
            output=result,
            next_action=None,
            confidence=0.85,
        )

    async def scrape_url(self, url: str) -> dict:
        return self.firecrawl.scrape_url(url, params={"formats": ["markdown", "extract"]})

    async def crawl_site(self, url: str, limit: int = 50) -> dict:
        return self.firecrawl.crawl_url(url, params={"limit": limit, "scrapeOptions": {"formats": ["markdown"]}})
