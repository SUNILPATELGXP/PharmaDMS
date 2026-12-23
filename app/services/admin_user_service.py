
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from fastapi import HTTPException, status

from app.models import User, Role, Department
from app.core.security import hash_password


class AdminUserService:

    @staticmethod
    def create_user(db: Session, user_data):

        # Check duplicate email
        existing_user = db.scalar(
            select(User).where(User.email == user_data.email)
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        # Validate role
        role = db.get(Role, user_data.role_id)

        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )

        # Validate department
        if user_data.department_id is not None:
            department = db.get(Department, user_data.department_id)

            if not department:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Department not found"
                )

        # Create user
        new_user = User(
            name=user_data.name,
            email=user_data.email,
            hashed_password=hash_password(user_data.password),
            role_id=user_data.role_id,
            department_id=user_data.department_id,
            is_active=True
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    @staticmethod
    def get_all_users(db: Session):

        statement = (
            select(User)
            .options(
                selectinload(User.roles),
                selectinload(User.departments)
            )
            .order_by(User.id.desc())
        )

        return db.scalars(statement).all()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int):

        statement = (
            select(User)
            .options(
                selectinload(User.roles),
                selectinload(User.departments)
            )
            .where(User.id == user_id)
        )

        user = db.scalar(statement)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return user


    @staticmethod
    def update_user(db: Session, user_id: int, user_data):

        # Get user using URL user_id
        user = db.get(User, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Check duplicate email excluding current user
        existing_user = db.scalar(
            select(User).where(
                User.email == user_data.email,
                User.id != user_id
            )
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        # Validate role
        role = db.get(Role, user_data.role_id)

        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )

        # Validate department
        if user_data.department_id is not None:
            department = db.get(Department, user_data.department_id)

            if not department:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Department not found"
                )

        # Update user details
        user.name = user_data.name
        user.email = user_data.email
        user.role_id = user_data.role_id
        user.department_id = user_data.department_id

        db.commit()
        db.refresh(user)

        return user

    @staticmethod
    def update_user_status(
        db: Session,
        user_id: int,
        is_active: bool,
        current_user_id: int
    ):

        user = db.get(User, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Prevent admin from deactivating own account
        if user.id == current_user_id and not is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot deactivate your own account"
            )

        user.is_active = is_active

        db.commit()
        db.refresh(user)

        return user
