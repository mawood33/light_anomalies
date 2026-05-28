from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from . import models, routers
app = FastAPI(title="Nightlight Anomaly API", version="0.1.0", root_path="")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.db.Base.metadata.create_all(bind=models.db.engine)

app.include_router(routers.health.router, tags=["health"])
app.include_router(routers.sensors.router, prefix="/sensors", tags=["sensors"])
app.include_router(routers.events.router, prefix="/events", tags=["events"])
app.include_router(routers.stream.router, prefix="/stream", tags=["stream"])

@app.on_event("shutdown")
async def shutdown_event():
    await routers.stream.close_redis()
