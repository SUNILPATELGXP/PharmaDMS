
from pydantic import BaseModel, ConfigDict


class AttachmentResponse(BaseModel):
    id: int
    document_id: int
    uploaded_by: int
    file_name: str
    file_type: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CommentCreate(BaseModel):
    comment: str


class CommentResponse(BaseModel):
    id: int
    document_id: int
    user_id: int
    user_name: str
    comment: str


class AuditLogResponse(BaseModel):
    id: int
    user_id: int | None
    document_id: int | None
    action: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)
