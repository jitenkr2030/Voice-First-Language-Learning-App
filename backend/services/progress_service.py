"""
Progress service
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func, text

from ..core.config import settings
from ..models.database import User, Institute, Student, Progress, UserProgress, Achievement

class ProgressService:
    """Service for progress tracking and analytics"""
    
    def verify_token(self, token: str) -> str:
        """Verify JWT token (simplified for demo)"""
        return "demo_user_id"
    
    async def get_progress_overview(
        self, 
        user_id: str, 
        time_range: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get comprehensive progress overview"""
        # Calculate date range
        end_date = datetime.utcnow()
        if time_range == "7d":
            start_date = end_date - timedelta(days=7)
        elif time_range == "30d":
            start_date = end_date - timedelta(days=30)
        elif time_range == "90d":
            start_date = end_date - timedelta(days=90)
        else:
            start_date = end_date - timedelta(days=365)
        
        # Get learning activity stats
        activity_stats = await self.get_activity_statistics(user_id, start_date, end_date, db)
        
        # Get skill progress
        skill_progress = await self.get_skill_progress(user_id, None, db)
        
        # Get achievements
        achievements = await self.get_achievements(user_id, True, db)
        
        # Get learning streak
        streak = await self.get_learning_streak(user_id, db)
        
        # Get recent goals
        goals = await self.get_learning_goals(user_id, db)
        
        return {
            "activity_statistics": activity_stats,
            "skill_progress": skill_progress,
            "achievements": achievements,
            "learning_streak": streak,
            "goals": goals,
            "time_range": time_range,
            "period_start": start_date.isoformat(),
            "period_end": end_date.isoformat()
        }
    
    async def get_daily_progress(
        self, 
        user_id: str, 
        days: int, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get daily progress for the last N days"""
        daily_data = []
        current_date = datetime.utcnow().date()
        
        for i in range(days):
            date = current_date - timedelta(days=i)
            start_of_day = datetime.combine(date, datetime.min.time())
            end_of_day = datetime.combine(date, datetime.max.time())
            
            # Get lessons completed on this date
            lessons_completed = db.query(func.count(Progress.id)).filter(
                and_(
                    Progress.user_id == user_id,
                    Progress.activity_type == "lesson_completed",
                    Progress.created_at >= start_of_day,
                    Progress.created_at <= end_of_day
                )
            ).scalar() or 0
            
            # Get roleplay conversations on this date
            conversations = db.query(func.count(Progress.id)).filter(
                and_(
                    Progress.user_id == user_id,
                    Progress.activity_type == "conversation_completed",
                    Progress.created_at >= start_of_day,
                    Progress.created_at <= end_of_day
                )
            ).scalar() or 0
            
            # Get time spent learning
            time_spent = db.query(func.sum(Progress.value)).filter(
                and_(
                    Progress.user_id == user_id,
                    Progress.metric_type == "time_spent",
                    Progress.created_at >= start_of_day,
                    Progress.created_at <= end_of_day
                )
            ).scalar() or 0
            
            daily_data.append({
                "date": date.isoformat(),
                "lessons_completed": lessons_completed,
                "conversations_completed": conversations,
                "time_spent_minutes": int(time_spent) if time_spent else 0,
                "total_activities": lessons_completed + conversations
            })
        
        return daily_data
    
    async def get_weekly_progress(
        self, 
        user_id: str, 
        weeks: int, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get weekly progress for the last N weeks"""
        weekly_data = []
        current_date = datetime.utcnow().date()
        
        for i in range(weeks):
            # Calculate week start and end
            week_end = current_date - timedelta(weeks=i)
            week_start = week_end - timedelta(days=6)
            
            start_datetime = datetime.combine(week_start, datetime.min.time())
            end_datetime = datetime.combine(week_end, datetime.max.time())
            
            # Get weekly stats
            lessons_completed = db.query(func.count(Progress.id)).filter(
                and_(
                    Progress.user_id == user_id,
                    Progress.activity_type == "lesson_completed",
                    Progress.created_at >= start_datetime,
                    Progress.created_at <= end_datetime
                )
            ).scalar() or 0
            
            conversations = db.query(func.count(Progress.id)).filter(
                and_(
                    Progress.user_id == user_id,
                    Progress.activity_type == "conversation_completed",
                    Progress.created_at >= start_datetime,
                    Progress.created_at <= end_datetime
                )
            ).scalar() or 0
            
            time_spent = db.query(func.sum(Progress.value)).filter(
                and_(
                    Progress.user_id == user_id,
                    Progress.metric_type == "time_spent",
                    Progress.created_at >= start_datetime,
                    Progress.created_at <= end_datetime
                )
            ).scalar() or 0
            
            weekly_data.append({
                "week_start": week_start.isoformat(),
                "week_end": week_end.isoformat(),
                "lessons_completed": lessons_completed,
                "conversations_completed": conversations,
                "time_spent_minutes": int(time_spent) if time_spent else 0,
                "total_activities": lessons_completed + conversations
            })
        
        return weekly_data
    
    async def get_skill_progress(
        self, 
        user_id: str, 
        skills: Optional[List[str]], 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get skill-specific progress"""
        # Define skill categories
        all_skills = [
            "pronunciation", "fluency", "vocabulary", "grammar", 
            "listening", "speaking", "reading", "writing"
        ]
        
        skills_to_analyze = skills if skills else all_skills
        skill_progress = []
        
        for skill in skills_to_analyze:
            # Get recent progress for this skill
            recent_progress = db.query(Progress).filter(
                and_(
                    Progress.user_id == user_id,
                    Progress.skill_category == skill,
                    Progress.created_at >= datetime.utcnow() - timedelta(days=30)
                )
            ).order_by(desc(Progress.created_at)).all()
            
            if recent_progress:
                # Calculate skill score (average of recent scores)
                scores = [p.score for p in recent_progress if p.score is not None]
                average_score = sum(scores) / len(scores) if scores else 0
                
                # Calculate improvement trend
                if len(scores) >= 2:
                    recent_avg = sum(scores[:len(scores)//2]) / (len(scores)//2)
                    older_avg = sum(scores[len(scores)//2:]) / (len(scores) - len(scores)//2)
                    trend = "improving" if recent_avg > older_avg else "declining"
                else:
                    trend = "stable"
                
                skill_progress.append({
                    "skill": skill,
                    "current_score": round(average_score, 2),
                    "trend": trend,
                    "activities_count": len(recent_progress),
                    "last_activity": recent_progress[0].created_at.isoformat()
                })
            else:
                skill_progress.append({
                    "skill": skill,
                    "current_score": 0,
                    "trend": "no_data",
                    "activities_count": 0,
                    "last_activity": None
                })
        
        return skill_progress
    
    async def get_achievements(
        self, 
        user_id: str, 
        include_unlocked: bool, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get user achievements and badges"""
        # Define available achievements
        all_achievements = [
            {"id": "first_lesson", "name": "First Steps", "description": "Complete your first lesson", "icon": "🎯"},
            {"id": "week_streak", "name": "Week Warrior", "description": "Learn for 7 consecutive days", "icon": "🔥"},
            {"id": "pronunciation_master", "name": "Pronunciation Master", "description": "Achieve 90%+ pronunciation score 10 times", "icon": "🎤"},
            {"id": "conversation_expert", "name": "Conversation Expert", "description": "Complete 50 roleplay conversations", "icon": "💬"},
            {"id": "vocabulary_builder", "name": "Vocabulary Builder", "description": "Learn 500 new words", "icon": "📚"},
            {"id": "grammar_guru", "name": "Grammar Guru", "description": "Complete all grammar lessons", "icon": "✏️"},
            {"id": "speaking_star", "name": "Speaking Star", "description": "Speak for 100 hours total", "icon": "⭐"},
 "daily            {"id":_learner", "name": "Daily Learner", "description": "Learn for 30 consecutive days", "icon": "📅"}
        ]
        
        # Get user's unlocked achievements
        unlocked_achievements = db.query(Achievement).filter(
            Achievement.user_id == user_id
        ).all()
        unlocked_ids = [a.achievement_id for a in unlocked_achievements]
        
        achievements = []
        for achievement in all_achievements:
            is_unlocked = achievement["id"] in unlocked_ids
            if include_unlocked or is_unlocked:
                achievement_data = achievement.copy()
                achievement_data["unlocked"] = is_unlocked
                achievement_data["unlocked_at"] = None
                
                if is_unlocked:
                    unlocked_record = next((a for a in unlocked_achievements if a.achievement_id == achievement["id"]), None)
                    if unlocked_record:
                        achievement_data["unlocked_at"] = unlocked_record.unlocked_at.isoformat()
                
                achievements.append(achievement_data)
        
        return achievements
    
    async def get_learning_streak(
        self, 
        user_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get current learning streak"""
        # Get all learning activities ordered by date
        activities = db.query(Progress).filter(
            Progress.user_id == user_id
        ).order_by(desc(Progress.created_at)).all()
        
        if not activities:
            return {
                "current_streak": 0,
                "longest_streak": 0,
                "last_activity_date": None
            }
        
        # Calculate current streak
        current_streak = 0
        current_date = datetime.utcnow().date()
        activity_dates = set()
        
        for activity in activities:
            activity_date = activity.created_at.date()
            activity_dates.add(activity_date)
        
        # Count consecutive days
        for i in range(365):  # Max 1 year streak
            check_date = current_date - timedelta(days=i)
            if check_date in activity_dates:
                current_streak += 1
            else:
                break
        
        # Calculate longest streak
        longest_streak = await self.calculate_longest_streak(user_id, db)
        
        return {
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_activity_date": max(activity_dates).isoformat()
        }
    
    async def get_learning_goals(
        self, 
        user_id: str, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get user's learning goals"""
        # Define default goals structure
        goals = [
            {
                "id": "daily_practice",
                "name": "Daily Practice",
                "description": "Practice English for 30 minutes every day",
                "target_value": 30,
                "current_value": 15,  # Placeholder
                "unit": "minutes",
                "period": "daily"
            },
            {
                "id": "weekly_lessons",
                "name": "Weekly Lessons",
                "description": "Complete 5 lessons per week",
                "target_value": 5,
                "current_value": 3,  # Placeholder
                "unit": "lessons",
                "period": "weekly"
            },
            {
                "id": "monthly_conversations",
                "name": "Monthly Conversations",
                "description": "Have 20 conversations per month",
                "target_value": 20,
                "current_value": 12,  # Placeholder
                "unit": "conversations",
                "period": "monthly"
            }
        ]
        
        # In production, you would fetch actual goal data from database
        return goals
    
    async def set_learning_goals(
        self, 
        user_id: str, 
        goals_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Set or update learning goals"""
        # In production, save goals to database
        return {
            "success": True,
            "message": "Goals updated successfully",
            "goals": goals_data
        }
    
    async def get_leaderboard(
        self, 
        user_id: str, 
        category: str, 
        limit: int, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get leaderboard for competition"""
        # Placeholder leaderboard data
        leaderboard = [
            {"user_id": "user_1", "name": "Alice Johnson", "score": 1250, "rank": 1},
            {"user_id": "user_2", "name": "Bob Smith", "score": 1180, "rank": 2},
            {"user_id": user_id, "name": "You", "score": 1050, "rank": 3},
            {"user_id": "user_4", "name": "Carol Brown", "score": 980, "rank": 4},
            {"user_id": "user_5", "name": "David Wilson", "score": 920, "rank": 5}
        ]
        
        return leaderboard[:limit]
    
    async def log_activity(
        self, 
        user_id: str, 
        activity_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Log learning activity"""
        # Create progress record
        progress = Progress(
            id=f"progress_{datetime.utcnow().timestamp()}",
            user_id=user_id,
            activity_type=activity_data.get("activity_type", "general"),
            metric_type=activity_data.get("metric_type", "count"),
            value=activity_data.get("value", 1),
            score=activity_data.get("score"),
            skill_category=activity_data.get("skill_category"),
            description=activity_data.get("description"),
            created_at=datetime.utcnow()
        )
        
        db.add(progress)
        db.commit()
        
        return {
            "success": True,
            "activity_logged": progress.id
        }
    
    async def get_certificates(
        self, 
        user_id: str, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get user's earned certificates"""
        # Placeholder certificates
        certificates = [
            {
                "id": "cert_1",
                "name": "English Fundamentals",
                "description": "Completed basic English course",
                "issued_date": "2024-01-15",
                "certificate_url": "/api/certificates/cert_1.pdf",
                "skills_covered": ["Basic Grammar", "Vocabulary", "Speaking"]
            },
            {
                "id": "cert_2",
                "name": "Conversation Master",
                "description": "Achieved advanced conversation skills",
                "issued_date": "2024-02-20",
                "certificate_url": "/api/certificates/cert_2.pdf",
                "skills_covered": ["Fluency", "Pronunciation", "Communication"]
            }
        ]
        
        return certificates
    
    async def generate_certificate(
        self, 
        user_id: str, 
        certificate_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Generate a new certificate"""
        # In production, generate actual PDF certificate
        return {
            "success": True,
            "certificate_url": f"/api/certificates/{certificate_id}.pdf",
            "message": "Certificate generated successfully"
        }
    
    # Institute-specific methods
    async def get_class_progress_overview(
        self, 
        teacher_id: str, 
        class_id: str, 
        time_range: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get class progress overview (for teachers)"""
        # Verify teacher owns this class
        # Get all students in the class
        # Aggregate progress data
        
        return {
            "class_id": class_id,
            "total_students": 25,
            "active_students": 20,
            "average_score": 78.5,
            "completion_rate": 85.2,
            "most_active_student": "Student A",
            "struggling_students": ["Student B", "Student C"],
            "class_performance_trend": "improving"
        }
    
    async def get_student_detailed_progress(
        self, 
        teacher_id: str, 
        student_id: str, 
        time_range: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get detailed progress for a specific student (for teachers)"""
        # Get student's detailed progress
        return {
            "student_id": student_id,
            "total_lessons_completed": 45,
            "average_score": 82.3,
            "total_time_spent": 1250,
            "skill_breakdown": {
                "pronunciation": 85,
                "fluency": 78,
                "vocabulary": 90,
                "grammar": 75
            },
            "recent_activities": [
                {"date": "2024-03-01", "activity": "Lesson completed", "score": 88},
                {"date": "2024-02-28", "activity": "Conversation practice", "score": 82}
            ],
            "recommendations": [
                "Focus on grammar improvement",
                "Increase speaking practice time"
            ]
        }
    
    async def create_assignment(
        self, 
        teacher_id: str, 
        class_id: str, 
        assignment_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Create assignment for class (for teachers)"""
        # In production, save assignment to database
        return {
            "assignment_id": f"assignment_{datetime.utcnow().timestamp()}",
            "class_id": class_id,
            "title": assignment_data.get("title"),
            "description": assignment_data.get("description"),
            "due_date": assignment_data.get("due_date"),
            "created_at": datetime.utcnow().isoformat()
        }
    
    async def generate_detailed_report(
        self, 
        user_id: str, 
        student_id: Optional[str], 
        class_id: Optional[str], 
        time_range: str, 
        format: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Generate detailed progress report"""
        # Generate comprehensive report data
        return {
            "report_id": f"report_{datetime.utcnow().timestamp()}",
            "generated_at": datetime.utcnow().isoformat(),
            "format": format,
            "data": {
                "summary": "Student showing good progress in all areas",
                "statistics": {
                    "lessons_completed": 30,
                    "average_score": 85.5,
                    "total_time_spent": 900
                },
                "recommendations": [
                    "Continue current learning pace",
                    "Focus on advanced conversation topics"
                ]
            }
        }
    
    async def get_activity_statistics(
        self, 
        user_id: str, 
        start_date: datetime, 
        end_date: datetime, 
        db: Session
    ) -> Dict[str, Any]:
        """Get learning activity statistics"""
        # Get various activity counts
        lessons_completed = db.query(func.count(Progress.id)).filter(
            and_(
                Progress.user_id == user_id,
                Progress.activity_type == "lesson_completed",
                Progress.created_at >= start_date,
                Progress.created_at <= end_date
            )
        ).scalar() or 0
        
        conversations = db.query(func.count(Progress.id)).filter(
            and_(
                Progress.user_id == user_id,
                Progress.activity_type == "conversation_completed",
                Progress.created_at >= start_date,
                Progress.created_at <= end_date
            )
        ).scalar() or 0
        
        total_time = db.query(func.sum(Progress.value)).filter(
            and_(
                Progress.user_id == user_id,
                Progress.metric_type == "time_spent",
                Progress.created_at >= start_date,
                Progress.created_at <= end_date
            )
        ).scalar() or 0
        
        return {
            "lessons_completed": lessons_completed,
            "conversations_completed": conversations,
            "total_time_spent_minutes": int(total_time) if total_time else 0,
            "average_session_length": 25,  # Placeholder
            "consistency_score": 85.5  # Placeholder
        }
    
    async def calculate_longest_streak(self, user_id: str, db: Session) -> int:
        """Calculate longest learning streak"""
        # Get all learning activities
        activities = db.query(Progress).filter(
            Progress.user_id == user_id
        ).order_by(Progress.created_at).all()
        
        if not activities:
            return 0
        
        # Group activities by date
        activity_dates = set()
        for activity in activities:
            activity_dates.add(activity.created_at.date())
        
        # Find longest consecutive streak
        sorted_dates = sorted(activity_dates)
        max_streak = 1
        current_streak = 1
        
        for i in range(1, len(sorted_dates)):
            if sorted_dates[i] == sorted_dates[i-1] + timedelta(days=1):
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 1
        
        return max_streak