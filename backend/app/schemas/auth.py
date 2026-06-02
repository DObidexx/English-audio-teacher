"""Auth schemas — request/response for auth endpoints."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    phone: str | None = None
    email: EmailStr | None = None
    password: str


class RegisterRequest(BaseModel):
    phone: str | None = None
    email: EmailStr | None = None
    password: str
    display_name: str
    native_language: str = "zh-CN"
    learning_goal: str = "daily_communication"


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


class UserBrief(BaseModel):
    id: UUID
    phone: str | None
    email: str | None
    display_name: str
    avatar_url: str | None
    cefr_level: str
    native_language: str
    learning_goal: str | None
    daily_target_min: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    user: UserBrief
    tokens: TokenResponse
