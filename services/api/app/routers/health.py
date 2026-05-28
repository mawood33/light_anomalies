import os

import aioredis
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from ..models.db import engine

router = APIRouter()
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")


@router.get("/health")
def health():
    """Liveness: process is up."""
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness():
    """Readiness: database and Redis are reachable."""
    checks = {"database": False, "redis": False}

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        checks["database"] = True
    except Exception:
        pass

    try:
        redis = await aioredis.from_url(REDIS_URL)
        try:
            await redis.ping()
            checks["redis"] = True
        finally:
            await redis.close()
    except Exception:
        pass

    ready = all(checks.values())
    body = {
        "status": "ready" if ready else "not_ready",
        "checks": checks,
    }
    return JSONResponse(status_code=200 if ready else 503, content=body)
