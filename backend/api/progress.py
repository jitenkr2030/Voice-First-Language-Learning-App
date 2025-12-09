"""
Progress API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from ..core.config import settings
from ..models.database import User, Institute, Student, Progress, UserProgress
from ..database.connection import get_db
from ..services.progress_service import ProgressService
from ..schemas.progress import (
    ProgressStatsResponse, UserProgressResponse,
    DailyProgressResponse, WeeklyProgressResponse,
    SkillProgressResponse, AchievementResponse
)

router = APIRouter(prefix="/progress", tags=["progress"])
security = HTTPBearer()
progress_service = ProgressService()

@router.get("/overview", response_model=ProgressStatsResponse)
async def get_progress_overview(
    time_range: str = Query("30d", description="Time range: 7d, 30d, 90d, 1y"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get comprehensive progress overview"""
    user_id = progress_service.verify_token(credentials.credentials)
    stats = await progress_service.get_progress_overview(user_id, time_range, db)
    return stats

@router.get("/daily", response_model=List[DailyProgressResponse])
async def get_daily_progress(
    days: int = Query(30, ge=1, le=365),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get daily progress for the last N days"""
    user_id = progress_service.verify_token(credentials.credentials)
    daily_progress = await progress_service.get_daily_progress(user_id, days, db)
    return daily_progress

@router.get("/weekly", response_model=List[WeeklyProgressResponse])
async def get_weekly_progress(
    weeks: int = Query(12, ge=1, le=52),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get weekly progress for the last N weeks"""
    user_id = progress_service.verify_token(credentials.credentials)
    weekly_progress = await progress_service.get_weekly_progress(user_id, weeks, db)
    return weekly_progress

@router.get("/skills", response_model=List[SkillProgressResponse])
async def get_skill_progress(
    skills: Optional[List[str]] = Query(None, description="Specific skills to track"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get skill-specific progress"""
    user_id = progress_service.verify_token(credentials.credentials)
    skill_progress = await progress_service.get_skill_progress(
        user_id, skills, db
    )
    return skill_progress

@router.get("/achievements", response_model=List[AchievementResponse])
async def get_achievements(
    include_unlocked: bool = Query(True),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user achievements and badges"""
    user_id = progress_service.verify_token(credentials.credentials)
    achievements = await progress_service.get_achievements(
        user_id, include_unlocked, db
    )
    return achievements

@router.get("/streak")
async def get_learning_streak(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get current learning streak"""
    user_id = progress_service.verify_token(credentials.credentials)
    streak = await progress_service.get_learning_streak(user_id, db)
    return streak

@router.get("/goals", response_model=List[dict])
async def get_learning_goals(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user's learning goals"""
    user_id = progress_service.verify_token(credentials.credentials)
    goals = await progress_service.get_learning_goals(user_id, db)
    return goals

@router.post("/goals")
async def set_learning_goals(
    goals_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Set or update learning goals"""
    user_id = progress_service.verify_token(credentials.credentials)
    result = await progress_service.set_learning_goals(
        user_id, goals_data, db
    )
    return result

@router.get("/leaderboard")
async def get_leaderboard(
    category: str = Query("points", description="points, streak, lessons"),
    limit: int = Query(10, ge=1, le=100),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get leaderboard for competition"""
    user_id = progress_service.verify_token(credentials.credentials)
    leaderboard = await progress_service.get_leaderboard(
        user_id, category, limit, db
    )
    return leaderboard

@router.post("/activity")
async def log_learning_activity(
    activity_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Log learning activity"""
    user_id = progress_service.verify_token(credentials.credentials)
    result = await progress_service.log_activity(
        user_id, activity_data, db
    )
    return result

@router.get("/certificates", response_model=List[dict])
async def get_certificates(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user's earned certificates"""
    user_id = progress_service.verify_token(credentials.credentials)
    certificates = await progress_service.get_certificates(user_id, db)
    return certificates

@router.post("/certificates/{certificate_id}/generate")
async def generate_certificate(
    certificate_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Generate a new certificate"""
    user_id = progress_service.verify_token(credentials.credentials)
    certificate = await progress_service.generate_certificate(
        user_id, certificate_id, db
    )
    return certificate

# Institute-specific progress endpoints
@router.get("/class/{class_id}/overview")
async def get_class_progress_overview(
    class_id: str,
    time_range: str = Query("30d"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get class progress overview (for teachers)"""
    teacher_id = progress_service.verify_token(credentials.credentials)
    class_progress = await progress_service.get_class_progress_overview(
        teacher_id, class_id, time_range, db
    )
    return class_progress

@router.get("/student/{student_id}/progress")
async def get_student_detailed_progress(
    student_id: str,
    time_range: str = Query("30d"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get detailed progress for a specific student (for teachers)"""
    teacher_id = progress_service.verify_token(credentials.credentials)
    student_progress = await progress_service.get_student_detailed_progress(
        teacher_id, student_id, time_range, db
    )
    return student_progress

@router.post("/class/{class_id}/assignments")
async def create_assignment(
    class_id: str,
    assignment_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Create assignment for class (for teachers)"""
    teacher_id = progress_service.verify_token(credentials.credentials)
    assignment = await progress_service.create_assignment(
        teacher_id, class_id, assignment_data, db
    )
    return assignment

@router.get("/reports/detailed")
async def generate_detailed_report(
    student_id: Optional[str] = Query(None),
    class_id: Optional[str] = Query(None),
    time_range: str = Query("30d"),
    format: str = Query("json"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Generate detailed progress report"""
    user_id = progress_service.verify_token(credentials.credentials)
    report = await progress_service.generate_detailed_report(
        user_id, student_id, class_id, time_range, format, db
    )
    return report