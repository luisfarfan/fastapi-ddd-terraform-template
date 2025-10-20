"""Expense DTOs for Application Layer."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional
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
    notes: Optional[str]
    spent_at: datetime
    category_id: Optional[UUID]
    merchant_id: Optional[UUID]
    raw_text: Optional[str]
    nlp_confidence: Optional[Decimal]
    needs_review: bool
    source: str
    created_at: datetime

    # Metadata about what was created
    category_created: bool = False
    merchant_created: bool = False
    cache_invalidated: bool = False
    new_category_id: Optional[UUID] = None
    new_merchant_id: Optional[UUID] = None
