from pydantic import BaseModel

class LoginRequest(BaseModel):
    email : str
    password : str

class TokenResponse(BaseModel):
    access_token : str
    token_type : str

class UserProfileResponse(BaseModel):
    id :int
    name : str
    email : str
    is_active :bool
    role : str
    department : str | None        