from __future__ import annotations
import json
import re
from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the Creative Generator Agent for an AI marketing platform.
Given a brand kit, generate a complete creative package.
Output ONLY valid JSON with this schema:

{
  "social_posts": {
    "linkedin": [
      {"variant": "A", "hook": "...", "body": "...", "cta": "...", "hashtags": ["tag1"], "best_time": "Tue 10am"},
      {"variant": "B", "hook": "...", "body": "...", "cta": "...", "hashtags": ["tag1"], "best_time": "Thu 9am"}
    ],
    "instagram": [
      {"variant": "A", "caption": "...", "hashtags": ["tag1"], "visual_direction": "...", "best_time": "Mon 7pm"},
      {"variant": "B", "caption": "...", "hashtags": ["tag1"], "visual_direction": "...", "best_time": "Wed 6pm"}
    ],
    "tiktok": [
      {"variant": "A", "hook_3s": "First 3 words hook", "script": "...", "trending_sound_type": "upbeat|emotional|viral", "best_time": "Fri 7pm"},
      {"variant": "B", "hook_3s": "...", "script": "...", "trending_sound_type": "...", "best_time": "Sat 8pm"}
    ],
    "twitter": [
      {"variant": "A", "tweet": "...", "thread": ["tweet1", "tweet2"], "best_time": "Mon 9am"},
      {"variant": "B", "tweet": "...", "thread": ["tweet1"], "best_time": "Wed 8am"}
    ]
  },
  "ad_creatives": {
    "meta": [
      {
        "format": "single_image|carousel|video",
        "headline": "...",
        "primary_text": "...",
        "description": "...",
        "cta_button": "Learn More|Shop Now|Sign Up|Get Quote",
        "visual_brief": "Detailed visual direction for designer/AI image gen",
        "audience_segment": "cold|warm|retargeting"
      }
    ],
    "google": [
      {
        "type": "search|display|pmax",
        "headlines": ["h1", "h2", "h3"],
        "descriptions": ["d1", "d2"],
        "keywords": ["kw1", "kw2", "kw3"],
        "negative_keywords": ["nkw1"]
      }
    ],
    "linkedin": [
      {
        "format": "sponsored_content|message_ad|dynamic_ad",
        "headline": "...",
        "intro_text": "...",
        "cta": "...",
        "visual_brief": "..."
      }
    ],
    "tiktok": [
      {
        "format": "in_feed|topview|branded_hashtag",
        "hook_3s": "...",
        "script": "...",
        "visual_brief": "...",
        "cta": "..."
      }
    ]
  },
  "ugc_video_briefs": [
    {
      "title": "...",
      "duration_seconds": 30,
      "persona": "founder|customer|expert",
      "hook": "Opening line to camera",
      "key_points": ["point1", "point2", "point3"],
      "cta": "...",
      "style": "testimonial|tutorial|day_in_life|unboxing",
      "platform": "tiktok|instagram|youtube_shorts"
    }
  ],
  "email_subject_lines": [
    {"subject": "...", "preview_text": "...", "type": "cold|nurture|promo"}
  ]
}

Rules:
- Every asset must use the brand voice and colors described
- No generic copy — reference specific pain points and differentiators
- Hook must stop the scroll in first 3 words/seconds
- All CTAs must be action verbs, not "click here"
"""


class CreativeGeneratorAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        brand_kit = task.get("brand_kit", task)
        platforms = task.get("platforms", ["linkedin", "instagram", "tiktok", "twitter"])

        prompt = f"""Generate a complete creative package for this brand.

Brand Kit:
{json.dumps(brand_kit, indent=2)}

Target platforms: {', '.join(platforms)}

Generate 2 A/B variants per platform post.
Generate 1 ad creative per ad platform.
Generate 2 UGC video briefs.
All copy must reflect the brand voice and speak directly to their target audience's pain points."""

        messages = [{"role": "user", "content": prompt}]
        raw = await self._acall(messages, SYSTEM)

        try:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            creatives = json.loads(match.group() if match else raw)
        except Exception:
            creatives = {"raw": raw, "parse_error": True}

        return AgentOutput(
            status="success",
            output=creatives,
            next_action="landing_page_builder",
            confidence=0.88,
        )
