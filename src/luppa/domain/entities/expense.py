"""Expense Domain Entity - Core business logic."""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from luppa.domain.value_objects.money import Money


@dataclass
class ExpenseEntity:
    """Expense domain entity.

    Contains business logic and invariants.
    Independent of database or framework.
    """

    # Identity
    id: Optional[UUID] = None
    user_id: UUID = field(default=None)

    # Core data
    money: Money = field(default=None)
    title: str = field(default="")
    notes: Optional[str] = None
    spent_at: datetime = field(default_factory=datetime.utcnow)

    # Related entities (IDs only, not full entities to avoid circular deps)
    category_id: Optional[UUID] = None
    merchant_id: Optional[UUID] = None
    payment_method_id: Optional[UUID] = None

    # AI/NLP metadata
    raw_text: Optional[str] = None
    nlp_confidence: Optional[Decimal] = None
    needs_review: bool = False

    # Metadata
    source: str = "manual"
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        """Generate ID if not provided."""
        if self.id is None:
            self.id = uuid4()

    def validate(self) -> None:
        """Validate business rules."""
        if self.money is None:
            raise ValueError("Money is required")

        if not self.title or len(self.title.strip()) == 0:
            raise ValueError("Title is required")

        if len(self.title) > 255:
            raise ValueError("Title is too long (max 255 characters)")

        if self.user_id is None:
            raise ValueError("User ID is required")

    def is_expense(self) -> bool:
        """Check if this is an expense (negative amount)."""
        return self.money.is_negative()

    def is_income(self) -> bool:
        """Check if this is an income (positive amount)."""
        return self.money.is_positive()

    def mark_for_review(self) -> None:
        """Mark expense as needing review."""
        self.needs_review = True

    def clear_review_flag(self) -> None:
        """Clear review flag."""
        self.needs_review = False

    def get_absolute_amount(self) -> Money:
        """Get absolute amount (always positive)."""
        return self.money.abs()

    @classmethod
    def create_from_text(
        cls,
        user_id: UUID,
        amount: Decimal,
        currency: str,
        title: str,
        raw_text: str,
        confidence: Decimal,
        category_id: Optional[UUID] = None,
        merchant_id: Optional[UUID] = None,
        notes: Optional[str] = None,
        spent_at: Optional[datetime] = None,
    ) -> "ExpenseEntity":
        """Factory method for creating expense from text.

        Encapsulates creation logic and validation.
        """
        # Ensure amount is negative for expenses
        if amount > 0:
            amount = -amount

        money = Money(amount, currency)

        expense = cls(
            user_id=user_id,
            money=money,
            title=title,
            notes=notes,
            spent_at=spent_at or datetime.utcnow(),
            category_id=category_id,
            merchant_id=merchant_id,
            raw_text=raw_text,
            nlp_confidence=confidence,
            needs_review=confidence < Decimal("0.8"),
            source="text_api",
        )

        expense.validate()
        return expense
