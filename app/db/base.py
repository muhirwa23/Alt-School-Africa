from app.db.base_class import Base
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment

# This ensures all models are imported when 'app.db.base' is imported
# which allows Alembic to detect them.
