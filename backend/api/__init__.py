"""
API router initialization
"""
from fastapi import APIRouter

from .auth import router as auth_router
from .roleplay import router as roleplay_router
from .speech import router as speech_router
from .lessons import router as lessons_router
from .progress import router as progress_router
from .institute import router as institute_router

# Main API router
api_router = APIRouter(prefix="/api")

# Include all sub-routers
api_router.include_router(auth_router)
api_router.include_router(roleplay_router)
api_router.include_router(speech_router)
api_router.include_router(lessons_router)
api_router.include_router(progress_router)
api_router.include_router(institute_router)