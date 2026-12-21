
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    UploadFile,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.core.security import get_current_user
from app.models import User
from app.schemas.document_activity import (
    AttachmentResponse,
    CommentCreate,
    CommentResponse,
    AuditLogResponse,
)
from app.services.document_activity_service import (
    upload_attachment,
    get_attachments,
    get_attachment,
    delete_attachment,
    add_comment,
    get_comments,
    get_audit_logs,
)


router = APIRouter(tags=["Document Activities"])


# ---------------- ATTACHMENTS ----------------

@router.post(
    "/documents/{document_id}/attachments",
    response_model=AttachmentResponse
)
async def upload_document_attachment(
    document_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await upload_attachment(
        db,
        document_id,
        file,
        current_user
    )


@router.get(
    "/documents/{document_id}/attachments",
    response_model=list[AttachmentResponse]
)
def list_document_attachments(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_attachments(db, document_id, current_user)


@router.get("/attachments/{attachment_id}/download")
def download_document_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    attachment = get_attachment(db, attachment_id, current_user)

    file_path = Path(attachment.file_path)

    if not file_path.is_file():
        from fastapi import HTTPException
        raise HTTPException(
            status_code=404,
            detail="File not found on server"
        )

    return FileResponse(
        path=str(file_path),
        filename=attachment.file_name,
        media_type=attachment.file_type or "application/octet-stream"
    )


@router.delete("/attachments/{attachment_id}")
def remove_document_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_attachment(db, attachment_id, current_user)


# ---------------- COMMENTS ----------------

@router.post(
    "/documents/{document_id}/comments",
    response_model=CommentResponse
)
def create_document_comment(
    document_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    comment = add_comment(
        db,
        document_id,
        payload.comment,
        current_user
    )

    return {
        "id": comment.id,
        "document_id": comment.document_id,
        "user_id": comment.user_id,
        "user_name": current_user.name,
        "comment": comment.comment
    }


@router.get(
    "/documents/{document_id}/comments",
    response_model=list[CommentResponse]
)
def list_document_comments(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_comments(db, document_id, current_user)


# ---------------- AUDIT LOGS ----------------

@router.get(
    "/documents/{document_id}/audit-logs",
    response_model=list[AuditLogResponse]
)
def list_document_audit_logs(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_audit_logs(db, document_id, current_user)
