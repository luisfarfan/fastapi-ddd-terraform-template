"""Insight models for AI-generated financial insights and notifications."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class Insight(Base):
    """Insight model for AI-generated financial insights and daily/weekly summaries."""

    __tablename__ = "insights"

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
    type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Insight type: daily_summary, weekly_summary, alert, suggestion, achievement_notification",
    )
    title: Mapped[str] = mapped_column(Text, nullable=False, comment="Insight title")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="Insight content/message")
    period_start: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=True,
        comment="Period start date (for summaries)",
    )
    period_end: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=True,
        comment="Period end date (for summaries)",
    )
    is_read: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        comment="Whether the user has read this insight",
    )
    metadata_json: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="JSON metadata (statistics, highlights, etc.)",
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
        index=True,
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="insights")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Insight(id={self.id}, type={self.type}, title={self.title})>"


# Import to avoid circular dependencies
from myproject.db.models.user import User  # noqa: E402

