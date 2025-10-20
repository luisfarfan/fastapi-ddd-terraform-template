"""User Session Domain Entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class UserSessionEntity:
    """User session entity for refresh tokens."""

    # Identity
    id: Optional[UUID] = None
    user_id: UUID = None

    # Session data
    refresh_token: str = ""
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None

    # Lifecycle
    expires_at: datetime = None
    revoked_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        """Generate ID if not provided."""
        if self.id is None:
            self.id = uuid4()

    def validate(self) -> None:
        """Validate business rules."""
        if self.user_id is None:
            raise ValueError("User ID is required")

        if not self.refresh_token:
            raise ValueError("Refresh token is required")

        if self.expires_at is None:
            raise ValueError("Expiration date is required")

    def is_expired(self) -> bool:
        """Check if session is expired."""
        return datetime.utcnow() > self.expires_at

    def is_revoked(self) -> bool:
        """Check if session is revoked."""
        return self.revoked_at is not None

    def is_valid(self) -> bool:
        """Check if session is valid (not expired and not revoked)."""
        return not self.is_expired() and not self.revoked_at

    def revoke(self) -> None:
        """Revoke this session."""
        self.revoked_at = datetime.utcnow()
