#!/usr/bin/env python3
import asyncio, os, json
import aioredis
REDIS_URL = os.getenv("REDIS_URL","redis://localhost:6379/0")

async def main():
    r = await aioredis.from_url(REDIS_URL)
    pub = r.pubsub()
    await pub.subscribe("events")
    print("Subscribed to events")
    try:
        while True:
            msg = await pub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if msg and msg.get("data"):
                data = msg["data"]
                if isinstance(data, bytes):
                    print("EVENT:", json.loads(data.decode()))
                else:
                    print("EVENT:", data)
            await asyncio.sleep(0.1)
    finally:
        await pub.unsubscribe("events")
        await pub.close()

if __name__ == "__main__":
    asyncio.run(main())
