from __future__ import annotations
import json
import re
from agents.base import BaseAgent, AgentOutput
from firecrawl import FirecrawlApp
import os


SYSTEM = """You are the Brand Extractor Agent. Given a website URL or business description,
extract a complete brand kit. Output ONLY valid JSON with this exact schema:

{
  "name": "Business name",
  "tagline": "One-line tagline",
  "description": "2-3 sentence company description",
  "industry": "SaaS | ecommerce | fitness | finance | food | fashion | other",
  "target_audience": {
    "demographics": "age range, gender, location",
    "psychographics": "values, interests, lifestyle",
    "pain_points": ["pain1", "pain2", "pain3"],
    "job_titles": ["title1", "title2"]
  },
  "value_proposition": "Core value prop in one sentence",
  "unique_differentiators": ["differentiator1", "differentiator2"],
  "brand_voice": {
    "tone": "professional | casual | witty | authoritative | friendly",
    "adjectives": ["adj1", "adj2", "adj3"],
    "avoid": ["word1", "word2"]
  },
  "colors": {
    "primary": "#hexcode",
    "secondary": "#hexcode",
    "accent": "#hexcode",
    "background": "#hexcode",
    "text": "#hexcode"
  },
  "cta_primary": "Primary call to action text",
  "cta_secondary": "Secondary CTA text",
  "social_proof": ["stat1", "testimonial snippet", "award"],
  "products_services": [
    {"name": "product name", "price": "price or null", "description": "brief desc"}
  ],
  "stripe_ready": true,
  "platforms_priority": ["linkedin", "instagram", "tiktok"]
}"""


class BrandExtractorAgent(BaseAgent):
    def __init__(self):
        super().__init__(max_iterations=3)
        api_key = os.environ.get("FIRECRAWL_API_KEY", "")
        api_url = os.environ.get("FIRECRAWL_API_URL", "")
        kwargs: dict = {"api_key": api_key} if api_key else {}
        if api_url:
            kwargs["api_url"] = api_url
        self.firecrawl = FirecrawlApp(**kwargs) if (api_key or api_url) else None

    async def run(self, task: dict) -> AgentOutput:
        url = task.get("url")
        description = task.get("description", "")

        scraped_content = ""
        if url and self.firecrawl:
            try:
                result = self.firecrawl.scrape_url(
                    url,
                    params={"formats": ["markdown"], "onlyMainContent": True},
                )
                scraped_content = result.get("markdown", "")[:6000]
            except Exception as e:
                scraped_content = f"[scrape failed: {e}]"
        elif url and not self.firecrawl:
            scraped_content = "[FIRECRAWL_API_KEY not set — add to .env for URL scraping]"

        prompt = f"""Extract brand kit from this business.

URL: {url or 'not provided'}
Description: {description or 'not provided'}
Website content:
{scraped_content}

Return complete JSON brand kit."""

        messages = [{"role": "user", "content": prompt}]
        raw = await self._acall(messages, SYSTEM)

        try:
            # extract JSON block if wrapped in markdown
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            brand_kit = json.loads(match.group() if match else raw)
        except Exception:
            brand_kit = {"raw": raw, "parse_error": True}

        return AgentOutput(
            status="success",
            output=brand_kit,
            next_action="creative_generator",
            confidence=0.92,
        )
