from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime

class EventOut(BaseModel):
    id: int
    start_ts: datetime
    end_ts: Optional[datetime]
    score: float
    type: Optional[str]
    geojson: Dict
    class Config:
        orm_mode = True
