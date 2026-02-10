from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Optional

from app.models.course import Course
from app.services.exceptions import BusinessLogicError


def create_course(
    db: Session,
    title: str,
    code: str,
    capacity: int
) -> Course:

    if capacity <= 0:
        raise BusinessLogicError("Capacity must be greater than 0")

    existing = db.query(Course).filter(Course.code == code).first()
    if existing:
        raise BusinessLogicError("Course code already exists")

    db_course = Course(
        title=title,
        code=code,
        capacity=capacity,
        is_active=True
    )

    try:
        db.add(db_course)
        db.commit()
        db.refresh(db_course)
    except IntegrityError:
        db.rollback()
        raise BusinessLogicError("Course code already exists")

    return db_course


def get_active_courses(db: Session, skip: int = 0, limit: int = 100) -> List[Course]:
    return (
        db.query(Course)
        .filter(Course.is_active == True)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_course_by_id(db: Session, course_id: int) -> Optional[Course]:
    return db.query(Course).filter(Course.id == course_id).first()


def get_course_by_code(db: Session, code: str) -> Optional[Course]:
    return db.query(Course).filter(Course.code == code).first()


def update_course(
    db: Session,
    course_id: int,
    title: Optional[str] = None,
    capacity: Optional[int] = None,
    is_active: Optional[bool] = None
) -> Course:

    course = get_course_by_id(db, course_id)
    if not course:
        raise BusinessLogicError("Course not found")

    if title is not None:
        course.title = title

    if capacity is not None:
        if capacity <= 0:
            raise BusinessLogicError("Capacity must be greater than 0")
        current_enrollments = len(course.enrollments)
        if capacity < current_enrollments:
            raise BusinessLogicError(
                f"Cannot set capacity below current enrollment count ({current_enrollments})"
            )
        course.capacity = capacity

    if is_active is not None:
        course.is_active = is_active

    db.commit()
    db.refresh(course)
    return course


def get_enrollment_count(db: Session, course_id: int) -> int:
    course = get_course_by_id(db, course_id)
    if not course:
        return 0
    return len(course.enrollments)