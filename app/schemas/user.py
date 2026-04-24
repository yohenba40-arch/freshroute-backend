"""app/schemas/user.py — User CRUD schemas."""

import uuid
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class UserCreate(BaseModel):
    phone: str = Field(..., example="+919876543210")
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=8)
    role: UserRole
    email: Optional[EmailStr] = None
    preferred_language: str = Field(default="hi", pattern="^(hi|bn|as|en)$")


class UserRead(BaseModel):
    id: uuid.UUID
    phone: str
    full_name: str
    email: Optional[str]
    role: UserRole
    preferred_language: str
    is_active: bool
    is_verified: bool
    latitude: Optional[float]
    longitude: Optional[float]

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    preferred_language: Optional[str] = None


class LocationUpdate(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)