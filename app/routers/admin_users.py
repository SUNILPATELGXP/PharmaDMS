from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.core.permissions import require_roles
from app.core.security import get_current_user

from app.models import User, Role
from app.schemas.admin_user import AdminUserCreate, AdminUserResponse, AdminUserStatusUpdate, AdminUserUpdate
from app.services.admin_user_service import AdminUserService

router = APIRouter(prefix="/admin/users", tags= ["Admin User Management"], dependencies=[Depends(require_roles("Admin"))])

@router.get("/roles")
def get_roles(db: Session = Depends(get_db)):

    roles = db.query(Role).order_by(Role.id.asc()).all()

    return [
        {
            "id": role.id,
            "name": role.name
        }
        for role in roles
    ]

@router.post("", response_model=AdminUserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data:AdminUserCreate, db:Session=Depends(get_db)):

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


@router.get("/{user_id}", response_model=AdminUserResponse)
def get_user(user_id:int, db:Session=Depends(get_db)):

    user = AdminUserService.get_user_by_id(db, user_id)

    return {
        "id" : user.id,
        "name" : user.name,
        "email" : user.email,
        "role" : user.roles.name,
        "department" : user.departments.name if user.departments else None,
        "is_active" : user.is_active
    }


@router.put("/{user_id}", response_model=AdminUserResponse)
def update_user(
    user_id: int,
    user_data: AdminUserUpdate,
    db: Session = Depends(get_db)
):

    user = AdminUserService.update_user(
        db,
        user_id,
        user_data
    )

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.roles.name,
        "department": user.departments.name if user.departments else None,
        "is_active": user.is_active
    }


@router.patch("/{user_id}/status", response_model=AdminUserResponse)
def update_user_status(
    user_id: int,
    status_data: AdminUserStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    user = AdminUserService.update_user_status(
        db=db,
        user_id=user_id,
        is_active=status_data.is_active,
        current_user_id=current_user.id
    )

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role.name,
        "department": user.department.name if user.department else None,
        "is_active": user.is_active
    }





