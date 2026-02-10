from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.models.user import User
from app.dependencies import get_current_active_user, require_admin
from app.services import course_service
from app.services.exceptions import BusinessLogicError
from app.schemas import CourseCreate, CourseUpdate, CourseResponse

router = APIRouter(prefix="/courses", tags=["Courses"])

# ==========================================
# PUBLIC ENDPOINTS
# ==========================================

@router.get("/", response_model=List[CourseResponse])
def list_courses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all active courses (public access).
    """
    courses = course_service.get_active_courses(db, skip=skip, limit=limit)
    
    # Add enrolled_count to each course
    result = []
    for course in courses:
        course_data = CourseResponse.from_orm(course)
        course_data.enrolled_count = len(course.enrollments)
        result.append(course_data)
    
    return result

@router.get("/{course_id}", response_model=CourseResponse)
def get_course(course_id: int, db: Session = Depends(get_db)):
    """
    Get a specific course by ID (public access).
    """
    course = course_service.get_course_by_id(db, course_id)
    if not course or not course.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    course_data = CourseResponse.from_orm(course)
    course_data.enrolled_count = len(course.enrollments)
    return course_data

# ==========================================
# ADMIN ENDPOINTS
# ==========================================

@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(
    course_data: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new course (admin only).
    """
    try:
        course = course_service.create_course(
            db=db,
            title=course_data.title,
            code=course_data.code,
            capacity=course_data.capacity
        )
        return course
    
    except BusinessLogicError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.patch("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update course details (admin only).
    """
    try:
        course = course_service.update_course(
            db=db,
            course_id=course_id,
            title=course_data.title,
            capacity=course_data.capacity,
            is_active=course_data.is_active
        )
        return course
    
    except BusinessLogicError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
