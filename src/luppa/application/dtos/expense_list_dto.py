"""DTOs for expense listing and filtering."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID


@dataclass
class GetExpensesInput:
    """Input for getting expenses list."""

    user_id: UUID

    # Pagination
    page: int = 1
    page_size: int = 20

    # Filters
    start_date: date | None = None
    end_date: date | None = None
    merchant_id: UUID | None = None
    category_id: UUID | None = None
    currency: str | None = None
    min_amount: Decimal | None = None
    max_amount: Decimal | None = None
    needs_review: bool | None = None
    search: str | None = None

    # Sorting
    sort_by: str = "spent_at"
    sort_order: str = "desc"


@dataclass
class ExpenseListItemDTO:
    """Expense item for list view."""

    id: UUID
    amount: Decimal
    currency: str
    spent_at: date
    title: str
    category_id: UUID | None
    category_name: str | None
    category_icon: str | None
    merchant_id: UUID | None
    merchant_name: str | None
    needs_review: bool
    nlp_confidence: Decimal | None


@dataclass
class ExpenseListOutput:
    """Output for expenses list."""

    expenses: list[ExpenseListItemDTO]
    total: int
    page: int
    page_size: int
    total_pages: int
