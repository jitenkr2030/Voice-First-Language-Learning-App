"""
Lesson service
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func

from ..core.config import settings
from ..models.database import User, Lesson, LessonProgress, UserProgress
from ..services.llm_service import LLMService

class LessonService:
    """Service for lesson management"""
    
    def __init__(self):
        self.llm_service = LLMService()
    
    def verify_token(self, token: str) -> str:
        """Verify JWT token (simplified for demo)"""
        return "demo_user_id"
    
    async def get_lessons(
        self, 
        user_id: str, 
        difficulty: Optional[str] = None,
        topic: Optional[str] = None,
        lesson_type: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
        db: Session = None
    ) -> List[Dict[str, Any]]:
        """Get available lessons"""
        query = db.query(Lesson).filter(Lesson.is_active == True)
        
        if difficulty:
            query = query.filter(Lesson.difficulty == difficulty)
        if topic:
            query = query.filter(Lesson.topic.contains(topic))
        if lesson_type:
            query = query.filter(Lesson.lesson_type == lesson_type)
        
        lessons = query.order_by(desc(Lesson.created_at)).offset(offset).limit(limit).all()
        
        return [self.format_lesson_response(lesson) for lesson in lessons]
    
    async def get_lesson(
        self, 
        user_id: str, 
        lesson_id: str, 
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """Get lesson details"""
        lesson = db.query(Lesson).filter(
            and_(
                Lesson.id == lesson_id,
                Lesson.is_active == True
            )
        ).first()
        
        if not lesson:
            return None
        
        return self.format_lesson_response(lesson)
    
    async def generate_lesson(
        self, 
        user_id: str, 
        request: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Generate a custom lesson using AI"""
        lesson_data = await self.llm_service.generate_lesson(
            topic=request.get("topic"),
            difficulty=request.get("difficulty"),
            lesson_type=request.get("lesson_type"),
            duration=request.get("duration"),
            specific_goals=request.get("specific_goals")
        )
        
        # Save lesson to database
        lesson = Lesson(
            id=lesson_data["id"],
            title=lesson_data["title"],
            description=lesson_data["description"],
            content=lesson_data["content"],
            topic=lesson_data["topic"],
            difficulty=lesson_data["difficulty"],
            lesson_type=lesson_data["lesson_type"],
            duration_minutes=lesson_data.get("duration_minutes", 30),
            created_by=user_id,
            created_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(lesson)
        db.commit()
        db.refresh(lesson)
        
        return self.format_lesson_response(lesson)
    
    async def start_lesson(
        self, 
        user_id: str, 
        lesson_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Start a lesson"""
        # Check if lesson exists
        lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
        if not lesson:
            raise ValueError("Lesson not found")
        
        # Check if progress already exists
        existing_progress = db.query(LessonProgress).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.lesson_id == lesson_id,
                LessonProgress.status != "completed"
            )
        ).first()
        
        if existing_progress:
            return self.format_progress_response(existing_progress)
        
        # Create new progress record
        progress = LessonProgress(
            id=f"progress_{datetime.utcnow().timestamp()}",
            user_id=user_id,
            lesson_id=lesson_id,
            status="in_progress",
            started_at=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        
        db.add(progress)
        db.commit()
        db.refresh(progress)
        
        return self.format_progress_response(progress)
    
    async def complete_lesson(
        self, 
        user_id: str, 
        lesson_id: str, 
        score: Optional[float] = None,
        time_spent: Optional[int] = None,
        db: Session = None
    ) -> Dict[str, Any]:
        """Complete a lesson"""
        progress = db.query(LessonProgress).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.lesson_id == lesson_id,
                LessonProgress.status == "in_progress"
            )
        ).first()
        
        if not progress:
            raise ValueError("Lesson not started")
        
        # Update progress
        progress.status = "completed"
        progress.completed_at = datetime.utcnow()
        progress.score = score
        progress.time_spent_minutes = time_spent
        
        db.commit()
        
        # Update user progress statistics
        await self.update_user_progress_stats(user_id, db)
        
        return self.format_progress_response(progress)
    
    async def get_lesson_progress(
        self, 
        user_id: str, 
        lesson_id: str, 
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """Get lesson progress"""
        progress = db.query(LessonProgress).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.lesson_id == lesson_id
            )
        ).first()
        
        if not progress:
            return None
        
        return self.format_progress_response(progress)
    
    async def get_progress_history(
        self, 
        user_id: str, 
        lesson_id: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
        db: Session = None
    ) -> List[Dict[str, Any]]:
        """Get lesson progress history"""
        query = db.query(LessonProgress).filter(LessonProgress.user_id == user_id)
        
        if lesson_id:
            query = query.filter(LessonProgress.lesson_id == lesson_id)
        
        progress_history = query.order_by(desc(LessonProgress.created_at)).offset(offset).limit(limit).all()
        
        return [self.format_progress_response(progress) for progress in progress_history]
    
    async def get_user_statistics(
        self, 
        user_id: str, 
        time_range: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get lesson statistics"""
        # Calculate date range
        end_date = datetime.utcnow()
        if time_range == "7d":
            start_date = end_date - timedelta(days=7)
        elif time_range == "30d":
            start_date = end_date - timedelta(days=30)
        elif time_range == "90d":
            start_date = end_date - timedelta(days=90)
        else:
            start_date = end_date - timedelta(days=30)
        
        # Get completed lessons in time range
        completed_lessons = db.query(LessonProgress).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed",
                LessonProgress.completed_at >= start_date
            )
        ).all()
        
        # Calculate statistics
        total_lessons = len(completed_lessons)
        total_time_spent = sum(lesson.time_spent_minutes or 0 for lesson in completed_lessons)
        average_score = sum(lesson.score or 0 for lesson in completed_lessons) / total_lessons if total_lessons > 0 else 0
        
        # Get lessons by difficulty
        difficulty_stats = {}
        for lesson in completed_lessons:
            lesson_obj = db.query(Lesson).filter(Lesson.id == lesson.lesson_id).first()
            if lesson_obj:
                difficulty = lesson_obj.difficulty
                if difficulty not in difficulty_stats:
                    difficulty_stats[difficulty] = 0
                difficulty_stats[difficulty] += 1
        
        return {
            "total_lessons_completed": total_lessons,
            "total_time_spent_minutes": total_time_spent,
            "average_score": round(average_score, 2),
            "lessons_by_difficulty": difficulty_stats,
            "streak_days": await self.calculate_learning_streak(user_id, db),
            "improvement_trend": "stable"  # Could be calculated from historical data
        }
    
    async def get_recommended_lessons(
        self, 
        user_id: str, 
        limit: int, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get AI-recommended lessons for user"""
        # Get user's completed lessons
        completed_lesson_ids = db.query(LessonProgress.lesson_id).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed"
            )
        ).all()
        completed_ids = [id[0] for id in completed_lesson_ids]
        
        # Get user progress statistics
        user_stats = await self.get_user_statistics(user_id, "30d", db)
        
        # Get lessons not yet completed
        query = db.query(Lesson).filter(
            and_(
                Lesson.is_active == True,
                ~Lesson.id.in_(completed_ids) if completed_ids else True
            )
        )
        
        # Recommend based on user's level
        if user_stats.get("average_score", 0) < 60:
            # Recommend easier lessons
            query = query.filter(Lesson.difficulty.in_(["beginner", "elementary"]))
        elif user_stats.get("average_score", 0) > 80:
            # Recommend harder lessons
            query = query.filter(Lesson.difficulty.in_(["intermediate", "advanced"]))
        
        lessons = query.order_by(desc(Lesson.created_at)).limit(limit).all()
        
        return [self.format_lesson_response(lesson) for lesson in lessons]
    
    async def get_available_topics(self) -> List[Dict[str, str]]:
        """Get available lesson topics"""
        topics = [
            {"id": "daily_conversation", "name": "Daily Conversation", "description": "Everyday English conversations"},
            {"id": "business_english", "name": "Business English", "description": "Professional communication skills"},
            {"id": "travel_english", "name": "Travel English", "description": "English for travelers"},
            {"id": "academic_english", "name": "Academic English", "description": "English for academic purposes"},
            {"id": "pronunciation", "name": "Pronunciation", "description": "Focus on pronunciation and phonetics"},
            {"id": "grammar", "name": "Grammar", "description": "English grammar exercises"},
            {"id": "vocabulary", "name": "Vocabulary", "description": "Expand your English vocabulary"},
            {"id": "listening", "name": "Listening", "description": "Improve listening comprehension"},
            {"id": "speaking", "name": "Speaking", "description": "Practice speaking skills"},
            {"id": "writing", "name": "Writing", "description": "English writing practice"}
        ]
        
        return topics
    
    async def submit_feedback(
        self, 
        user_id: str, 
        lesson_id: str, 
        feedback_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Submit feedback for a lesson"""
        # In production, you would store feedback in a separate table
        # For now, just return success
        return {
            "success": True,
            "message": "Feedback submitted successfully",
            "feedback_id": f"feedback_{datetime.utcnow().timestamp()}"
        }
    
    async def get_daily_story(
        self, 
        user_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get daily story lesson"""
        # Generate daily story using AI
        story_data = await self.llm_service.generate_daily_story()
        
        # Check if daily story already exists for today
        today = datetime.utcnow().date()
        existing_story = db.query(Lesson).filter(
            and_(
                Lesson.lesson_type == "daily_story",
                func.date(Lesson.created_at) == today
            )
        ).first()
        
        if existing_story:
            return self.format_lesson_response(existing_story)
        
        # Create new daily story
        story = Lesson(
            id=story_data["id"],
            title=story_data["title"],
            description=story_data["description"],
            content=story_data["content"],
            topic="daily_story",
            difficulty=story_data.get("difficulty", "intermediate"),
            lesson_type="daily_story",
            duration_minutes=story_data.get("duration_minutes", 15),
            created_by="system",
            created_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(story)
        db.commit()
        db.refresh(story)
        
        return self.format_lesson_response(story)
    
    async def submit_practice_exercise(
        self, 
        user_id: str, 
        exercise_id: str, 
        exercise_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Submit practice exercise answer"""
        # In production, evaluate the exercise and provide feedback
        # For now, return a simple response
        return {
            "success": True,
            "score": 85.0,
            "feedback": "Good job! Your answer shows understanding of the concept.",
            "correct_answers": exercise_data.get("correct_answers", []),
            "improvement_suggestions": ["Practice more similar exercises", "Review the grammar rules"]
        }
    
    async def update_user_progress_stats(self, user_id: str, db: Session) -> None:
        """Update user progress statistics"""
        # Calculate total lessons completed
        total_completed = db.query(func.count(LessonProgress.id)).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed"
            )
        ).scalar()
        
        # Calculate total time spent
        total_time = db.query(func.sum(LessonProgress.time_spent_minutes)).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed"
            )
        ).scalar() or 0
        
        # Calculate average score
        avg_score = db.query(func.avg(LessonProgress.score)).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed",
                LessonProgress.score.isnot(None)
            )
        ).scalar() or 0
        
        # Update or create user progress record
        user_progress = db.query(UserProgress).filter(
            UserProgress.user_id == user_id
        ).first()
        
        if not user_progress:
            user_progress = UserProgress(
                id=f"progress_{user_id}_{datetime.utcnow().timestamp()}",
                user_id=user_id,
                total_lessons_completed=total_completed,
                total_time_spent_minutes=total_time,
                average_score=round(avg_score, 2),
                updated_at=datetime.utcnow()
            )
            db.add(user_progress)
        else:
            user_progress.total_lessons_completed = total_completed
            user_progress.total_time_spent_minutes = total_time
            user_progress.average_score = round(avg_score, 2)
            user_progress.updated_at = datetime.utcnow()
        
        db.commit()
    
    async def calculate_learning_streak(self, user_id: str, db: Session) -> int:
        """Calculate current learning streak"""
        # Get all completed lessons ordered by completion date
        completed_lessons = db.query(LessonProgress).filter(
            and_(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed"
            )
        ).order_by(desc(LessonProgress.completed_at)).all()
        
        if not completed_lessons:
            return 0
        
        streak = 0
        current_date = datetime.utcnow().date()
        
        for lesson in completed_lessons:
            lesson_date = lesson.completed_at.date()
            
            if lesson_date == current_date:
                streak += 1
                current_date = current_date - timedelta(days=1)
            elif lesson_date == current_date + timedelta(days=1):
                streak += 1
                current_date = current_date - timedelta(days=1)
            else:
                break
        
        return streak
    
    def format_lesson_response(self, lesson: Lesson) -> Dict[str, Any]:
        """Format lesson for API response"""
        return {
            "id": lesson.id,
            "title": lesson.title,
            "description": lesson.description,
            "topic": lesson.topic,
            "difficulty": lesson.difficulty,
            "lesson_type": lesson.lesson_type,
            "duration_minutes": lesson.duration_minutes,
            "content": lesson.content,
            "created_at": lesson.created_at.isoformat() if lesson.created_at else None,
            "is_active": lesson.is_active
        }
    
    def format_progress_response(self, progress: LessonProgress) -> Dict[str, Any]:
        """Format progress for API response"""
        return {
            "id": progress.id,
            "user_id": progress.user_id,
            "lesson_id": progress.lesson_id,
            "status": progress.status,
            "score": progress.score,
            "time_spent_minutes": progress.time_spent_minutes,
            "started_at": progress.started_at.isoformat() if progress.started_at else None,
            "completed_at": progress.completed_at.isoformat() if progress.completed_at else None,
            "created_at": progress.created_at.isoformat() if progress.created_at else None
        }