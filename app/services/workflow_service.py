
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models import (
    Document,
    DocumentWorkflow,
    DocumentVersion,
    User,
    Role
)


class WorkflowService:

    @staticmethod
    def get_document(db: Session, document_id: int):

        document = db.get(Document, document_id)

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        return document

    @staticmethod
    def find_reviewer(
        db: Session,
        role_name: str,
        department_id: int | None
    ):

        role = db.scalar(
            select(Role).where(Role.name == role_name)
        )

        if not role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"{role_name} role is not configured"
            )

        statement = select(User).where(
            User.role_id == role.id,
            User.is_active.is_(True)
        )

        if department_id is not None:
            statement = statement.where(
                User.department_id == department_id
            )

        reviewer = db.scalars(statement.order_by(User.id)).first()

        if not reviewer:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"No active {role_name} user found for this department"
            )

        return reviewer

    @staticmethod
    def get_latest_workflow(db: Session, document_id: int):

        statement = (
            select(DocumentWorkflow)
            .where(DocumentWorkflow.document_id == document_id)
            .order_by(DocumentWorkflow.id.desc())
        )

        return db.scalars(statement).first()

    @staticmethod
    def submit_document(
        db: Session,
        document_id: int,
        current_user: User
    ):

        document = WorkflowService.get_document(db, document_id)

        # Initiator can submit only their own document
        if document.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can submit only your own document"
            )

        if document.status not in ["Draft", "Returned to Initiator"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document cannot be submitted in its current status"
            )

        reviewer = WorkflowService.find_reviewer(
            db=db,
            role_name="HOD",
            department_id=current_user.department_id
        )

        document.status = "Pending HOD"

        workflow = DocumentWorkflow(
            document_id=document.id,
            assigned_to=reviewer.id,
            action="submitted",
            stage="HOD",
            remarks=None
        )

        db.add(workflow)
        db.commit()
        db.refresh(document)

        return document

    @staticmethod
    def hod_review(
        db: Session,
        document_id: int,
        review_data,
        current_user: User
    ):

        document = WorkflowService.get_document(db, document_id)

        if document.status != "Pending HOD":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document is not pending for HOD review"
            )

        latest_workflow = WorkflowService.get_latest_workflow(
            db,
            document_id
        )

        if not latest_workflow or latest_workflow.assigned_to != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This document is not assigned to you"
            )

        if review_data.action == "forward":

            reviewer = WorkflowService.find_reviewer(
                db=db,
                role_name="QA",
                department_id=current_user.department_id
            )

            document.status = "Pending QA"
            assigned_to = reviewer.id
            stage = "QA"
            action = "forwarded"

        else:

            document.status = "Returned to Initiator"
            assigned_to = document.created_by
            stage = "Initiator"
            action = "returned"

        workflow = DocumentWorkflow(
            document_id=document.id,
            assigned_to=assigned_to,
            action=action,
            stage=stage,
            remarks=review_data.remarks
        )

        db.add(workflow)
        db.commit()
        db.refresh(document)

        return document

    @staticmethod
    def qa_review(
        db: Session,
        document_id: int,
        review_data,
        current_user: User
    ):

        document = WorkflowService.get_document(db, document_id)

        if document.status != "Pending QA":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document is not pending for QA review"
            )

        latest_workflow = WorkflowService.get_latest_workflow(
            db,
            document_id
        )

        if not latest_workflow or latest_workflow.assigned_to != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This document is not assigned to you"
            )

        if review_data.action == "return":

            document.status = "Returned to Initiator"

            workflow = DocumentWorkflow(
                document_id=document.id,
                assigned_to=document.created_by,
                action="returned",
                stage="Initiator",
                remarks=review_data.remarks
            )

        else:

            # Find previous effective SOPs with the same title and type
            previous_documents = db.scalars(
                select(Document).where(
                    Document.id != document.id,
                    Document.title == document.title,
                    Document.document_type == document.document_type,
                    Document.status == "Effective"
                )
            ).all()

            previous_document_ids = [
                previous.id for previous in previous_documents
            ]

            for previous in previous_documents:
                previous.status = "Obsolete"

            # Mark previous effective versions as obsolete
            if previous_document_ids:

                previous_versions = db.scalars(
                    select(DocumentVersion).where(
                        DocumentVersion.document_id.in_(
                            previous_document_ids
                        ),
                        DocumentVersion.status == "Effective"
                    )
                ).all()

                for version in previous_versions:
                    version.status = "Obsolete"

            document.status = "Effective"

            # Create approved version if it does not exist
            current_version = db.scalar(
                select(DocumentVersion).where(
                    DocumentVersion.document_id == document.id,
                    DocumentVersion.version_number == document.current_version
                )
            )

            if not current_version:

                version = DocumentVersion(
                    document_id=document.id,
                    version_number=document.current_version,
                    file_path=None,
                    change_summary="Initial approved version",
                    status="Effective",
                    created_by=document.created_by
                )

                db.add(version)
            else:
                current_version.status = "Effective"

            workflow = DocumentWorkflow(
                document_id=document.id,
                assigned_to=current_user.id,
                action="approved",
                stage="Completed",
                remarks=review_data.remarks
            )

        db.add(workflow)
        db.commit()
        db.refresh(document)

        return document

    @staticmethod
    def get_workflow_history(
        db: Session,
        document_id: int,
        current_user: User
    ):

        document = WorkflowService.get_document(db, document_id)

        if (
            current_user.roles.name == "Initiator"
            and document.created_by != current_user.id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot access this workflow history"
            )

        statement = (
            select(DocumentWorkflow)
            .where(DocumentWorkflow.document_id == document_id)
            .order_by(DocumentWorkflow.id.asc())
        )

        return db.scalars(statement).all()
