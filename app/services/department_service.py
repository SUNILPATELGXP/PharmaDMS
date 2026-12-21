
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models import Department, User


class DepartmentService:

    @staticmethod
    def create_department(db: Session, department_data):

        existing = db.scalar(
            select(Department).where(
                Department.name == department_data.name
            )
        )

        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Department already exists"
            )

        department = Department(
            name=department_data.name,
            description=department_data.description
        )

        db.add(department)
        db.commit()
        db.refresh(department)

        return department

    @staticmethod
    def get_all_departments(db: Session):

        statement = select(Department).order_by(Department.id.desc())

        return db.scalars(statement).all()

    @staticmethod
    def get_department_by_id(db: Session, department_id: int):

        department = db.get(Department, department_id)

        if not department:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found"
            )

        return department

    @staticmethod
    def update_department(
        db: Session,
        department_id: int,
        department_data
    ):

        department = db.get(Department, department_id)

        if not department:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found"
            )

        existing = db.scalar(
            select(Department).where(
                Department.name == department_data.name,
                Department.id != department_id
            )
        )

        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Department name already exists"
            )

        department.name = department_data.name
        department.description = department_data.description

        db.commit()
        db.refresh(department)

        return department

    @staticmethod
    def delete_department(db: Session, department_id: int):

        department = db.get(Department, department_id)

        if not department:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found"
            )

        # Check whether users are assigned to this department
        assigned_user = db.scalar(
            select(User.id).where(
                User.department_id == department_id
            ).limit(1)
        )

        if assigned_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete department because users are assigned to it"
            )

        db.delete(department)
        db.commit()

        return True
