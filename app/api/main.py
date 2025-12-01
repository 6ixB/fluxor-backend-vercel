from fastapi import APIRouter

from app.api.routes import health, simulations

api_router = APIRouter()
api_router.include_router(simulations.router)
api_router.include_router(health.router)
