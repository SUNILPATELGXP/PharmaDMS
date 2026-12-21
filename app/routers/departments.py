
from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.core.permissions import require_roles

from app.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse
)

from app.services.department_service import DepartmentService


router = APIRouter(
    prefix="/admin/departments",
    tags=["Department Management"],
    dependencies=[Depends(require_roles("Admin"))]
)


@router.post(
    "",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_department(
    department_data: DepartmentCreate,
    db: Session = Depends(get_db)
):

    return DepartmentService.create_department(
        db,
        department_data
    )


@router.get(
    "",
    response_model=list[DepartmentResponse]
)
def get_all_departments(
    db: Session = Depends(get_db)
):

    return DepartmentService.get_all_departments(db)


@router.get(
    "/{department_id}",
    response_model=DepartmentResponse
)
def get_department(
    department_id: int,
    db: Session = Depends(get_db)
):

    return DepartmentService.get_department_by_id(
        db,
        department_id
    )


@router.put(
    "/{department_id}",
    response_model=DepartmentResponse
)
def update_department(
    department_id: int,
    department_data: DepartmentUpdate,
    db: Session = Depends(get_db)
):

    return DepartmentService.update_department(
        db,
        department_id,
        department_data
    )


@router.delete(
    "/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_department(
    department_id: int,
    db: Session = Depends(get_db)
):

    DepartmentService.delete_department(db, department_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
