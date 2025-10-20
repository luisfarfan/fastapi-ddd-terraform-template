"""User Repository Interface (Abstract)."""

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from luppa.domain.entities.user import UserEntity
from luppa.domain.entities.user_session import UserSessionEntity


class UserRepository(ABC):
    """Abstract repository for User entity."""

    @abstractmethod
    async def create(self, user: UserEntity) -> UserEntity:
        """Create a new user."""
        pass

    @abstractmethod
    async def find_by_id(self, user_id: UUID) -> Optional[UserEntity]:
        """Find user by ID."""
        pass

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[UserEntity]:
        """Find user by email.

        Args:
            email: User email.

        Returns:
            User entity or None if not found.
        """
        pass

    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """Check if user with email exists."""
        pass

    @abstractmethod
    async def update(self, user: UserEntity) -> UserEntity:
        """Update a user."""
        pass

    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        """Delete a user."""
        pass

    # Session management
    @abstractmethod
    async def create_session(self, session: UserSessionEntity) -> UserSessionEntity:
        """Create a new user session."""
        pass

    @abstractmethod
    async def find_session_by_token(self, refresh_token: str) -> Optional[UserSessionEntity]:
        """Find session by refresh token."""
        pass

    @abstractmethod
    async def revoke_session(self, session_id: UUID) -> bool:
        """Revoke a session."""
        pass

    @abstractmethod
    async def revoke_all_user_sessions(self, user_id: UUID) -> int:
        """Revoke all sessions for a user.

        Returns:
            Number of sessions revoked.
        """
        pass
