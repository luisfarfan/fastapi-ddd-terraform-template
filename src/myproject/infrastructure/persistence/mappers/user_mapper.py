"""Mapper: Domain User Entity <-> SQLAlchemy User Model."""

from myproject.db.models import User as UserModel
from myproject.db.models import UserSession as UserSessionModel
from myproject.domain.entities.user import UserEntity
from myproject.domain.entities.user_session import UserSessionEntity


class UserMapper:
    """Maps between UserEntity (domain) and UserModel (SQLAlchemy)."""

    @staticmethod
    def to_domain(model: UserModel) -> UserEntity:
        """Convert SQLAlchemy model to domain entity."""
        return UserEntity(
            id=model.id,
            email=model.email,
            full_name=model.full_name,
            password_hash=model.password_hash,
            is_active=model.is_active,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: UserEntity) -> UserModel:
        """Convert domain entity to SQLAlchemy model."""
        return UserModel(
            id=entity.id,
            email=entity.email,
            full_name=entity.full_name,
            password_hash=entity.password_hash,
            is_active=entity.is_active,
            created_at=entity.created_at,
        )


class UserSessionMapper:
    """Maps between UserSessionEntity (domain) and UserSessionModel (SQLAlchemy)."""

    @staticmethod
    def to_domain(model: UserSessionModel) -> UserSessionEntity:
        """Convert SQLAlchemy model to domain entity."""
        return UserSessionEntity(
            id=model.id,
            user_id=model.user_id,
            refresh_token=model.refresh_token,
            user_agent=model.user_agent,
            ip_address=model.ip_address,
            expires_at=model.expires_at,
            revoked_at=model.revoked_at,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: UserSessionEntity) -> UserSessionModel:
        """Convert domain entity to SQLAlchemy model."""
        return UserSessionModel(
            id=entity.id,
            user_id=entity.user_id,
            refresh_token=entity.refresh_token,
            user_agent=entity.user_agent,
            ip_address=entity.ip_address,
            expires_at=entity.expires_at,
            revoked_at=entity.revoked_at,
            created_at=entity.created_at,
        )
