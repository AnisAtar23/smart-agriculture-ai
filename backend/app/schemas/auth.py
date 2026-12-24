from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    email: str = Field(..., description="User email address")
    password: str
    full_name: str
    phone: Optional[str] = None
    role: str = "FARMER"  # FARMER, SELLER, EXPERT


class UserLogin(BaseModel):
    email: str = Field(..., description="User email address")
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone: Optional[str] = None
    role: str
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
