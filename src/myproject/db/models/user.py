"""User models."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Text, text
from sqlalchemy.dialects.postgresql import CITEXT, INET, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class User(Base):
    """User model."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    email: Mapped[str] = mapped_column(CITEXT, unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"))

    # Onboarding and profile fields
    profile_type: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="User financial profile: explorador, controlador, ahorrador, laissez_faire",
    )
    onboarding_completed_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=True,
    )
    preferred_currency: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        default="PEN",
        comment="User's preferred currency code",
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    # Relationships
    sessions: Mapped[list["UserSession"]] = relationship(
        "UserSession",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    categories: Mapped[list["Category"]] = relationship(
        "Category",
        back_populates="user",
        foreign_keys="Category.user_id",
        cascade="all, delete-orphan",
    )
    category_aliases: Mapped[list["CategoryAlias"]] = relationship(
        "CategoryAlias",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    payment_methods: Mapped[list["PaymentMethod"]] = relationship(
        "PaymentMethod",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    merchants: Mapped[list["Merchant"]] = relationship(
        "Merchant",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    expenses: Mapped[list["Expense"]] = relationship(
        "Expense",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    audio_messages: Mapped[list["AudioMessage"]] = relationship(
        "AudioMessage",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    accounts: Mapped[list["Account"]] = relationship(
        "Account",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    goals: Mapped[list["Goal"]] = relationship(
        "Goal",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    user_achievements: Mapped[list["UserAchievement"]] = relationship(
        "UserAchievement",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    automation_rules: Mapped[list["AutomationRule"]] = relationship(
        "AutomationRule",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    insights: Mapped[list["Insight"]] = relationship(
        "Insight",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    category_preferences: Mapped[list["UserCategoryPreference"]] = relationship(
        "UserCategoryPreference",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    onboarding_answers: Mapped[list["OnboardingAnswer"]] = relationship(
        "OnboardingAnswer",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<User(id={self.id}, email={self.email})>"


class UserSession(Base):
    """User session model for managing refresh tokens."""

    __tablename__ = "user_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    refresh_token: Mapped[str] = mapped_column(Text, unique=True, nullable=False, index=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    ip_address: Mapped[str | None] = mapped_column(INET, nullable=True)
    expires_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="sessions")

    def __repr__(self) -> str:
        """String representation."""
        return f"<UserSession(id={self.id}, user_id={self.user_id})>"


# Import to avoid circular dependencies
from myproject.db.models.account import Account  # noqa: E402, F401
from myproject.db.models.audio_message import AudioMessage  # noqa: E402, F401
from myproject.db.models.automation_rule import AutomationRule  # noqa: E402, F401
from myproject.db.models.category import Category, CategoryAlias  # noqa: E402, F401
from myproject.db.models.expense import Expense  # noqa: E402, F401
from myproject.db.models.goal import Goal  # noqa: E402, F401
from myproject.db.models.insight import Insight  # noqa: E402, F401
from myproject.db.models.merchant import Merchant  # noqa: E402, F401
from myproject.db.models.payment_method import PaymentMethod  # noqa: E402, F401
from myproject.db.models.tag import Tag  # noqa: E402, F401
from myproject.db.models.user_achievement import UserAchievement  # noqa: E402, F401
from myproject.db.models.onboarding_question import OnboardingAnswer  # noqa: E402, F401
from myproject.db.models.user_category_preference import UserCategoryPreference  # noqa: E402, F401

