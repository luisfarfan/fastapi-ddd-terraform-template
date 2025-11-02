"""DTOs for updating expenses."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID


@dataclass
class UpdateExpenseInput:
    """Input for updating an expense."""

    expense_id: UUID
    user_id: UUID  # For authorization

    # Optional fields (only update what's provided)
    amount: Decimal | None = None
    currency: str | None = None
    title: str | None = None
    notes: str | None = None
    spent_at: datetime | None = None
    category_id: UUID | None = None
    merchant_id: UUID | None = None
    payment_method_id: UUID | None = None
    needs_review: bool | None = None


@dataclass
class DeleteExpenseInput:
    """Input for deleting an expense."""

    expense_id: UUID
    user_id: UUID  # For authorization
