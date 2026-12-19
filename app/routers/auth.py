from fastapi import APIRouter, Depends, HTTPException,status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.user import User
from app.database.db import get_db
from app.schemas.auth import LoginRequest, TokenResponse, UserProfileResponse
from app.core.security import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db:Session=Depends(get_db)):
    user = db.scalar(select(User).where(User.email == request.email))

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                             detail = "Invalid email or password")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                             detail = "Your account is InActive")

    if not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                             detail = "Invalid email or password")

    access_token = create_access_token(data = {"sub" : str(user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "is_active": current_user.is_active,
        "role": current_user.roles.name,
        "department": (
            current_user.departments.name
            if current_user.departments else None
        )
    }