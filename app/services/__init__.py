from app.services.user_service import create_user, get_user_by_email, get_user_by_id
from app.services.course_service import (
    create_course,
    get_active_courses,
    get_course_by_id,
    update_course,
)
from app.services.enrollment_service import (
    enroll_student,
    deregister_student,
    get_all_enrollments,
    get_course_enrollments,
    remove_student_from_course,
)
from app.services.exceptions import BusinessLogicError