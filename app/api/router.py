from fastapi import APIRouter

# Import all sub-routers
from app.api import auth, users, courses, enrollments

# Create main API router
api_router = APIRouter()

# Include all sub-routers
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(courses.router)
api_router.include_router(enrollments.router)
