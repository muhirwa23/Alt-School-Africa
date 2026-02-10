from fastapi import APIRouter, Depends
from app.models.user import User
from app.schemas import UserResponse
from app.dependencies import get_current_active_user

router = APIRouter(prefix="/users", tags=["Users"])

# ==========================================
# GET CURRENT USER PROFILE
# ==========================================

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_active_user)):
    """
    Get the currently authenticated user's profile.
    """
    return current_user
