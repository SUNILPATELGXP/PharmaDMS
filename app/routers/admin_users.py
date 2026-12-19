from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.core.permissions import require_roles
from app.core.security import get_current_user

from app.models.user import User
from app.schemas.admin_user import AdminUserCreate, AdminUserResponse, AdminUserStatusUpdate, AdminUserUpdate
from app.services.admin_user_service import AdminUserService

router = APIRouter(prefix="/admin/users", tags= ["Admin User Management"], dependencies=[Depends(require_roles("Admin"))])


@router.post("", response_model=AdminUserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data:AdminUserCreate, db:Session=Depends(get_db))

    user = AdminUserService.create_user(db, user_data)

    return {
        "id" : user.id,
        "name" : user.name,
        "email" : user.email,
        "role" : user.roles.name,
        "department" : user.departments.name if user.departments else None,
        "is_active" : user.is_active

    }

@router.get("", response_model=list[AdminUserResponse])
def get_all_users(db:Session= Depends(get_db)):

    users = AdminUserService.get_all_users(db)

    return [
        {
              "id" : user.id,
                "name" : user.name,
                "email" : user.email,
                "role" : user.roles.name,
                "department" : user.departments.name if user.departments else None,
                "is_active" : user.is_active
        }
        for user in users
    ]
