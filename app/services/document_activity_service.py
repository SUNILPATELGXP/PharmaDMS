
import os
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models import (
    Document,
    DocumentAttachment,
    DocumentComment,
    AuditLog,
    User,
)


UPLOAD_DIR = Path("uploads/document_attachments")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}


def get_document_access(
    db: Session,
    document_id: int,
    current_user: User
) -> Document:

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    role_name = current_user.roles.name

    if role_name == "Initiator" and document.created_by != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot access this document"
        )

    return document


def create_audit_log(
    db: Session,
    user_id: int,
    document_id: int,
    action: str,
    description: str
):
    log = AuditLog(
        user_id=user_id,
        document_id=document_id,
        action=action,
        description=description
    )

    db.add(log)


# ---------------- ATTACHMENTS ----------------

async def upload_attachment(
    db: Session,
    document_id: int,
    file: UploadFile,
    current_user: User
):
    get_document_access(db, document_id, current_user)

    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()

    if not original_name or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOC and DOCX files are allowed"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 10 MB"
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_name = f"{uuid.uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / stored_name

    try:
        file_path.write_bytes(content)

        attachment = DocumentAttachment(
            document_id=document_id,
            uploaded_by=current_user.id,
            file_name=original_name,
            file_path=str(file_path),
            file_type=file.content_type
        )

        db.add(attachment)

        create_audit_log(
            db,
            current_user.id,
            document_id,
            "ATTACHMENT_UPLOADED",
            f"Attachment uploaded: {original_name}"
        )

        db.commit()
        db.refresh(attachment)

        return attachment

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise

    finally:
        await file.close()


def get_attachments(
    db: Session,
    document_id: int,
    current_user: User
):
    get_document_access(db, document_id, current_user)

    return db.query(DocumentAttachment).filter(
        DocumentAttachment.document_id == document_id
    ).order_by(DocumentAttachment.id.desc()).all()


def get_attachment(
    db: Session,
    attachment_id: int,
    current_user: User
):
    attachment = db.query(DocumentAttachment).filter(
        DocumentAttachment.id == attachment_id
    ).first()

    if not attachment:
        raise HTTPException(
            status_code=404,
            detail="Attachment not found"
        )

    get_document_access(db, attachment.document_id, current_user)

    return attachment


def delete_attachment(
    db: Session,
    attachment_id: int,
    current_user: User
):
    attachment = get_attachment(db, attachment_id, current_user)

    if (
        current_user.roles.name != "Admin"
        and attachment.uploaded_by != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You can delete only your own attachments"
        )

    file_path = Path(attachment.file_path).resolve()
    upload_root = UPLOAD_DIR.resolve()

    # Prevent deleting files outside the attachment directory.
    if upload_root not in file_path.parents:
        raise HTTPException(
            status_code=400,
            detail="Invalid attachment path"
        )

    document_id = attachment.document_id
    file_name = attachment.file_name

    try:
        db.delete(attachment)

        create_audit_log(
            db,
            current_user.id,
            document_id,
            "ATTACHMENT_DELETED",
            f"Attachment deleted: {file_name}"
        )

        db.commit()

        if file_path.is_file():
            file_path.unlink()

        return {"message": "Attachment deleted successfully"}

    except Exception:
        db.rollback()
        raise


# ---------------- COMMENTS ----------------

def add_comment(
    db: Session,
    document_id: int,
    comment_text: str,
    current_user: User
):
    get_document_access(db, document_id, current_user)

    cleaned_comment = comment_text.strip()

    if not cleaned_comment:
        raise HTTPException(
            status_code=400,
            detail="Comment cannot be empty"
        )

    comment = DocumentComment(
        document_id=document_id,
        user_id=current_user.id,
        comment=cleaned_comment
    )

    db.add(comment)

    create_audit_log(
        db,
        current_user.id,
        document_id,
        "COMMENT_ADDED",
        "A comment was added to the document"
    )

    db.commit()
    db.refresh(comment)

    return comment


def get_comments(
    db: Session,
    document_id: int,
    current_user: User
):
    get_document_access(db, document_id, current_user)

    results = (
        db.query(DocumentComment, User.name)
        .join(User, User.id == DocumentComment.user_id)
        .filter(DocumentComment.document_id == document_id)
        .order_by(DocumentComment.id.desc())
        .all()
    )

    return [
        {
            "id": comment.id,
            "document_id": comment.document_id,
            "user_id": comment.user_id,
            "user_name": user_name,
            "comment": comment.comment
        }
        for comment, user_name in results
    ]


# ---------------- AUDIT LOGS ----------------

def get_audit_logs(
    db: Session,
    document_id: int,
    current_user: User
):
    get_document_access(db, document_id, current_user)

    return db.query(AuditLog).filter(
        AuditLog.document_id == document_id
    ).order_by(AuditLog.id.desc()).all()
