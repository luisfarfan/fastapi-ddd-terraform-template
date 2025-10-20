"""DTOs for expense listing and filtering."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID


@dataclass
class GetExpensesInput:
    """Input for getting expenses list."""

    user_id: UUID

    # Pagination
    page: int = 1
    page_size: int = 20

    # Filters
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    merchant_id: Optional[UUID] = None
    category_id: Optional[UUID] = None
    currency: Optional[str] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
    needs_review: Optional[bool] = None
    search: Optional[str] = None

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
    category_id: Optional[UUID]
    category_name: Optional[str]
    category_icon: Optional[str]
    merchant_id: Optional[UUID]
    merchant_name: Optional[str]
    needs_review: bool
    nlp_confidence: Optional[Decimal]


@dataclass
class ExpenseListOutput:
    """Output for expenses list."""

    expenses: list[ExpenseListItemDTO]
    total: int
    page: int
    page_size: int
    total_pages: int
