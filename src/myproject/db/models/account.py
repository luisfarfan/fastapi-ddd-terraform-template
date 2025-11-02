"""Account models for financial accounts."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Numeric, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class Account(Base):
    """Account model for user's financial accounts (cash, debit, credit, etc)."""

    __tablename__ = "accounts"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_accounts_user_name"),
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
    type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Account type: cash, debit, credit, other",
    )
    balance: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="Current account balance",
    )
    currency: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="PEN",
        comment="Account currency code",
    )
    classification: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="asset",
        comment="Account classification: asset (activo) or liability (pasivo)",
    )
    color: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Hex color code for UI (e.g., #FF5733)",
    )
    emoji: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Emoji icon for UI (e.g., 💰, 🏦)",
    )
    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Optional notes or alias",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        comment="Whether the account is currently active",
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
    user: Mapped["User"] = relationship("User", back_populates="accounts")
    expenses: Mapped[list["Expense"]] = relationship(
        "Expense",
        back_populates="account",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Account(id={self.id}, name={self.name}, type={self.type}, balance={self.balance})>"


# Import to avoid circular dependencies
from myproject.db.models.expense import Expense  # noqa: E402
from myproject.db.models.user import User  # noqa: E402

