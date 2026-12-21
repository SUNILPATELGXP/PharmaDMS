
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.core.security import get_current_user
from app.core.permissions import require_roles

from app.models import User

from app.schemas.workflow import (
    HODReviewRequest,
    QAReviewRequest,
    WorkflowResponse
)

from app.schemas.document import DocumentResponse

from app.services.workflow_service import WorkflowService


router = APIRouter(
    prefix="/documents",
    tags=["Document Workflow"]
)


@router.post(
    "/{document_id}/submit",
    response_model=DocumentResponse
)
def submit_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Initiator")
    )
):

    return WorkflowService.submit_document(
        db,
        document_id,
        current_user
    )


@router.post(
    "/{document_id}/hod-review",
    response_model=DocumentResponse
)
def hod_review(
    document_id: int,
    review_data: HODReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("HOD")
    )
):

    return WorkflowService.hod_review(
        db,
        document_id,
        review_data,
        current_user
    )


@router.post(
    "/{document_id}/qa-review",
    response_model=DocumentResponse
)
def qa_review(
    document_id: int,
    review_data: QAReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("QA")
    )
):

    return WorkflowService.qa_review(
        db,
        document_id,
        review_data,
        current_user
    )


@router.get(
    "/{document_id}/workflow",
    response_model=list[WorkflowResponse]
)
def get_workflow_history(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Initiator", "HOD", "QA")
    )
):

    return WorkflowService.get_workflow_history(
        db,
        document_id,
        current_user
    )
