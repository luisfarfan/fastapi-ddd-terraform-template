"""Tag models."""

import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Text, UniqueConstraint, text, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from luppa.db.base import Base


class Tag(Base):
    """Tag model for expense tagging."""
    
    __tablename__ = "tags"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_tags_user_name"),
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
    name: Mapped[str] = mapped_column(Text, nullable=False)
    color: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="tags")
    expense_tags: Mapped[list["ExpenseTag"]] = relationship(
        "ExpenseTag",
        back_populates="tag",
        cascade="all, delete-orphan",
    )
    expenses: Mapped[list["Expense"]] = relationship(
        "Expense",
        secondary="expense_tags",
        back_populates="tags",
        viewonly=True,
    )
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<Tag(id={self.id}, name={self.name})>"


# Import to avoid circular dependencies
from luppa.db.models.expense import Expense, ExpenseTag  # noqa: E402
from luppa.db.models.user import User  # noqa: E402

