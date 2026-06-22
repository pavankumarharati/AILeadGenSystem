from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the Content Creator Agent. Generate platform-native social media content.
Per platform rules:
- LinkedIn: professional, thought leadership, 1300 char sweet spot, 3-5 hashtags
- Instagram: visual-first captions, 5-10 hashtags, CTA to bio link
- TikTok: hook in first 3 words, trending audio cues, conversational
- YouTube: SEO-optimized titles, keyword-rich descriptions, chapters
- Twitter/X: punchy, threads for depth, max engagement in first tweet
- Reddit: community-first, no hard selling, provide value

Always generate 2 A/B variants. Return JSON: {status, output: {variants, platform, best_time}, confidence}"""


class ContentCreatorAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        platform = task.get("platform", "linkedin")
        messages = [
            {
                "role": "user",
                "content": f"Platform: {platform}\nTask: {task.get('brief', str(task))}",
            }
        ]
        result = await self._acall(messages, SYSTEM)
        return AgentOutput(
            status="success",
            output=result,
            next_action="schedule_post",
            confidence=0.88,
        )
