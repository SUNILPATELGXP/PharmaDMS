from pydantic import BaseModel, ConfigDict, Field

class DocumentCreate(BaseModel):
    title : str = Field(min_length=3, max_length=200)
    description : str | None = None
    document_type : str = Field(min_length=2, max_length=50)

class DocumentUpdate(BaseModel):
    title : str = Field(min_length=3, max_length=200)
    description : str | None = None
    document_type : str = Field(min_length=2, max_length=50)   


class DocumentResponse(BaseModel):
    id : int 
    title : str
    document_number : str
    description : str | None = None
    document_type : str
    status : str
    created_by : int
    current_version : int

    model_config = ConfigDict(from_attributes=True)
    


