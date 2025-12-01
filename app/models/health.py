from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class HealthResponseEntity(BaseModel):
    status: Literal["ok"]
    timestamp: datetime | None = None
