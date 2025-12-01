import datetime

from fastapi import APIRouter

from app.models.health import HealthResponseEntity

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponseEntity)
async def health_check():
    health_response = HealthResponseEntity(
        status="ok", timestamp=datetime.datetime.now(datetime.timezone.utc)
    )

    return health_response
