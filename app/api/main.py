from fastapi import APIRouter
from app.api.routes import simulations

api_router = APIRouter()
api_router.include_router(simulations.router)
