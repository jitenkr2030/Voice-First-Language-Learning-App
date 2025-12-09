"""
Institute API endpoints for B2B features
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import os

from ..core.config import settings
from ..models.database import User, Institute, Student, Classroom, Teacher, Course, Assignment
from ..database.connection import get_db
from ..services.institute_service import InstituteService
from ..schemas.institute import (
    InstituteResponse, InstituteCreate, InstituteUpdate,
    StudentResponse, StudentCreate, ClassroomResponse,
    CourseResponse, AssignmentResponse, TeacherResponse
)

router = APIRouter(prefix="/institute", tags=["institute"])
security = HTTPBearer()
institute_service = InstituteService()

# Institute Management
@router.post("/register", response_model=InstituteResponse)
async def register_institute(
    institute_data: InstituteCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Register a new institute"""
    user_id = institute_service.verify_token(credentials.credentials)
    institute = await institute_service.register_institute(
        user_id, institute_data, db
    )
    return institute

@router.get("/profile", response_model=InstituteResponse)
async def get_institute_profile(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get institute profile"""
    user_id = institute_service.verify_token(credentials.credentials)
    institute = await institute_service.get_institute_profile(user_id, db)
    return institute

@router.put("/profile", response_model=InstituteResponse)
async def update_institute_profile(
    institute_data: InstituteUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Update institute profile"""
    user_id = institute_service.verify_token(credentials.credentials)
    institute = await institute_service.update_institute_profile(
        user_id, institute_data, db
    )
    return institute

@router.post("/logo")
async def upload_institute_logo(
    logo_file: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Upload institute logo"""
    user_id = institute_service.verify_token(credentials.credentials)
    
    # Save uploaded logo file
    file_id = str(uuid.uuid4())
    logo_path = f"/tmp/{file_id}_{logo_file.filename}"
    
    try:
        with open(logo_path, "wb") as buffer:
            content = await logo_file.read()
            buffer.write(content)
        
        logo_url = await institute_service.upload_logo(
            user_id, logo_path, db
        )
        
        return {"logo_url": logo_url}
    finally:
        # Clean up temporary file
        if os.path.exists(logo_path):
            os.remove(logo_path)

# Student Management
@router.post("/students", response_model=StudentResponse)
async def add_student(
    student_data: StudentCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Add a new student to institute"""
    user_id = institute_service.verify_token(credentials.credentials)
    student = await institute_service.add_student(
        user_id, student_data, db
    )
    return student

@router.get("/students", response_model=List[StudentResponse])
async def get_students(
    class_id: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get institute students"""
    user_id = institute_service.verify_token(credentials.credentials)
    students = await institute_service.get_students(
        user_id, class_id, search, limit, offset, db
    )
    return students

@router.get("/students/{student_id}", response_model=StudentResponse)
async def get_student_details(
    student_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get detailed student information"""
    user_id = institute_service.verify_token(credentials.credentials)
    student = await institute_service.get_student_details(
        user_id, student_id, db
    )
    return student

@router.put("/students/{student_id}")
async def update_student(
    student_id: str,
    student_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Update student information"""
    user_id = institute_service.verify_token(credentials.credentials)
    student = await institute_service.update_student(
        user_id, student_id, student_data, db
    )
    return student

@router.delete("/students/{student_id}")
async def remove_student(
    student_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Remove student from institute"""
    user_id = institute_service.verify_token(credentials.credentials)
    result = await institute_service.remove_student(
        user_id, student_id, db
    )
    return result

# Classroom Management
@router.post("/classrooms", response_model=ClassroomResponse)
async def create_classroom(
    classroom_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Create a new classroom"""
    user_id = institute_service.verify_token(credentials.credentials)
    classroom = await institute_service.create_classroom(
        user_id, classroom_data, db
    )
    return classroom

@router.get("/classrooms", response_model=List[ClassroomResponse])
async def get_classrooms(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get institute classrooms"""
    user_id = institute_service.verify_token(credentials.credentials)
    classrooms = await institute_service.get_classrooms(user_id, db)
    return classrooms

@router.get("/classrooms/{classroom_id}", response_model=ClassroomResponse)
async def get_classroom_details(
    classroom_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get classroom details with students"""
    user_id = institute_service.verify_token(credentials.credentials)
    classroom = await institute_service.get_classroom_details(
        user_id, classroom_id, db
    )
    return classroom

@router.post("/classrooms/{classroom_id}/students/{student_id}")
async def assign_student_to_classroom(
    classroom_id: str,
    student_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Assign student to classroom"""
    user_id = institute_service.verify_token(credentials.credentials)
    result = await institute_service.assign_student_to_classroom(
        user_id, classroom_id, student_id, db
    )
    return result

# Course Management
@router.post("/courses", response_model=CourseResponse)
async def create_course(
    course_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Create a new course"""
    user_id = institute_service.verify_token(credentials.credentials)
    course = await institute_service.create_course(
        user_id, course_data, db
    )
    return course

@router.get("/courses", response_model=List[CourseResponse])
async def get_courses(
    classroom_id: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get institute courses"""
    user_id = institute_service.verify_token(credentials.credentials)
    courses = await institute_service.get_courses(
        user_id, classroom_id, db
    )
    return courses

@router.get("/courses/{course_id}", response_model=CourseResponse)
async def get_course_details(
    course_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get course details with curriculum"""
    user_id = institute_service.verify_token(credentials.credentials)
    course = await institute_service.get_course_details(
        user_id, course_id, db
    )
    return course

# Assignment Management
@router.post("/assignments", response_model=AssignmentResponse)
async def create_assignment(
    assignment_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Create a new assignment"""
    user_id = institute_service.verify_token(credentials.credentials)
    assignment = await institute_service.create_assignment(
        user_id, assignment_data, db
    )
    return assignment

@router.get("/assignments", response_model=List[AssignmentResponse])
async def get_assignments(
    course_id: Optional[str] = None,
    classroom_id: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get assignments"""
    user_id = institute_service.verify_token(credentials.credentials)
    assignments = await institute_service.get_assignments(
        user_id, course_id, classroom_id, db
    )
    return assignments

@router.get("/assignments/{assignment_id}/submissions")
async def get_assignment_submissions(
    assignment_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get assignment submissions from students"""
    user_id = institute_service.verify_token(credentials.credentials)
    submissions = await institute_service.get_assignment_submissions(
        user_id, assignment_id, db
    )
    return submissions

# Analytics and Reporting
@router.get("/analytics/overview")
async def get_institute_analytics(
    time_range: str = "30d",
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get institute analytics overview"""
    user_id = institute_service.verify_token(credentials.credentials)
    analytics = await institute_service.get_analytics_overview(
        user_id, time_range, db
    )
    return analytics

@router.get("/reports/student-progress")
async def generate_student_progress_report(
    student_id: Optional[str] = None,
    classroom_id: Optional[str] = None,
    time_range: str = "30d",
    format: str = "json",
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Generate student progress report"""
    user_id = institute_service.verify_token(credentials.credentials)
    report = await institute_service.generate_student_progress_report(
        user_id, student_id, classroom_id, time_range, format, db
    )
    return report

@router.get("/reports/class-performance")
async def generate_class_performance_report(
    classroom_id: str,
    time_range: str = "30d",
    format: str = "json",
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Generate class performance report"""
    user_id = institute_service.verify_token(credentials.credentials)
    report = await institute_service.generate_class_performance_report(
        user_id, classroom_id, time_range, format, db
    )
    return report

# Teacher Management
@router.post("/teachers", response_model=TeacherResponse)
async def add_teacher(
    teacher_data: dict,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Add a new teacher to institute"""
    user_id = institute_service.verify_token(credentials.credentials)
    teacher = await institute_service.add_teacher(
        user_id, teacher_data, db
    )
    return teacher

@router.get("/teachers", response_model=List[TeacherResponse])
async def get_teachers(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get institute teachers"""
    user_id = institute_service.verify_token(credentials.credentials)
    teachers = await institute_service.get_teachers(user_id, db)
    return teachers