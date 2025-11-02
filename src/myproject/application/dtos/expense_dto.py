"""Expense DTOs for Application Layer."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID


@dataclass
class CreateExpenseFromTextInput:
    """Input DTO for creating expense from text."""

    user_id: UUID
    text: str
    user_email: str  # For ChatGPT context


@dataclass
class ExpenseDTO:
    """Expense Data Transfer Object."""

    id: UUID
    user_id: UUID
    amount: Decimal
    currency: str
    title: str
    notes: str | None
    spent_at: datetime
    category_id: UUID | None
    merchant_id: UUID | None
    raw_text: str | None
    nlp_confidence: Decimal | None
    needs_review: bool
    source: str
    created_at: datetime

    # Metadata about what was created
    category_created: bool = False
    merchant_created: bool = False
    cache_invalidated: bool = False
    new_category_id: UUID | None = None
    new_merchant_id: UUID | None = None
