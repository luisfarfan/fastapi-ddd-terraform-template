"""User Category Preference models for onboarding personalization."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Integer, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class UserCategoryPreference(Base):
    """User Category Preference model for managing category visibility and priority per user."""

    __tablename__ = "user_category_preferences"
    __table_args__ = (
        UniqueConstraint("user_id", "category_id", name="uq_user_category_preferences_user_category"),
    )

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
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    is_preferred: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        comment="Whether this category is preferred/visible for the user",
    )
    priority: Mapped[int] = mapped_column(
        Integer,
        default=3,
        server_default=text("3"),
        comment="Priority level: 1=high (visible), 2=medium, 3=low (less visible)",
    )
    is_visible: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        comment="Whether this category is visible in the UI (can be toggled by user)",
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="category_preferences")
    category: Mapped["Category"] = relationship("Category", back_populates="user_preferences")

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<UserCategoryPreference(user_id={self.user_id}, "
            f"category_id={self.category_id}, is_preferred={self.is_preferred}, priority={self.priority})>"
        )


# Import to avoid circular dependencies
from myproject.db.models.category import Category  # noqa: E402, F401
from myproject.db.models.user import User  # noqa: E402, F401

