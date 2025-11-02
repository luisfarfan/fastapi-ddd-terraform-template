"""Currency model."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class Currency(Base):
    """Currency model for supported currencies."""

    __tablename__ = "currencies"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )

    # ISO 4217 code (e.g., "PEN", "USD", "EUR")
    code: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
        index=True,
    )

    # Full name (e.g., "Peso Peruano", "Dólar Estadounidense")
    name: Mapped[str] = mapped_column(Text, nullable=False)

    # Symbol (e.g., "S/", "$", "€")
    symbol: Mapped[str] = mapped_column(Text, nullable=False)

    # Decimal places (usually 2, but some currencies use 0)
    decimal_places: Mapped[int] = mapped_column(nullable=False, default=2)

    # Active status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
    )

    # Common keywords for detection (JSON array as text)
    # For PEN: ["soles", "sol", "S/", "lucas", "palos", "luca", "palo"]
    keywords: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    # Relationships
    expenses: Mapped[list["Expense"]] = relationship(
        "Expense",
        back_populates="currency_obj",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Currency(code={self.code}, symbol={self.symbol})>"


# Import to avoid circular dependencies
from myproject.db.models.expense import Expense  # noqa: E402

