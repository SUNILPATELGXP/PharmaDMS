from pydantic import BaseModel, ConfigDict, EmailStr, Field

class AdminUserCreate(BaseModel):

    name : str = Field(min_length=2, max_length=100)
    email : EmailStr
    password : str = Field(min_length=8, max_length=128)
    role_id : int
    department_id : int |None=None


class AdminUserUpdate(BaseModel):

    name : str = Field(min_length=2, max_length=100)
    email : EmailStr
    role_id : int
    department_id : int |None=None

class AdminUserStatusUpdate(BaseModel):
    is_active: bool
    
class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int
    name : str
    email : EmailStr
    is_active : bool
    role : str
    department : str | None=None

