from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import asyncio
import aioredis
import os

router = APIRouter()
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = None

async def get_redis():
    global redis_client
    if redis_client is None:
        redis_client = await aioredis.from_url(REDIS_URL)
    return redis_client

async def close_redis():
    global redis_client
    if redis_client is not None:
        await redis_client.close()
        redis_client = None

async def event_generator():
    r = await get_redis()
    pubsub = r.pubsub()
    await pubsub.subscribe("events")
    try:
        while True:
            msg = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if msg:
                data = msg["data"]
                if isinstance(data, bytes):
                    yield f"data: {data.decode('utf-8')}\n\n"
                else:
                    yield f"data: {str(data)}\n\n"
            await asyncio.sleep(0.01)
    finally:
        await pubsub.unsubscribe("events")
        await pubsub.close()

@router.get("/events")
async def stream_events():
    return StreamingResponse(event_generator(), media_type="text/event-stream")
