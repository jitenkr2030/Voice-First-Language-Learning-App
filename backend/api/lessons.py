"""
Lessons API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from ..core.config import settings
from ..models.database import User, Lesson, LessonProgress, UserProgress
from ..database.connection import get_db
from ..services.lesson_service import LessonService
from ..services.progress_service import ProgressService
from ..schemas.lesson import (
    LessonRequest, LessonResponse, LessonProgressResponse,
    LessonStatsResponse
)
from ..schemas.progress import ProgressStatsResponse

router = APIRouter(prefix="/lessons", tags=["lessons"])
security = HTTPBearer()
lesson_service = LessonService()
progress_service = ProgressService()

@router.get("/", response_model=List[LessonResponse])
async def get_lessons(
    difficulty: Optional[str] = None,
    topic: Optional[str] = None,
    lesson_type: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get available lessons"""
    user_id = lesson_service.verify_token(credentials.credentials)
    lessons = await lesson_service.get_lessons(
        user_id, difficulty, topic, lesson_type, limit, offset, db
    )
    return lessons

@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(
    lesson_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get lesson details"""
    user_id = lesson_service.verify_token(credentials.credentials)
    lesson = await lesson_service.get_lesson(user_id, lesson_id, db)
    
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    return lesson

@router.post("/generate", response_model=LessonResponse)
async def generate_lesson(
    request: LessonRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Generate a custom lesson using AI"""
    user_id = lesson_service.verify_token(credentials.credentials)
    lesson = await lesson_service.generate_lesson(user_id, request, db)
    return lesson

@router.post("/{lesson_id}/start")
async def start_lesson(
    lesson_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Start a lesson"""
    user_id = lesson_service.verify_token(credentials.credentials)
    progress = await lesson_service.start_lesson(user_id, lesson_id, db)
    return progress

@router.post("/{lesson_id}/complete")
async def complete_lesson(
    lesson_id: str,
    score: Optional[float] = None,
    time_spent: Optional[int] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Complete a lesson"""
    user_id = lesson_service.verify_token(credentials.credentials)
    result = await lesson_service.complete_lesson(
        user_id, lesson_id, score, time_spent, db
    )
    return result

@router.get("/{lesson_id}/progress", response_model=LessonProgressResponse)
async def get_lesson_progress(
    lesson_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get lesson progress"""
    user_id = lesson_service.verify_token(credentials.credentials)
    progress = await lesson_service.get_lesson_progress(user_id, lesson_id, db)
    return progress

@router.get("/progress/history", response_model=List[LessonProgressResponse])
async def get_lesson_progress_history(
    lesson_id: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get lesson progress history"""
    user_id = lesson_service.verify_token(credentials.credentials)
    progress_history = await lesson_service.get_progress_history(
        user_id, lesson_id, limit, offset, db
    )
    return progress_history

@router.get("/statistics", response_model=LessonStatsResponse)
async def get_lesson_statistics(
    time_range: str = "30d",
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get lesson statistics"""
    user_id = lesson_service.verify_token(credentials.credentials)
    stats = await lesson_service.get_user_statistics(user_id, time_range, db)
    return stats

@router.get("/recommended", response_model=List[LessonResponse])
async def get_recommended_lessons(
    limit: int = 10,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get AI-recommended lessons for user"""
    user_id = lesson_service.verify_token(credentials.credentials)
    recommendations = await lesson_service.get_recommended_lessons(
        user_id, limit, db
    )
    return recommendations

@router.get("/topics", response_model=List[dict])
async def get_available_topics(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get available lesson topics"""
    topics = await lesson_service.get_available_topics()
    return topics

@router.get("/difficulties", response_model=List[str])
async def get_available_difficulties(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get available difficulty levels"""
    difficulties = ["beginner", "intermediate", "advanced"]
    return difficulties

@router.post("/{lesson_id}/feedback")
async def submit_lesson_feedback(
    lesson_id: str,
    feedback_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Submit feedback for a lesson"""
    user_id = lesson_service.verify_token(credentials.credentials)
    result = await lesson_service.submit_feedback(
        user_id, lesson_id, feedback_data, db
    )
    return result

@router.get("/daily-story", response_model=LessonResponse)
async def get_daily_story(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get daily story lesson"""
    user_id = lesson_service.verify_token(credentials.credentials)
    story = await lesson_service.get_daily_story(user_id, db)
    return story

@router.post("/practice/{exercise_id}")
async def submit_practice_exercise(
    exercise_id: str,
    exercise_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Submit practice exercise answer"""
    user_id = lesson_service.verify_token(credentials.credentials)
    result = await lesson_service.submit_practice_exercise(
        user_id, exercise_id, exercise_data, db
    )
    return result