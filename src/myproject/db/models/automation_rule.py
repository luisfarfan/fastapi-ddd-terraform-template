"""Automation Rule models for automatic expense detection."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class AutomationRule(Base):
    """Automation Rule model for background expense detection."""

    __tablename__ = "automation_rules"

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
    name: Mapped[str] = mapped_column(Text, nullable=False, comment="Rule name (e.g., 'BCP SMS detection')")
    source_type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Source type: sms, email, notification, bank_api, csv",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        comment="Whether the rule is currently active",
    )
    pattern: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Regex pattern or detection pattern for this source",
    )
    settings: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="JSON settings for the automation (credentials, filters, etc.)",
    )
    last_processed_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=True,
        comment="Last time this rule was processed",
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
    user: Mapped["User"] = relationship("User", back_populates="automation_rules")

    def __repr__(self) -> str:
        """String representation."""
        return f"<AutomationRule(id={self.id}, name={self.name}, source_type={self.source_type})>"


# Import to avoid circular dependencies
from myproject.db.models.user import User  # noqa: E402

