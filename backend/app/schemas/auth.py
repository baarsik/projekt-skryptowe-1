from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.user import UserOut

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SignUpRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    username: str = Field(..., min_length=3, max_length=100)
    email: str = Field(..., min_length=5, max_length=254)
    # Capped at 72 bytes to prevent silent bcrypt truncation
    password: str = Field(..., min_length=6, max_length=72)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        if "@" in value or any(ch.isspace() for ch in value):
            raise ValueError("Username must not contain '@' or whitespace")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        if not _EMAIL_RE.fullmatch(value):
            raise ValueError("Invalid email address format")
        return value


class SignInRequest(BaseModel):
    username: str = Field(..., min_length=1)  # Username (no '@') or email (contains '@')
    password: str = Field(..., min_length=1, max_length=72)


class PasswordResetRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)


class PasswordResetConfirm(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    token: str = Field(..., min_length=1)
    password: str = Field(..., min_length=6, max_length=72, alias="new_password")


class PasswordChange(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=72)
    new_password: str = Field(..., min_length=6, max_length=72)


class AuthResponse(BaseModel):
    message: str
    user: UserOut


class MessageResponse(BaseModel):
    message: str


class PasswordResetResponse(BaseModel):
    message: str
