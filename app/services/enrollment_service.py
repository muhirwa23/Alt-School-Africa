from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Optional

from app.models.enrollment import Enrollment
from app.models.course import Course
from app.models.user import User
from app.services.exceptions import BusinessLogicError


def enroll_student(db: Session, user_id: int, course_id: int) -> Enrollment:
    """
    Enroll a student in a course.
    Rules: course must exist, be active, not full, and no duplicate enrollment.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise BusinessLogicError("Course not found")

    if not course.is_active:
        raise BusinessLogicError("Course is not active")

    existing = db.query(Enrollment).filter(
        Enrollment.user_id == user_id,
        Enrollment.course_id == course_id
    ).first()
    if existing:
        raise BusinessLogicError("Already enrolled in this course")

    current_count = db.query(Enrollment).filter(
        Enrollment.course_id == course_id
    ).count()
    if current_count >= course.capacity:
        raise BusinessLogicError("Course is full")

    enrollment = Enrollment(
        user_id=user_id,
        course_id=course_id
    )

    try:
        db.add(enrollment)
        db.commit()
        db.refresh(enrollment)
    except IntegrityError:
        db.rollback()
        raise BusinessLogicError("Already enrolled or course is full")

    return enrollment


def deregister_student(db: Session, user_id: int, course_id: int) -> None:
    """Remove a student from a course (student self-service)."""
    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == user_id,
        Enrollment.course_id == course_id
    ).first()

    if not enrollment:
        raise BusinessLogicError("Not enrolled in this course")

    db.delete(enrollment)
    db.commit()


def get_all_enrollments(db: Session, skip: int = 0, limit: int = 100) -> List[Enrollment]:
    """Get all enrollments (admin view)."""
    return db.query(Enrollment).offset(skip).limit(limit).all()


def get_course_enrollments(db: Session, course_id: int) -> List[Enrollment]:
    """Get all students enrolled in a specific course."""
    return db.query(Enrollment).filter(Enrollment.course_id == course_id).all()


def remove_student_from_course(db: Session, enrollment_id: int) -> None:
    """Admin removes a student from a course."""
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise BusinessLogicError("Enrollment not found")

    db.delete(enrollment)
    db.commit()