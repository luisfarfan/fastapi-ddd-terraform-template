"""User DTOs for Application Layer."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID


@dataclass
class RegisterUserInput:
    """Input for user registration."""

    email: str
    password: str  # Plain text (will be hashed)
    full_name: str


@dataclass
class LoginUserInput:
    """Input for user login."""

    email: str
    password: str  # Plain text (will be verified)
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None


@dataclass
class UserDTO:
    """User Data Transfer Object."""

    id: UUID
    email: str
    full_name: str
    is_active: bool
    created_at: datetime


@dataclass
class AuthTokensDTO:
    """Authentication tokens output."""

    access_token: str
    refresh_token: str
    user: UserDTO
    token_type: str = "bearer"


@dataclass
class RefreshTokenInput:
    """Input for refreshing access token."""

    refresh_token: str
