"""Goal models for financial goals and budgets."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, TIMESTAMP, Boolean, ForeignKey, Numeric, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class Goal(Base):
    """Goal model for user's financial goals and budgets."""

    __tablename__ = "goals"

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
    name: Mapped[str] = mapped_column(Text, nullable=False, comment="Goal name (e.g., 'Ahorro mensual')")
    type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Goal type: savings, debt_payment, spending_limit, control_only",
    )
    target_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2),
        nullable=True,
        comment="Target amount (NULL for control_only goals)",
    )
    current_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="Current progress amount",
    )
    currency: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="PEN",
        comment="Goal currency code",
    )
    period_type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="monthly",
        comment="Period type: daily, weekly, monthly, yearly, custom",
    )
    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Goal start date",
    )
    end_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        comment="Goal end date (NULL for ongoing goals)",
    )
    category_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="If set, goal applies to specific category",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        comment="Whether the goal is currently active",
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
    user: Mapped["User"] = relationship("User", back_populates="goals")
    category: Mapped["Category | None"] = relationship("Category")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Goal(id={self.id}, name={self.name}, type={self.type}, target={self.target_amount})>"


# Import to avoid circular dependencies
from myproject.db.models.category import Category  # noqa: E402
from myproject.db.models.user import User  # noqa: E402

