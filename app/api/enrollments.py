from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.models.user import User
from app.dependencies import require_student, require_admin
from app.services import enrollment_service
from app.services.exceptions import BusinessLogicError
from app.schemas import EnrollmentCreate, EnrollmentResponse, EnrollmentAdminResponse

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])

# ==========================================
# STUDENT ENDPOINTS
# ==========================================

@router.post("/", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def enroll_in_course(
    enrollment_data: EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student)
):
    """
    Enroll the current student in a course.
    """
    try:
        enrollment = enrollment_service.enroll_student(
            db=db,
            user_id=current_user.id,
            course_id=enrollment_data.course_id
        )
        return enrollment
    
    except BusinessLogicError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def deregister_from_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_student)
):
    """
    Deregister the current student from a course.
    """
    try:
        enrollment_service.deregister_student(
            db=db,
            user_id=current_user.id,
            course_id=course_id
        )
        return None  # 204 No Content
    
    except BusinessLogicError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ==========================================
# ADMIN ENDPOINTS
# ==========================================

@router.get("/admin/all", response_model=List[EnrollmentAdminResponse])
def get_all_enrollments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get all enrollments in the system (admin only).
    """
    enrollments = enrollment_service.get_all_enrollments(db, skip=skip, limit=limit)
    
    # Enrich with user and course names
    result = []
    for e in enrollments:
        result.append(EnrollmentAdminResponse(
            id=e.id,
            user_id=e.user_id,
            user_name=e.user.name,
            user_email=e.user.email,
            course_id=e.course_id,
            course_title=e.course.title,
            course_code=e.course.code,
            created_at=e.created_at
        ))
    
    return result

@router.get("/admin/course/{course_id}", response_model=List[EnrollmentAdminResponse])
def get_course_enrollments(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get all enrollments for a specific course (admin only).
    """
    enrollments = enrollment_service.get_course_enrollments(db, course_id)
    
    result = []
    for e in enrollments:
        result.append(EnrollmentAdminResponse(
            id=e.id,
            user_id=e.user_id,
            user_name=e.user.name,
            user_email=e.user.email,
            course_id=e.course_id,
            course_title=e.course.title,
            course_code=e.course.code,
            created_at=e.created_at
        ))
    
    return result

@router.delete("/admin/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_student_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Remove a student from a course (admin only).
    """
    try:
        enrollment_service.remove_student_from_course(db, enrollment_id)
        return None
    
    except BusinessLogicError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
