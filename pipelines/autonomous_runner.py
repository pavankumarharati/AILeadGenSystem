"""
Autonomous goal-oriented runner.

Given a goal (VibizState), keeps running until:
  - All steps complete (status=complete)
  - Max retries exceeded (status=failed)
  - Each failed step retried with exponential backoff before giving up

Writes live progress to Postgres job row after every step.
"""
from __future__ import annotations
import asyncio
import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from pipelines.vibiz_flow import run_vibiz, VibizState

log = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAYS = [2, 8, 30]  # seconds between retries per attempt


async def run_autonomous(
    *,
    job_id: str,
    url: str,
    description: str,
    budget_usd: float,
    platforms: list[str],
    owner_email: str,
    workspace_id: str,
    db_session_factory,  # callable → AsyncSession
) -> dict:
    """
    Runs the full Vibiz pipeline autonomously.
    Retries failed steps up to MAX_RETRIES times.
    Persists live state to Postgres after every step.
    Returns final state dict.
    """
    attempt = 0
    last_error = ""

    while attempt <= MAX_RETRIES:
        if attempt > 0:
            delay = RETRY_DELAYS[min(attempt - 1, len(RETRY_DELAYS) - 1)]
            log.warning(f"[job={job_id}] Retry {attempt}/{MAX_RETRIES} in {delay}s. Last error: {last_error}")
            await _update_job(db_session_factory, job_id, {"status": "retrying", "retry_count": str(attempt)})
            await asyncio.sleep(delay)

        try:
            result = await run_vibiz(
                url=url,
                description=description,
                budget_usd=budget_usd,
                platforms=platforms,
                owner_email=owner_email,
                workspace_id=workspace_id,
                job_id=job_id,
                on_step_complete=lambda step, state: asyncio.create_task(
                    _update_job(db_session_factory, job_id, {
                        "current_step": state.get("current_step", step),
                        "completed_steps": state.get("completed_steps", []),
                        "brand_kit": state.get("brand_kit", {}),
                        "creatives": state.get("creatives", {}),
                        "landing_page": state.get("landing_page", {}),
                        "campaigns": state.get("campaigns", {}),
                        "schedule": state.get("schedule", {}),
                        "errors": state.get("errors", []),
                    })
                ),
            )

            if result.get("errors") or result.get("status") in {"failed", "partial"}:
                raise RuntimeError("; ".join(result.get("errors") or ["Pipeline returned partial result"]))

            # success
            await _update_job(db_session_factory, job_id, {
                "status": "complete",
                "current_step": "done",
                "completed_steps": result.get("completed_steps", []),
                "brand_kit": result.get("brand_kit", {}),
                "creatives": result.get("creatives", {}),
                "landing_page": result.get("landing_page", {}),
                "campaigns": result.get("campaigns", {}),
                "schedule": result.get("schedule", {}),
                "errors": result.get("errors", []),
            })
            return result

        except Exception as e:
            last_error = str(e)
            log.error(f"[job={job_id}] attempt {attempt} failed: {e}")
            attempt += 1

    # exhausted retries
    await _update_job(db_session_factory, job_id, {
        "status": "failed",
        "errors": [f"Failed after {MAX_RETRIES} retries. Last error: {last_error}"],
    })
    return {"status": "failed", "error": last_error}


async def _update_job(db_session_factory, job_id: str, fields: dict):
    """Write partial state to Postgres job row."""
    try:
        from sqlalchemy import update as sa_update
        import uuid as _uuid
        from models.job import Job

        async with db_session_factory() as session:
            await session.execute(
                sa_update(Job)
                .where(Job.id == _uuid.UUID(job_id))
                .values(**fields)
            )
            await session.commit()
    except Exception as e:
        log.warning(f"[job={job_id}] DB update failed (non-fatal): {e}")
