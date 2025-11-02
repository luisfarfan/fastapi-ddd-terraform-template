"""Achievement models for gamification."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Integer, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class Achievement(Base):
    """Achievement/Badge model for gamification."""

    __tablename__ = "achievements"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    code: Mapped[str] = mapped_column(
        Text,
        unique=True,
        nullable=False,
        index=True,
        comment="Unique achievement code (e.g., 'first_expense', '30_days_streak')",
    )
    name: Mapped[str] = mapped_column(Text, nullable=False, comment="Achievement display name")
    description: Mapped[str] = mapped_column(Text, nullable=False, comment="Achievement description")
    icon: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Icon/emoji for the achievement",
    )
    badge_type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="basic",
        comment="Badge type: basic, streak, milestone, challenge",
    )
    requirement_value: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        comment="Required value (e.g., 10 for '10 expenses', 30 for '30 days')",
    )
    is_global: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        comment="Whether this is a global achievement (not user-specific)",
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    # Relationships
    user_achievements: Mapped[list["UserAchievement"]] = relationship(
        "UserAchievement",
        back_populates="achievement",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Achievement(id={self.id}, code={self.code}, name={self.name})>"


# Import to avoid circular dependencies
from myproject.db.models.user_achievement import UserAchievement  # noqa: E402, F401

