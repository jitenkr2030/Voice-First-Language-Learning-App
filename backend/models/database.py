"""
Database models for the Voice-First Language Learning App
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Float, JSON, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
import uuid

Base = declarative_base()


class UserType(str, enum.Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    INSTITUTE_ADMIN = "institute_admin"
    SUPER_ADMIN = "super_admin"


class SubscriptionTier(str, enum.Enum):
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"
    PREMIUM = "premium"


class CEFRLevel(str, enum.Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    user_type = Column(Enum(UserType), default=UserType.STUDENT)
    subscription_tier = Column(Enum(SubscriptionTier), default=SubscriptionTier.FREE)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    last_login = Column(DateTime)
    
    # Language learning specific fields
    native_language = Column(String, default="Hindi")
    target_language = Column(String, default="English")
    current_level = Column(Enum(CEFRLevel), default=CEFRLevel.A1)
    learning_goals = Column(JSON)  # Array of learning objectives
    daily_goal_minutes = Column(Integer, default=30)
    
    # Profile fields
    avatar_url = Column(String)
    bio = Column(Text)
    timezone = Column(String, default="Asia/Kolkata")
    
    # Relationships
    sessions = relationship("LearningSession", back_populates="user")
    progress_records = relationship("ProgressRecord", back_populates="user")
    institute_memberships = relationship("InstituteMembership", back_populates="user")
    certificates = relationship("Certificate", back_populates="user")


class Institute(Base):
    """Institute model for B2B customers"""
    __tablename__ = "institutes"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text)
    website = Column(String)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String)
    address = Column(Text)
    logo_url = Column(String)
    
    # Subscription
    subscription_tier = Column(Enum(SubscriptionTier), default=SubscriptionTier.PRO)
    subscription_expires_at = Column(DateTime)
    max_students = Column(Integer, default=100)
    max_batches = Column(Integer, default=10)
    
    # Settings
    custom_branding = Column(Boolean, default=False)
    api_access = Column(Boolean, default=False)
    white_label = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    memberships = relationship("InstituteMembership", back_populates="institute")
    batches = relationship("Batch", back_populates="institute")
    courses = relationship("Course", back_populates="institute")


class InstituteMembership(Base):
    """Institute membership model"""
    __tablename__ = "institute_memberships"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    institute_id = Column(String, ForeignKey("institutes.id"), nullable=False)
    role = Column(String, default="student")  # student, teacher, admin
    is_active = Column(Boolean, default=True)
    joined_at = Column(DateTime, default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="institute_memberships")
    institute = relationship("Institute", back_populates="memberships")


class Batch(Base):
    """Batch model for grouping students"""
    __tablename__ = "batches"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    institute_id = Column(String, ForeignKey("institutes.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    level = Column(Enum(CEFRLevel))
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    max_students = Column(Integer, default=30)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    institute = relationship("Institute", back_populates="batches")
    students = relationship("BatchStudent", back_populates="batch")
    progress_records = relationship("ProgressRecord", back_populates="batch")


class BatchStudent(Base):
    """Batch student association"""
    __tablename__ = "batch_students"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    batch_id = Column(String, ForeignKey("batches.id"), nullable=False)
    student_id = Column(String, ForeignKey("users.id"), nullable=False)
    enrolled_at = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    batch = relationship("Batch", back_populates="students")


class Course(Base):
    """Course model for institute-created content"""
    __tablename__ = "courses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    institute_id = Column(String, ForeignKey("institutes.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    level = Column(Enum(CEFRLevel))
    duration_weeks = Column(Integer)
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    institute = relationship("Institute", back_populates="courses")
    lessons = relationship("Lesson", back_populates="course")


class Lesson(Base):
    """Lesson model"""
    __tablename__ = "lessons"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    course_id = Column(String, ForeignKey("courses.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    content = Column(JSON)  # Lesson content structure
    audio_files = Column(JSON)  # Array of audio file paths
    duration_minutes = Column(Integer)
    order_index = Column(Integer)
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    course = relationship("Course", back_populates="lessons")
    sessions = relationship("LearningSession", back_populates="lesson")


class LearningSession(Base):
    """Learning session model"""
    __tablename__ = "learning_sessions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(String, ForeignKey("lessons.id"), nullable=True)
    batch_id = Column(String, ForeignKey("batches.id"), nullable=True)
    
    # Session details
    session_type = Column(String)  # roleplay, speaking_practice, lesson, quiz
    status = Column(String, default="active")  # active, completed, paused, cancelled
    scenario = Column(String)  # For roleplay scenarios
    difficulty = Column(String, default="intermediate")
    
    # Data
    data = Column(JSON)  # Session-specific data
    audio_recordings = Column(JSON)  # Array of recording file paths
    transcription_data = Column(JSON)  # Speech-to-text results
    analysis_results = Column(JSON)  # AI analysis results
    
    # Timing
    started_at = Column(DateTime, default=func.now())
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)
    
    # Scoring
    overall_score = Column(Float)
    pronunciation_score = Column(Float)
    fluency_score = Column(Float)
    grammar_score = Column(Float)
    confidence_score = Column(Float)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    lesson = relationship("Lesson", back_populates="sessions")
    batch = relationship("Batch", back_populates="progress_records")
    progress_records = relationship("ProgressRecord", back_populates="session")


class ProgressRecord(Base):
    """Progress tracking model"""
    __tablename__ = "progress_records"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    session_id = Column(String, ForeignKey("learning_sessions.id"), nullable=False)
    batch_id = Column(String, ForeignKey("batches.id"), nullable=True)
    
    # Progress data
    metric_type = Column(String)  # pronunciation, fluency, vocabulary, grammar
    value = Column(Float)
    previous_value = Column(Float)
    change = Column(Float)
    
    # Additional data
    details = Column(JSON)
    recommendations = Column(JSON)
    
    # Timestamps
    recorded_at = Column(DateTime, default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="progress_records")
    session = relationship("LearningSession", back_populates="progress_records")
    batch = relationship("Batch", back_populates="progress_records")


class RoleplayScenario(Base):
    """Pre-defined roleplay scenarios"""
    __tablename__ = "roleplay_scenarios"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text)
    category = Column(String)  # job_interview, business, casual, academic
    difficulty_level = Column(Enum(CEFRLevel))
    estimated_duration = Column(Integer)  # minutes
    
    # Scenario structure
    characters = Column(JSON)  # Array of character definitions
    dialogue_template = Column(JSON)  # Base dialogue structure
    questions = Column(JSON)  # Potential questions for AI
    evaluation_criteria = Column(JSON)  # How to score responses
    
    # Metadata
    is_active = Column(Boolean, default=True)
    usage_count = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class AudioFile(Base):
    """Audio file storage model"""
    __tablename__ = "audio_files"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    session_id = Column(String, ForeignKey("learning_sessions.id"), nullable=True)
    
    # File details
    filename = Column(String, nullable=False)
    original_filename = Column(String)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)  # bytes
    duration_seconds = Column(Float)
    
    # Audio properties
    sample_rate = Column(Integer)
    channels = Column(Integer)
    format = Column(String)  # wav, mp3, m4a
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    transcription = Column(Text)
    analysis_results = Column(JSON)
    
    # Metadata
    uploaded_at = Column(DateTime, default=func.now())
    processed_at = Column(DateTime)


class Certificate(Base):
    """Certificate model"""
    __tablename__ = "certificates"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Certificate details
    certificate_type = Column(String)  # course_completion, level_achievement, special_achievement
    title = Column(String, nullable=False)
    description = Column(Text)
    
    # Achievement data
    course_id = Column(String, ForeignKey("courses.id"), nullable=True)
    level_achieved = Column(Enum(CEFRLevel), nullable=True)
    score = Column(Float)
    
    # File
    pdf_path = Column(String)
    verification_code = Column(String, unique=True)
    
    # Status
    is_issued = Column(Boolean, default=False)
    issued_at = Column(DateTime)
    expires_at = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="certificates")


class Feedback(Base):
    """User feedback and ratings"""
    __tablename__ = "feedback"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Feedback details
    feedback_type = Column(String)  # bug_report, feature_request, general_feedback, rating
    rating = Column(Integer)  # 1-5 stars
    title = Column(String)
    content = Column(Text)
    
    # Context
    session_id = Column(String, ForeignKey("learning_sessions.id"), nullable=True)
    feature_area = Column(String)  # roleplay, speech_analysis, ui, etc.
    
    # Status
    status = Column(String, default="open")  # open, in_progress, resolved, closed
    admin_response = Column(Text)
    responded_at = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
