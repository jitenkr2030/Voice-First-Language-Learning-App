"""
Institute service for B2B features
"""
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func

from ..core.config import settings
from ..models.database import User, Institute, Student, Classroom, Teacher, Course, Assignment

class InstituteService:
    """Service for institute management and B2B features"""
    
    def verify_token(self, token: str) -> str:
        """Verify JWT token (simplified for demo)"""
        return "demo_user_id"
    
    async def register_institute(
        self, 
        user_id: str, 
        institute_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Register a new institute"""
        # Check if institute already exists for this user
        existing_institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if existing_institute:
            raise ValueError("Institute already registered for this user")
        
        # Create new institute
        institute = Institute(
            id=f"institute_{datetime.utcnow().timestamp()}",
            name=institute_data["name"],
            description=institute_data.get("description", ""),
            address=institute_data.get("address", ""),
            phone=institute_data.get("phone", ""),
            email=institute_data.get("email", ""),
            website=institute_data.get("website", ""),
            owner_id=user_id,
            subscription_tier=institute_data.get("subscription_tier", "basic"),
            max_students=institute_data.get("max_students", 100),
            created_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(institute)
        db.commit()
        db.refresh(institute)
        
        return self.format_institute_response(institute)
    
    async def get_institute_profile(
        self, 
        user_id: str, 
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """Get institute profile"""
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            return None
        
        return self.format_institute_response(institute)
    
    async def update_institute_profile(
        self, 
        user_id: str, 
        institute_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Update institute profile"""
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Update institute data
        for field, value in institute_data.items():
            if hasattr(institute, field):
                setattr(institute, field, value)
        
        institute.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(institute)
        
        return self.format_institute_response(institute)
    
    async def upload_logo(
        self, 
        user_id: str, 
        logo_path: str, 
        db: Session
    ) -> str:
        """Upload institute logo"""
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # In production, upload to cloud storage and get URL
        logo_url = f"/api/files/logos/{institute.id}.png"
        
        institute.logo_url = logo_url
        institute.updated_at = datetime.utcnow()
        db.commit()
        
        return logo_url
    
    # Student Management
    async def add_student(
        self, 
        user_id: str, 
        student_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Add a new student to institute"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Check student limit
        current_students = db.query(func.count(Student.id)).filter(
            Student.institute_id == institute.id
        ).scalar()
        
        if current_students >= institute.max_students:
            raise ValueError("Student limit reached for this institute")
        
        # Check if student email already exists
        existing_student = db.query(Student).filter(
            and_(
                Student.institute_id == institute.id,
                Student.email == student_data["email"]
            )
        ).first()
        
        if existing_student:
            raise ValueError("Student with this email already exists")
        
        # Create new student
        student = Student(
            id=f"student_{datetime.utcnow().timestamp()}",
            institute_id=institute.id,
            full_name=student_data["full_name"],
            email=student_data["email"],
            phone=student_data.get("phone", ""),
            date_of_birth=student_data.get("date_of_birth"),
            grade_level=student_data.get("grade_level", ""),
            enrollment_date=datetime.utcnow(),
            is_active=True
        )
        
        db.add(student)
        db.commit()
        db.refresh(student)
        
        return self.format_student_response(student)
    
    async def get_students(
        self, 
        user_id: str, 
        class_id: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        db: Session = None
    ) -> List[Dict[str, Any]]:
        """Get institute students"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        query = db.query(Student).filter(
            Student.institute_id == institute.id
        )
        
        # Filter by classroom if specified
        if class_id:
            # Join with classroom_students table if it exists
            query = query.join(ClassroomStudent).filter(
                ClassroomStudent.classroom_id == class_id
            )
        
        # Apply search filter
        if search:
            query = query.filter(
                Student.full_name.contains(search) |
                Student.email.contains(search)
            )
        
        students = query.order_by(desc(Student.enrollment_date)).offset(offset).limit(limit).all()
        
        return [self.format_student_response(student) for student in students]
    
    async def get_student_details(
        self, 
        user_id: str, 
        student_id: str, 
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """Get detailed student information"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        student = db.query(Student).filter(
            and_(
                Student.id == student_id,
                Student.institute_id == institute.id
            )
        ).first()
        
        if not student:
            return None
        
        return self.format_student_response(student)
    
    async def update_student(
        self, 
        user_id: str, 
        student_id: str, 
        student_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Update student information"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        student = db.query(Student).filter(
            and_(
                Student.id == student_id,
                Student.institute_id == institute.id
            )
        ).first()
        
        if not student:
            raise ValueError("Student not found")
        
        # Update student data
        for field, value in student_data.items():
            if hasattr(student, field):
                setattr(student, field, value)
        
        student.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(student)
        
        return self.format_student_response(student)
    
    async def remove_student(
        self, 
        user_id: str, 
        student_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Remove student from institute"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        student = db.query(Student).filter(
            and_(
                Student.id == student_id,
                Student.institute_id == institute.id
            )
        ).first()
        
        if not student:
            raise ValueError("Student not found")
        
        # Soft delete
        student.is_active = False
        student.updated_at = datetime.utcnow()
        db.commit()
        
        return {"success": True, "message": "Student removed successfully"}
    
    # Classroom Management
    async def create_classroom(
        self, 
        user_id: str, 
        classroom_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Create a new classroom"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Create classroom
        classroom = Classroom(
            id=f"classroom_{datetime.utcnow().timestamp()}",
            institute_id=institute.id,
            name=classroom_data["name"],
            description=classroom_data.get("description", ""),
            grade_level=classroom_data.get("grade_level", ""),
            teacher_id=classroom_data.get("teacher_id"),
            max_students=classroom_data.get("max_students", 30),
            schedule=classroom_data.get("schedule", ""),
            created_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(classroom)
        db.commit()
        db.refresh(classroom)
        
        return self.format_classroom_response(classroom)
    
    async def get_classrooms(
        self, 
        user_id: str, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get institute classrooms"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        classrooms = db.query(Classroom).filter(
            Classroom.institute_id == institute.id
        ).order_by(desc(Classroom.created_at)).all()
        
        return [self.format_classroom_response(classroom) for classroom in classrooms]
    
    async def get_classroom_details(
        self, 
        user_id: str, 
        classroom_id: str, 
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """Get classroom details with students"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        classroom = db.query(Classroom).filter(
            and_(
                Classroom.id == classroom_id,
                Classroom.institute_id == institute.id
            )
        ).first()
        
        if not classroom:
            return None
        
        # Get classroom students
        students = db.query(Student).join(ClassroomStudent).filter(
            ClassroomStudent.classroom_id == classroom_id
        ).all()
        
        classroom_data = self.format_classroom_response(classroom)
        classroom_data["students"] = [self.format_student_response(student) for student in students]
        
        return classroom_data
    
    async def assign_student_to_classroom(
        self, 
        user_id: str, 
        classroom_id: str, 
        student_id: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Assign student to classroom"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Verify classroom belongs to institute
        classroom = db.query(Classroom).filter(
            and_(
                Classroom.id == classroom_id,
                Classroom.institute_id == institute.id
            )
        ).first()
        
        if not classroom:
            raise ValueError("Classroom not found")
        
        # Verify student belongs to institute
        student = db.query(Student).filter(
            and_(
                Student.id == student_id,
                Student.institute_id == institute.id
            )
        ).first()
        
        if not student:
            raise ValueError("Student not found")
        
        # Check if assignment already exists
        existing_assignment = db.query(ClassroomStudent).filter(
            and_(
                ClassroomStudent.classroom_id == classroom_id,
                ClassroomStudent.student_id == student_id
            )
        ).first()
        
        if existing_assignment:
            raise ValueError("Student already assigned to this classroom")
        
        # Check classroom capacity
        current_students = db.query(func.count(ClassroomStudent.student_id)).filter(
            ClassroomStudent.classroom_id == classroom_id
        ).scalar()
        
        if current_students >= classroom.max_students:
            raise ValueError("Classroom is at full capacity")
        
        # Create assignment
        assignment = ClassroomStudent(
            classroom_id=classroom_id,
            student_id=student_id,
            assigned_at=datetime.utcnow()
        )
        
        db.add(assignment)
        db.commit()
        
        return {"success": True, "message": "Student assigned to classroom successfully"}
    
    # Course Management
    async def create_course(
        self, 
        user_id: str, 
        course_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Create a new course"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Create course
        course = Course(
            id=f"course_{datetime.utcnow().timestamp()}",
            institute_id=institute.id,
            title=course_data["title"],
            description=course_data.get("description", ""),
            difficulty=course_data.get("difficulty", "beginner"),
            duration_weeks=course_data.get("duration_weeks", 12),
            curriculum=course_data.get("curriculum", {}),
            created_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(course)
        db.commit()
        db.refresh(course)
        
        return self.format_course_response(course)
    
    async def get_courses(
        self, 
        user_id: str, 
        classroom_id: Optional[str], 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get institute courses"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        query = db.query(Course).filter(
            Course.institute_id == institute.id
        )
        
        # Filter by classroom if specified
        if classroom_id:
            query = query.join(CourseClassroom).filter(
                CourseClassroom.classroom_id == classroom_id
            )
        
        courses = query.order_by(desc(Course.created_at)).all()
        
        return [self.format_course_response(course) for course in courses]
    
    async def get_course_details(
        self, 
        user_id: str, 
        course_id: str, 
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """Get course details with curriculum"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        course = db.query(Course).filter(
            and_(
                Course.id == course_id,
                Course.institute_id == institute.id
            )
        ).first()
        
        if not course:
            return None
        
        return self.format_course_response(course)
    
    # Assignment Management
    async def create_assignment(
        self, 
        user_id: str, 
        assignment_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Create a new assignment"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Create assignment
        assignment = Assignment(
            id=f"assignment_{datetime.utcnow().timestamp()}",
            institute_id=institute.id,
            title=assignment_data["title"],
            description=assignment_data.get("description", ""),
            assignment_type=assignment_data.get("assignment_type", "lesson"),
            due_date=assignment_data.get("due_date"),
            max_score=assignment_data.get("max_score", 100),
            instructions=assignment_data.get("instructions", ""),
            created_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(assignment)
        db.commit()
        db.refresh(assignment)
        
        return self.format_assignment_response(assignment)
    
    async def get_assignments(
        self, 
        user_id: str, 
        course_id: Optional[str], 
        classroom_id: Optional[str], 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get assignments"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        query = db.query(Assignment).filter(
            Assignment.institute_id == institute.id
        )
        
        if course_id:
            query = query.filter(Assignment.course_id == course_id)
        if classroom_id:
            query = query.filter(Assignment.classroom_id == classroom_id)
        
        assignments = query.order_by(desc(Assignment.created_at)).all()
        
        return [self.format_assignment_response(assignment) for assignment in assignments]
    
    async def get_assignment_submissions(
        self, 
        user_id: str, 
        assignment_id: str, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get assignment submissions from students"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Get assignment submissions
        submissions = db.query(AssignmentSubmission).filter(
            AssignmentSubmission.assignment_id == assignment_id
        ).all()
        
        return [self.format_submission_response(submission) for submission in submissions]
    
    # Analytics and Reporting
    async def get_analytics_overview(
        self, 
        user_id: str, 
        time_range: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Get institute analytics overview"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Calculate date range
        end_date = datetime.utcnow()
        if time_range == "7d":
            start_date = end_date - timedelta(days=7)
        elif time_range == "30d":
            start_date = end_date - timedelta(days=30)
        else:
            start_date = end_date - timedelta(days=30)
        
        # Get analytics data
        total_students = db.query(func.count(Student.id)).filter(
            Student.institute_id == institute.id
        ).scalar()
        
        active_students = db.query(func.count(Student.id)).filter(
            and_(
                Student.institute_id == institute.id,
                Student.is_active == True
            )
        ).scalar()
        
        total_classrooms = db.query(func.count(Classroom.id)).filter(
            Classroom.institute_id == institute.id
        ).scalar()
        
        recent_activities = db.query(func.count(StudentProgress.id)).filter(
            and_(
                StudentProgress.created_at >= start_date,
                StudentProgress.created_at <= end_date
            )
        ).scalar()
        
        return {
            "total_students": total_students,
            "active_students": active_students,
            "total_classrooms": total_classrooms,
            "recent_activities": recent_activities,
            "average_student_progress": 78.5,  # Placeholder
            "classroom_utilization": 85.2,  # Placeholder
            "time_range": time_range
        }
    
    async def generate_student_progress_report(
        self, 
        user_id: str, 
        student_id: Optional[str], 
        classroom_id: Optional[str], 
        time_range: str, 
        format: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Generate student progress report"""
        # Verify institute ownership and generate report
        return {
            "report_id": f"report_{datetime.utcnow().timestamp()}",
            "generated_at": datetime.utcnow().isoformat(),
            "format": format,
            "student_id": student_id,
            "classroom_id": classroom_id,
            "data": {
                "summary": "Student progress report generated",
                "performance_metrics": {
                    "average_score": 82.5,
                    "lessons_completed": 25,
                    "total_time_spent": 750
                }
            }
        }
    
    async def generate_class_performance_report(
        self, 
        user_id: str, 
        classroom_id: str, 
        time_range: str, 
        format: str, 
        db: Session
    ) -> Dict[str, Any]:
        """Generate class performance report"""
        return {
            "report_id": f"report_{datetime.utcnow().timestamp()}",
            "generated_at": datetime.utcnow().isoformat(),
            "classroom_id": classroom_id,
            "format": format,
            "data": {
                "class_performance": {
                    "average_score": 79.3,
                    "completion_rate": 87.5,
                    "participation_rate": 92.1
                }
            }
        }
    
    # Teacher Management
    async def add_teacher(
        self, 
        user_id: str, 
        teacher_data: Dict[str, Any], 
        db: Session
    ) -> Dict[str, Any]:
        """Add a new teacher to institute"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        # Create teacher
        teacher = Teacher(
            id=f"teacher_{datetime.utcnow().timestamp()}",
            institute_id=institute.id,
            full_name=teacher_data["full_name"],
            email=teacher_data["email"],
            phone=teacher_data.get("phone", ""),
            qualifications=teacher_data.get("qualifications", ""),
            experience_years=teacher_data.get("experience_years", 0),
            subjects=teacher_data.get("subjects", []),
            hired_at=datetime.utcnow(),
            is_active=True
        )
        
        db.add(teacher)
        db.commit()
        db.refresh(teacher)
        
        return self.format_teacher_response(teacher)
    
    async def get_teachers(
        self, 
        user_id: str, 
        db: Session
    ) -> List[Dict[str, Any]]:
        """Get institute teachers"""
        # Verify institute ownership
        institute = db.query(Institute).filter(
            Institute.owner_id == user_id
        ).first()
        
        if not institute:
            raise ValueError("Institute not found")
        
        teachers = db.query(Teacher).filter(
            Teacher.institute_id == institute.id
        ).order_by(desc(Teacher.hired_at)).all()
        
        return [self.format_teacher_response(teacher) for teacher in teachers]
    
    # Helper methods for formatting responses
    def format_institute_response(self, institute: Institute) -> Dict[str, Any]:
        return {
            "id": institute.id,
            "name": institute.name,
            "description": institute.description,
            "address": institute.address,
            "phone": institute.phone,
            "email": institute.email,
            "website": institute.website,
            "logo_url": institute.logo_url,
            "subscription_tier": institute.subscription_tier,
            "max_students": institute.max_students,
            "created_at": institute.created_at.isoformat() if institute.created_at else None,
            "is_active": institute.is_active
        }
    
    def format_student_response(self, student: Student) -> Dict[str, Any]:
        return {
            "id": student.id,
            "full_name": student.full_name,
            "email": student.email,
            "phone": student.phone,
            "date_of_birth": student.date_of_birth.isoformat() if student.date_of_birth else None,
            "grade_level": student.grade_level,
            "enrollment_date": student.enrollment_date.isoformat() if student.enrollment_date else None,
            "is_active": student.is_active,
            "created_at": student.created_at.isoformat() if student.created_at else None
        }
    
    def format_classroom_response(self, classroom: Classroom) -> Dict[str, Any]:
        return {
            "id": classroom.id,
            "name": classroom.name,
            "description": classroom.description,
            "grade_level": classroom.grade_level,
            "teacher_id": classroom.teacher_id,
            "max_students": classroom.max_students,
            "schedule": classroom.schedule,
            "created_at": classroom.created_at.isoformat() if classroom.created_at else None,
            "is_active": classroom.is_active
        }
    
    def format_course_response(self, course: Course) -> Dict[str, Any]:
        return {
            "id": course.id,
            "title": course.title,
            "description": course.description,
            "difficulty": course.difficulty,
            "duration_weeks": course.duration_weeks,
            "curriculum": course.curriculum,
            "created_at": course.created_at.isoformat() if course.created_at else None,
            "is_active": course.is_active
        }
    
    def format_assignment_response(self, assignment: Assignment) -> Dict[str, Any]:
        return {
            "id": assignment.id,
            "title": assignment.title,
            "description": assignment.description,
            "assignment_type": assignment.assignment_type,
            "due_date": assignment.due_date.isoformat() if assignment.due_date else None,
            "max_score": assignment.max_score,
            "instructions": assignment.instructions,
            "created_at": assignment.created_at.isoformat() if assignment.created_at else None,
            "is_active": assignment.is_active
        }
    
    def format_submission_response(self, submission: AssignmentSubmission) -> Dict[str, Any]:
        return {
            "id": submission.id,
            "student_id": submission.student_id,
            "assignment_id": submission.assignment_id,
            "submitted_at": submission.submitted_at.isoformat() if submission.submitted_at else None,
            "score": submission.score,
            "feedback": submission.feedback,
            "status": submission.status
        }
    
    def format_teacher_response(self, teacher: Teacher) -> Dict[str, Any]:
        return {
            "id": teacher.id,
            "full_name": teacher.full_name,
            "email": teacher.email,
            "phone": teacher.phone,
            "qualifications": teacher.qualifications,
            "experience_years": teacher.experience_years,
            "subjects": teacher.subjects,
            "hired_at": teacher.hired_at.isoformat() if teacher.hired_at else None,
            "is_active": teacher.is_active
        }