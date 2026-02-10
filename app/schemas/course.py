from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# Line 1: Request schema for creating a course
class CourseCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200, description="Course title")
    code: str = Field(..., min_length=2, max_length=50, description="Unique course code (e.g., CS101)")
    capacity: int = Field(..., gt=0, description="Must be greater than 0")

# Line 2: Request schema for updating (all optional)
class CourseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    code: Optional[str] = Field(None, min_length=2, max_length=50)
    capacity: Optional[int] = Field(None, gt=0)
    is_active: Optional[bool] = None

# Line 3: Response schema
class CourseResponse(BaseModel):
    id: int
    title: str
    code: str
    capacity: int
    is_active: bool
    created_at: datetime
    
    # Computed field: current enrollment count
    # We don't store this in DB, we calculate it from enrollments relationship
    enrolled_count: int = 0
    
    class Config:
        from_attributes = True