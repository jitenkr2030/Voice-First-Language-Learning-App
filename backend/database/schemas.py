"""
Database schema definitions
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Enums
class UserRole(str, Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    INSTITUTE_ADMIN = "institute_admin"
    SUPER_ADMIN = "super_admin"

class SubscriptionTier(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"

class ConversationStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"

class ExerciseType(str, Enum):
    PRONUNCIATION = "pronunciation"
    FLUENCY = "fluency"
    COMPREHENSION = "comprehension"
    CONVERSATION = "conversation"

class LessonType(str, Enum):
    GRAMMAR = "grammar"
    VOCABULARY = "vocabulary"
    PRONUNCIATION = "pronunciation"
    CONVERSATION = "conversation"
    LISTENING = "listening"
    DAILY_STORY = "daily_story"
    PRACTICE = "practice"

class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    ELEMENTARY = "elementary"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

# Base schemas
class BaseSchema(BaseModel):
    """Base schema with common fields"""
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# User schemas
class UserBase(BaseSchema):
    email: EmailStr
    full_name: str
    role: UserRole
    subscription_tier: SubscriptionTier = SubscriptionTier.FREE
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    last_login: Optional[datetime] = None
    avatar_url: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class PasswordReset(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str

# Institute schemas
class InstituteBase(BaseSchema):
    name: str
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None

class InstituteCreate(InstituteBase):
    subscription_tier: SubscriptionTier = SubscriptionTier.BASIC
    max_students: int = 100

class InstituteUpdate(BaseSchema):
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None

class InstituteResponse(InstituteBase):
    owner_id: str
    logo_url: Optional[str] = None
    subscription_tier: SubscriptionTier
    max_students: int
    is_active: bool

# Student schemas
class StudentBase(BaseSchema):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    grade_level: Optional[str] = None

class StudentCreate(StudentBase):
    date_of_birth: Optional[datetime] = None

class StudentResponse(StudentBase):
    institute_id: str
    date_of_birth: Optional[datetime] = None
    enrollment_date: datetime
    is_active: bool

# Classroom schemas
class ClassroomBase(BaseSchema):
    name: str
    description: Optional[str] = None
    grade_level: Optional[str] = None
    teacher_id: Optional[str] = None
    max_students: int = 30
    schedule: Optional[str] = None

class ClassroomResponse(ClassroomBase):
    institute_id: str
    is_active: bool

# Course schemas
class CourseBase(BaseSchema):
    title: str
    description: Optional[str] = None
    difficulty: DifficultyLevel = DifficultyLevel.BEGINNER
    duration_weeks: int = 12

class CourseResponse(CourseBase):
    institute_id: str
    curriculum: Dict[str, Any]
    is_active: bool

# Assignment schemas
class AssignmentBase(BaseSchema):
    title: str
    description: Optional[str] = None
    assignment_type: str = "lesson"
    due_date: Optional[datetime] = None
    max_score: int = 100
    instructions: Optional[str] = None

class AssignmentResponse(AssignmentBase):
    institute_id: str
    is_active: bool

# Scenario schemas
class ScenarioRequest(BaseModel):
    topic: str
    difficulty: DifficultyLevel
    scenario_type: str
    speakers: List[Dict[str, Any]]

class ScenarioResponse(BaseSchema):
    topic: str
    difficulty: DifficultyLevel
    scenario_type: str
    description: str
    speakers: List[Dict[str, Any]]
    context: Dict[str, Any]
    objectives: List[str]

# Conversation schemas
class ConversationResponse(BaseSchema):
    user_id: str
    scenario_id: str
    status: ConversationStatus
    final_score: Optional[float] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class TurnResponse(BaseSchema):
    conversation_id: str
    speaker_type: str
    speaker_name: str
    content: str
    audio_url: Optional[str] = None

# Speech Analysis schemas
class SpeechAnalysisResponse(BaseSchema):
    user_id: str
    exercise_type: ExerciseType
    reference_text: Optional[str] = None
    transcribed_text: Optional[str] = None
    pronunciation_score: Optional[float] = None
    fluency_score: Optional[float] = None
    feedback: Dict[str, Any]

class PronunciationFeedback(BaseModel):
    transcribed_text: str
    pronunciation_score: Dict[str, float]
    word_analysis: List[Dict[str, Any]]
    feedback: Dict[str, Any]
    recommendations: List[str]

class FluencyAnalysis(BaseModel):
    words_per_minute: float
    pause_frequency: float
    filler_words_count: int
    fluency_score: float
    feedback: Dict[str, Any]

class AudioUploadResponse(BaseModel):
    audio_id: str
    duration: float
    transcription: str
    confidence: float

# Lesson schemas
class LessonRequest(BaseModel):
    topic: Optional[str] = None
    difficulty: Optional[DifficultyLevel] = None
    lesson_type: Optional[LessonType] = None
    duration: Optional[int] = None
    specific_goals: Optional[List[str]] = None

class LessonResponse(BaseSchema):
    title: str
    description: Optional[str] = None
    topic: str
    difficulty: DifficultyLevel
    lesson_type: LessonType
    duration_minutes: int
    content: Dict[str, Any]
    is_active: bool

class LessonProgressResponse(BaseSchema):
    user_id: str
    lesson_id: str
    status: str
    score: Optional[float] = None
    time_spent_minutes: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class LessonStatsResponse(BaseModel):
    total_lessons_completed: int
    total_time_spent_minutes: int
    average_score: float
    lessons_by_difficulty: Dict[str, int]
    streak_days: int
    improvement_trend: str

# Progress schemas
class ProgressStatsResponse(BaseModel):
    activity_statistics: Dict[str, Any]
    skill_progress: List[Dict[str, Any]]
    achievements: List[Dict[str, Any]]
    learning_streak: Dict[str, Any]
    goals: List[Dict[str, Any]]
    time_range: str
    period_start: str
    period_end: str

class UserProgressResponse(BaseSchema):
    user_id: str
    total_lessons_completed: int
    total_time_spent_minutes: int
    average_score: float
    last_activity_date: Optional[datetime] = None

class DailyProgressResponse(BaseModel):
    date: str
    lessons_completed: int
    conversations_completed: int
    time_spent_minutes: int
    total_activities: int

class WeeklyProgressResponse(BaseModel):
    week_start: str
    week_end: str
    lessons_completed: int
    conversations_completed: int
    time_spent_minutes: int
    total_activities: int

class SkillProgressResponse(BaseModel):
    skill: str
    current_score: float
    trend: str
    activities_count: int
    last_activity: Optional[str] = None

class AchievementResponse(BaseModel):
    id: str
    name: str
    description: str
    icon: str
    unlocked: bool
    unlocked_at: Optional[str] = None

# Teacher schemas
class TeacherBase(BaseSchema):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    qualifications: Optional[str] = None
    experience_years: int = 0
    subjects: List[str] = []

class TeacherResponse(TeacherBase):
    institute_id: str
    hired_at: datetime
    is_active: bool