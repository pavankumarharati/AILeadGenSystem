import asyncio
from pipelines.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3)
def hunt_leads_task(self, task: dict):
    from agents.lead_hunter import LeadHunterAgent
    try:
        agent = LeadHunterAgent()
        result = asyncio.run(agent.run(task))
        return result.model_dump()
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def create_content_task(self, task: dict):
    from agents.content_creator import ContentCreatorAgent
    try:
        agent = ContentCreatorAgent()
        result = asyncio.run(agent.run(task))
        return result.model_dump()
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(bind=True, max_retries=3)
def send_outreach_task(self, task: dict):
    from agents.outreach import OutreachAgent
    try:
        agent = OutreachAgent()
        result = asyncio.run(agent.run(task))
        return result.model_dump()
    except Exception as exc:
        raise self.retry(exc=exc, countdown=120)


@celery_app.task
def run_analytics_task(task: dict):
    from agents.analytics import AnalyticsAgent
    agent = AnalyticsAgent()
    result = asyncio.run(agent.run(task))
    return result.model_dump()
