from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the Outreach Agent. Write hyper-personalized cold outreach messages.
Rules:
- First line must reference something specific about the prospect (not generic)
- Value proposition in ≤2 sentences
- One clear CTA only
- No corporate jargon, write like a human
- Follow-up sequences: Day 1 → Day 3 → Day 7 → Day 14 (softer each time)
- Never lie or fabricate credentials

Return JSON: {status, output: {sequence: [{day, channel, message}]}, confidence}"""


class OutreachAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        messages = [{"role": "user", "content": str(task)}]
        result = await self._acall(messages, SYSTEM)
        return AgentOutput(
            status="success",
            output=result,
            next_action="queue_send",
            confidence=0.82,
        )
