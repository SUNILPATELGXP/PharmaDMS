
from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.core.permissions import require_roles
from app.core.security import get_current_user
from app.models import User

from app.schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse
)

from app.services.document_service import DocumentService


router = APIRouter(
    prefix="/documents",
    tags=["Document Management"],
    dependencies=[
        Depends(require_roles("Admin", "Initiator", "HOD", "QA"))
    ]
)


@router.post(
    "",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_document(
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Initiator")
    )
):

    return DocumentService.create_document(
        db,
        document_data,
        current_user
    )


@router.get(
    "",
    response_model=list[DocumentResponse]
)
def get_all_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return DocumentService.get_all_documents(
        db,
        current_user
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return DocumentService.get_document_by_id(
        db,
        document_id,
        current_user
    )


@router.put(
    "/{document_id}",
    response_model=DocumentResponse
)
def update_document(
    document_id: int,
    document_data: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Initiator")
    )
):

    return DocumentService.update_document(
        db,
        document_id,
        document_data,
        current_user
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Initiator")
    )
):

    DocumentService.delete_document(
        db,
        document_id,
        current_user
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
