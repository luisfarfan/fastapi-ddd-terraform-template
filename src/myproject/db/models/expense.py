"""Expense models."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Numeric, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class Expense(Base):
    """Expense model for tracking user expenses."""

    __tablename__ = "expenses"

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
    category_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    payment_method_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("payment_methods.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    merchant_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("merchants.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    account_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Associated account for this expense/income",
    )

    # Amount is negative for expenses, positive for income
    amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )
    # Currency code (e.g., "PEN", "USD", "EUR")
    currency: Mapped[str] = mapped_column(Text, nullable=False, default="PEN")
    currency_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("currencies.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    spent_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, index=True)

    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Geolocation
    geo_lat: Mapped[Decimal | None] = mapped_column(Numeric(10, 8), nullable=True)
    geo_lng: Mapped[Decimal | None] = mapped_column(Numeric(11, 8), nullable=True)

    # Source tracking (e.g., 'whatsapp', 'manual', 'api')
    source: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_message_id: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        unique=True,
        index=True,
    )


    # NLP/AI fields
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    nlp_confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    needs_review: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
        index=True,
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="expenses")
    category: Mapped["Category | None"] = relationship("Category", back_populates="expenses")
    payment_method: Mapped["PaymentMethod | None"] = relationship(
        "PaymentMethod",
        back_populates="expenses",
    )
    merchant: Mapped["Merchant | None"] = relationship("Merchant", back_populates="expenses")
    account: Mapped["Account | None"] = relationship("Account", back_populates="expenses")
    currency_obj: Mapped["Currency | None"] = relationship("Currency", back_populates="expenses")
    expense_tags: Mapped[list["ExpenseTag"]] = relationship(
        "ExpenseTag",
        back_populates="expense",
        cascade="all, delete-orphan",
    )
    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        secondary="expense_tags",
        back_populates="expenses",
        viewonly=True,
    )
    audio_messages: Mapped[list["AudioMessage"]] = relationship(
        "AudioMessage",
        back_populates="expense",
        foreign_keys="AudioMessage.expense_id",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Expense(id={self.id}, amount={self.amount}, spent_at={self.spent_at})>"


class ExpenseTag(Base):
    """Association table for many-to-many relationship between expenses and tags."""

    __tablename__ = "expense_tags"

    expense_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("expenses.id", ondelete="CASCADE"),
        primary_key=True,
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True,
    )

    # Relationships
    expense: Mapped["Expense"] = relationship("Expense", back_populates="expense_tags")
    tag: Mapped["Tag"] = relationship("Tag", back_populates="expense_tags")

    def __repr__(self) -> str:
        """String representation."""
        return f"<ExpenseTag(expense_id={self.expense_id}, tag_id={self.tag_id})>"


# Import to avoid circular dependencies
from myproject.db.models.account import Account  # noqa: E402
from myproject.db.models.audio_message import AudioMessage  # noqa: E402
from myproject.db.models.category import Category  # noqa: E402
from myproject.db.models.currency import Currency  # noqa: E402
from myproject.db.models.merchant import Merchant  # noqa: E402
from myproject.db.models.payment_method import PaymentMethod  # noqa: E402
from myproject.db.models.tag import Tag  # noqa: E402
from myproject.db.models.user import User  # noqa: E402

