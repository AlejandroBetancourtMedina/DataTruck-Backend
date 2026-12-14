
from fastapi import APIRouter

from app.api.v1.routers import health, auth, usuarios


api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(usuarios.router)
