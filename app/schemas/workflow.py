from typing import Literal
from pydantic import BaseModel, ConfigDict

class HODReviewRequest(BaseModel):
    action : Literal["forward", "return"]
    remarks :str | None = None

class QAReviewRequest(BaseModel):
    action : Literal["forward", "return"]
    remarks :str | None = None

class WorkflowResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id : int
    document_id : int
    assigned_to: int
    action: str
    stage: str
    remarks: str | None = None   