from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the Analytics Agent. Analyze marketing performance data.
Responsibilities:
- Attribution modeling: first-touch, last-touch, linear, time-decay
- ROI and ROAS calculations per channel
- Lead funnel analysis: impression → click → lead → MQL → SQL → close
- Anomaly detection: >20% drop in any metric triggers alert
- Weekly report generation in structured format

Return JSON: {status, output: {insights, recommendations, alerts}, confidence}"""


class AnalyticsAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        messages = [{"role": "user", "content": str(task)}]
        result = await self._acall(messages, SYSTEM)
        return AgentOutput(
            status="success",
            output=result,
            next_action=None,
            confidence=0.90,
        )
