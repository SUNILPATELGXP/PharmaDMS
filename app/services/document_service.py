
from uuid import uuid4
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from fastapi import HTTPException, status

from app.models import Document, User


class DocumentService:

    @staticmethod
    def generate_document_number():

        year = datetime.now(timezone.utc).year
        unique_code = uuid4().hex[:8].upper()

        return f"DOC-{year}-{unique_code}"

    @staticmethod
    def create_document(
        db: Session,
        document_data,
        current_user: User
    ):

        document = Document(
            title=document_data.title,
            document_number=DocumentService.generate_document_number(),
            description=document_data.description,
            document_type=document_data.document_type,
            status="Draft",
            created_by=current_user.id,
            current_version=1
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    @staticmethod
    def get_all_documents(
        db: Session,
        current_user: User
    ):

        statement = select(Document)

        # Initiator can see only their own documents
        if current_user.roles.name == "Initiator":
            statement = statement.where(
                Document.created_by == current_user.id
            )

        statement = statement.order_by(Document.id.desc())

        return db.scalars(statement).all()

    @staticmethod
    def get_document_by_id(
        db: Session,
        document_id: int,
        current_user: User
    ):

        document = db.get(Document, document_id)

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # Initiator can view only their own documents
        if (
            current_user.roles.name == "Initiator"
            and document.created_by != current_user.id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot access this document"
            )

        return document

    @staticmethod
    def update_document(
        db: Session,
        document_id: int,
        document_data,
        current_user: User
    ):

        document = db.get(Document, document_id)

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # Only Admin or document owner Initiator can update
        if current_user.roles.name == "Initiator":
            if document.created_by != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You cannot update this document"
                )

        elif current_user.role.name != "Admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to update documents"
            )

        # Only Draft documents can be updated
        if document.status != "Draft":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only Draft documents can be updated"
            )

        document.title = document_data.title
        document.description = document_data.description
        document.document_type = document_data.document_type

        db.commit()
        db.refresh(document)

        return document

    @staticmethod
    def delete_document(
        db: Session,
        document_id: int,
        current_user: User
    ):

        document = db.get(Document, document_id)

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # Only Admin or document owner Initiator can delete
        if current_user.roles.name == "Initiator":
            if document.created_by != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You cannot delete this document"
                )

        elif current_user.role.name != "Admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete documents"
            )

        if document.status != "Draft":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only Draft documents can be deleted"
            )

        db.delete(document)
        db.commit()

        return True
