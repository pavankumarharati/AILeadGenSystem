import asyncio
import os
import time

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from slowapi import Limiter
from slowapi.util import get_remote_address

from db.session import engine

router = APIRouter(tags=["health"])
limiter = Limiter(key_func=get_remote_address)

_START_TIME = time.time()


async def _check_db() -> str:
    try:
        async with engine.begin() as conn:
            await asyncio.wait_for(conn.execute(text("SELECT 1")), timeout=2.0)
        return "ok"
    except Exception as e:
        return f"error: {type(e).__name__}: {e}"


async def _check_redis() -> str:
    try:
        import redis.asyncio as aioredis

        url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
        r = aioredis.from_url(url, socket_connect_timeout=2, socket_timeout=2)
        await asyncio.wait_for(r.ping(), timeout=2.0)
        await r.aclose()
        return "ok"
    except Exception as e:
        return f"error: {type(e).__name__}: {e}"


@router.get("/health")
@limiter.limit("120/minute")
async def health(request: Request):
    db_status, redis_status = await asyncio.gather(
        _check_db(), _check_redis()
    )
    checks = {"db": db_status, "redis": redis_status}
    all_ok = all(v == "ok" for v in checks.values())

    return JSONResponse(
        status_code=200 if all_ok else 503,
        content={
            "status": "ok" if all_ok else "degraded",
            "version": "0.4.0",
            "uptime_s": int(time.time() - _START_TIME),
            "checks": checks,
        },
    )


@router.get("/health/live")
async def liveness():
    return {"status": "ok", "version": "0.4.0", "uptime_s": int(time.time() - _START_TIME)}


@router.get("/health/ready")
@limiter.limit("120/minute")
async def readiness(request: Request):
    return await health(request)
