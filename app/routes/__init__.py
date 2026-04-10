from fastapi import APIRouter

from app.routes.health import router as health_router
from app.routes.pet_health import router as pet_health_router

pet_router = APIRouter(prefix="/pet")
pet_router.include_router(health_router)
pet_router.include_router(pet_health_router)
