from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    full_name: str
    role: str
    clearance_level: str


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    role: Optional[str] = None
    clearance: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=6)
    role: str = "investigator"
    clearance_level: str = "CONFIDENTIAL"
    badge_number: str = "INV-001"


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    clearance_level: str
    badge_number: str
    is_active: bool

    model_config = {"from_attributes": True}
