"""DTOs for updating expenses."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID


@dataclass
class UpdateExpenseInput:
    """Input for updating an expense."""

    expense_id: UUID
    user_id: UUID  # For authorization

    # Optional fields (only update what's provided)
    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    title: Optional[str] = None
    notes: Optional[str] = None
    spent_at: Optional[datetime] = None
    category_id: Optional[UUID] = None
    merchant_id: Optional[UUID] = None
    payment_method_id: Optional[UUID] = None
    needs_review: Optional[bool] = None


@dataclass
class DeleteExpenseInput:
    """Input for deleting an expense."""

    expense_id: UUID
    user_id: UUID  # For authorization
