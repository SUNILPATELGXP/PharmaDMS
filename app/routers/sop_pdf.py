
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.dependencies import get_current_user
from app.models import Document, User
from app.services.sop_pdf_service import generate_sop_pdf


router = APIRouter(
    prefix="/documents",
    tags=["SOP PDF"]
)


@router.get("/{document_id}/sop-pdf")
def download_sop_pdf(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    # Only approved/effective SOP can be downloaded
    if document.status != "Effective":
        raise HTTPException(
            status_code=400,
            detail="SOP PDF is available only for Effective documents"
        )

    # Initiator can access only their own document
    if (
        current_user.role.name == "Initiator"
        and document.created_by != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot access this document"
        )

    file_path = generate_sop_pdf(db, document)

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=Path(file_path).name
    )
