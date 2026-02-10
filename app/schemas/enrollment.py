from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class EnrollmentCreate(BaseModel):
    course_id: int


class EnrollmentResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    created_at: datetime
    user_name: Optional[str] = None
    course_title: Optional[str] = None

    class Config:
        from_attributes = True


class EnrollmentAdminResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    user_email: str
    course_id: int
    course_title: str
    course_code: str
    created_at: datetime

    class Config:
        from_attributes = True