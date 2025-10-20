"""SQLAlchemy implementation of UserRepository."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from luppa.db.models import User as UserModel
from luppa.db.models import UserSession as UserSessionModel
from luppa.domain.entities.user import UserEntity
from luppa.domain.entities.user_session import UserSessionEntity
from luppa.domain.repositories.user_repository import UserRepository
from luppa.infrastructure.persistence.mappers.user_mapper import UserMapper, UserSessionMapper


class UserRepositoryImpl(UserRepository):
    """SQLAlchemy implementation of UserRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.user_mapper = UserMapper()
        self.session_mapper = UserSessionMapper()

    async def create(self, user: UserEntity) -> UserEntity:
        """Create a new user."""
        model = self.user_mapper.to_model(user)
        self.session.add(model)
        await self.session.flush()
        return self.user_mapper.to_domain(model)

    async def find_by_id(self, user_id: UUID) -> Optional[UserEntity]:
        """Find user by ID."""
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.user_mapper.to_domain(model) if model else None

    async def find_by_email(self, email: str) -> Optional[UserEntity]:
        """Find user by email."""
        stmt = select(UserModel).where(UserModel.email == email.lower())
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.user_mapper.to_domain(model) if model else None

    async def exists_by_email(self, email: str) -> bool:
        """Check if user with email exists."""
        user = await self.find_by_email(email)
        return user is not None

    async def update(self, user: UserEntity) -> UserEntity:
        """Update a user."""
        stmt = select(UserModel).where(UserModel.id == user.id)
        result = await self.session.execute(stmt)
        model = result.scalar_one()

        # Update fields
        model.email = user.email
        model.full_name = user.full_name
        model.password_hash = user.password_hash
        model.is_active = user.is_active

        await self.session.flush()
        return self.user_mapper.to_domain(model)

    async def delete(self, user_id: UUID) -> bool:
        """Delete a user."""
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            await self.session.delete(model)
            await self.session.flush()
            return True

        return False

    # Session management
    async def create_session(self, session: UserSessionEntity) -> UserSessionEntity:
        """Create a new user session."""
        model = self.session_mapper.to_model(session)
        self.session.add(model)
        await self.session.flush()
        return self.session_mapper.to_domain(model)

    async def find_session_by_token(self, refresh_token: str) -> Optional[UserSessionEntity]:
        """Find session by refresh token."""
        stmt = select(UserSessionModel).where(UserSessionModel.refresh_token == refresh_token)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.session_mapper.to_domain(model) if model else None

    async def revoke_session(self, session_id: UUID) -> bool:
        """Revoke a session."""
        stmt = (
            update(UserSessionModel)
            .where(UserSessionModel.id == session_id)
            .values(revoked_at=datetime.utcnow())
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount > 0

    async def revoke_all_user_sessions(self, user_id: UUID) -> int:
        """Revoke all sessions for a user."""
        stmt = (
            update(UserSessionModel)
            .where(UserSessionModel.user_id == user_id)
            .values(revoked_at=datetime.utcnow())
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount
