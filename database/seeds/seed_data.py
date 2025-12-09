"""
Database seed script
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import random

from ..database.connection import SessionLocal
from ..models.database import (
    User, Institute, Student, Classroom, Teacher, Course, 
    Lesson, Scenario, Progress, Achievement
)
from ..core.config import settings

def seed_database():
    """Seed database with initial data"""
    db = SessionLocal()
    
    try:
        # Create admin user
        admin_user = User(
            email="admin@voicelearning.com",
            full_name="System Administrator",
            role="super_admin",
            hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj8z8yO6g7yW",  # admin123
            subscription_tier="enterprise",
            created_at=datetime.utcnow()
        )
        db.add(admin_user)
        
        # Create sample institute
        sample_institute = Institute(
            id="institute_001",
            name="Global English Academy",
            description="Leading English language learning institute",
            address="123 Education Street, Learning City",
            phone="+1-555-0123",
            email="info@globalenglishacademy.com",
            website="www.globalenglishacademy.com",
            owner_id=admin_user.id,
            subscription_tier="premium",
            max_students=500,
            created_at=datetime.utcnow(),
            is_active=True
        )
        db.add(sample_institute)
        
        # Create sample students
        student_names = [
            "Alice Johnson", "Bob Smith", "Carol Brown", "David Wilson", 
            "Emma Davis", "Frank Miller", "Grace Taylor", "Henry Anderson",
            "Iris Thomas", "Jack Jackson", "Kate White", "Liam Harris"
        ]
        
        students = []
        for i, name in enumerate(student_names):
            student = Student(
                id=f"student_{i+1:03d}",
                institute_id=sample_institute.id,
                full_name=name,
                email=f"{name.lower().replace(' ', '.')}@example.com",
                phone=f"+1-555-{1000 + i:04d}",
                grade_level=f"Grade {random.randint(1, 12)}",
                enrollment_date=datetime.utcnow() - timedelta(days=random.randint(1, 365)),
                is_active=True
            )
            students.append(student)
            db.add(student)
        
        # Create sample teachers
        teacher_names = [
            "Dr. Sarah Mitchell", "Prof. Michael Chen", "Ms. Jennifer Lopez",
            "Mr. Robert Kim", "Dr. Amanda Rodriguez", "Prof. James Thompson"
        ]
        
        teachers = []
        for i, name in enumerate(teacher_names):
            teacher = Teacher(
                id=f"teacher_{i+1:03d}",
                institute_id=sample_institute.id,
                full_name=name,
                email=f"{name.lower().replace(' ', '.').replace('dr.', '').replace('prof.', '').replace('ms.', '').replace('mr.', '')}@globalenglishacademy.com",
                phone=f"+1-555-{2000 + i:04d}",
                qualifications=f"Master's in TESOL, {random.randint(5, 15)} years experience",
                experience_years=random.randint(5, 15),
                subjects=["English Grammar", "Speaking", "Pronunciation"],
                hired_at=datetime.utcnow() - timedelta(days=random.randint(100, 1000)),
                is_active=True
            )
            teachers.append(teacher)
            db.add(teacher)
        
        # Create sample classrooms
        classroom_names = [
            "Beginner English A", "Intermediate English B", "Advanced English C",
            "Business English", "Pronunciation Practice", "Conversation Club"
        ]
        
        classrooms = []
        for i, name in enumerate(classroom_names):
            classroom = Classroom(
                id=f"classroom_{i+1:03d}",
                institute_id=sample_institute.id,
                name=name,
                description=f"Classroom for {name.lower()}",
                grade_level=f"Level {i+1}",
                teacher_id=teachers[i % len(teachers)].id,
                max_students=25,
                schedule=f"Mon-Wed-Fri {9 + i}:00-{10 + i}:00",
                created_at=datetime.utcnow(),
                is_active=True
            )
            classrooms.append(classroom)
            db.add(classroom)
        
        # Create sample lessons
        lesson_topics = [
            "Basic Greetings and Introductions",
            "Present Simple Tense",
            "Describing People and Places",
            "Past Tense Narration",
            "Future Plans and Goals",
            "Expressing Opinions",
            "Making Requests and Suggestions",
            "Telephone Conversations",
            "Job Interviews",
            "Travel English"
        ]
        
        lessons = []
        for i, topic in enumerate(lesson_topics):
            lesson = Lesson(
                id=f"lesson_{i+1:03d}",
                title=topic,
                description=f"Learn {topic.lower()}",
                topic=topic.lower().replace(" ", "_"),
                difficulty=random.choice(["beginner", "elementary", "intermediate", "advanced"]),
                lesson_type=random.choice(["grammar", "vocabulary", "conversation", "pronunciation"]),
                duration_minutes=random.randint(20, 45),
                content={
                    "objectives": [f"Master {topic.lower()}", "Practice speaking"],
                    "exercises": ["Multiple choice", "Fill in the blanks", "Speaking practice"],
                    "vocabulary": ["example", "words", "for", topic.lower()]
                },
                created_by=admin_user.id,
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 30)),
                is_active=True
            )
            lessons.append(lesson)
            db.add(lesson)
        
        # Create sample scenarios
        scenario_contexts = [
            {
                "topic": "restaurant",
                "difficulty": "beginner",
                "scenario_type": "ordering_food",
                "description": "Practice ordering food at a restaurant",
                "speakers": [
                    {"name": "Customer", "role": "You"},
                    {"name": "Waiter", "role": "Server"}
                ],
                "context": {"setting": "restaurant", "time": "dinner"},
                "objectives": ["Learn food vocabulary", "Practice polite requests"]
            },
            {
                "topic": "job_interview",
                "difficulty": "intermediate",
                "scenario_type": "professional",
                "description": "Practice for a job interview",
                "speakers": [
                    {"name": "You", "role": "Job Applicant"},
                    {"name": "Interviewer", "role": "HR Manager"}
                ],
                "context": {"setting": "office", "time": "business_hours"},
                "objectives": ["Practice professional language", "Answer common questions"]
            },
            {
                "topic": "shopping",
                "difficulty": "elementary",
                "scenario_type": "daily_life",
                "description": "Shopping for clothes",
                "speakers": [
                    {"name": "You", "role": "Customer"},
                    {"name": "Shop Assistant", "role": "Salesperson"}
                ],
                "context": {"setting": "clothing_store", "time": "afternoon"},
                "objectives": ["Learn shopping vocabulary", "Practice asking for help"]
            }
        ]
        
        scenarios = []
        for i, context in enumerate(scenario_contexts):
            scenario = Scenario(
                id=f"scenario_{i+1:03d}",
                topic=context["topic"],
                difficulty=context["difficulty"],
                scenario_type=context["scenario_type"],
                description=context["description"],
                speakers=context["speakers"],
                context=context["context"],
                objectives=context["objectives"],
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 15))
            )
            scenarios.append(scenario)
            db.add(scenario)
        
        # Create sample achievements
        achievements = [
            {
                "id": "first_lesson",
                "name": "First Steps",
                "description": "Complete your first lesson",
                "icon": "🎯",
                "points": 10
            },
            {
                "id": "week_streak",
                "name": "Week Warrior",
                "description": "Learn for 7 consecutive days",
                "icon": "🔥",
                "points": 50
            },
            {
                "id": "pronunciation_master",
                "name": "Pronunciation Master",
                "description": "Achieve 90%+ pronunciation score 10 times",
                "icon": "🎤",
                "points": 100
            },
            {
                "id": "conversation_expert",
                "name": "Conversation Expert",
                "description": "Complete 50 roleplay conversations",
                "icon": "💬",
                "points": 200
            },
            {
                "id": "vocabulary_builder",
                "name": "Vocabulary Builder",
                "description": "Learn 500 new words",
                "icon": "📚",
                "points": 150
            }
        ]
        
        for achievement_data in achievements:
            achievement = Achievement(
                id=achievement_data["id"],
                name=achievement_data["name"],
                description=achievement_data["description"],
                icon=achievement_data["icon"],
                points_required=achievement_data["points"],
                created_at=datetime.utcnow()
            )
            db.add(achievement)
        
        # Commit all changes
        db.commit()
        print("Database seeded successfully!")
        print(f"Created: 1 admin user, 1 institute, {len(students)} students, {len(teachers)} teachers, {len(classrooms)} classrooms, {len(lessons)} lessons, {len(scenarios)} scenarios")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()