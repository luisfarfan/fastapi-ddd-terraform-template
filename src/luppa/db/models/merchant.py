"""Merchant models."""

import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Text, UniqueConstraint, text, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from luppa.db.base import Base


class Merchant(Base):
    """Merchant model for tracking where expenses were made."""
    
    __tablename__ = "merchants"
    __table_args__ = (
        UniqueConstraint("user_id", "normalized_name", name="uq_merchants_user_normalized_name"),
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
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_name: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="merchants")
    expenses: Mapped[list["Expense"]] = relationship(
        "Expense",
        back_populates="merchant",
    )
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<Merchant(id={self.id}, display_name={self.display_name})>"


# Import to avoid circular dependencies
from luppa.db.models.expense import Expense  # noqa: E402
from luppa.db.models.user import User  # noqa: E402

