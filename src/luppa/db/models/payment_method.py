"""Payment method models."""

import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Text, UniqueConstraint, text, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from luppa.db.base import Base


class PaymentMethod(Base):
    """Payment method model."""
    
    __tablename__ = "payment_methods"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_payment_methods_user_name"),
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
    type: Mapped[str] = mapped_column(Text, nullable=False)  # 'card', 'cash', 'transfer', etc.
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="payment_methods")
    expenses: Mapped[list["Expense"]] = relationship(
        "Expense",
        back_populates="payment_method",
    )
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<PaymentMethod(id={self.id}, name={self.name}, type={self.type})>"


# Import to avoid circular dependencies
from luppa.db.models.expense import Expense  # noqa: E402
from luppa.db.models.user import User  # noqa: E402

