from pydantic import BaseModel
from typing import Literal
from datetime import datetime


class HealthResponseEntity(BaseModel):
    status: Literal["ok"]
    timestamp: datetime | None = None
