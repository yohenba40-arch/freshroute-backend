"""app/schemas/auth.py — Auth request/response schemas."""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    phone: str = Field(..., example="+919876543210")
    password: str = Field(..., min_length=8)


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int   # seconds