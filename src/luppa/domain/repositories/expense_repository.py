"""Expense Repository Interface (Abstract)."""

from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from luppa.domain.entities.expense import ExpenseEntity


class ExpenseFilters:
    """Filters for querying expenses."""

    def __init__(
        self,
        user_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        merchant_ids: Optional[list[UUID]] = None,  # Multiple merchants
        category_ids: Optional[list[UUID]] = None,  # Multiple categories
        currency: Optional[str] = None,
        min_amount: Optional[Decimal] = None,
        max_amount: Optional[Decimal] = None,
        needs_review: Optional[bool] = None,
        search: Optional[str] = None,
    ):
        self.user_id = user_id
        self.start_date = start_date
        self.end_date = end_date
        self.merchant_ids = merchant_ids or []
        self.category_ids = category_ids or []
        self.currency = currency
        self.min_amount = min_amount
        self.max_amount = max_amount
        self.needs_review = needs_review
        self.search = search


class ExpenseRepository(ABC):
    """Abstract repository for Expense entity.

    Defines contract that must be implemented by infrastructure layer.
    Domain doesn't know about SQLAlchemy or any specific database.
    """

    @abstractmethod
    async def create(self, expense: ExpenseEntity) -> ExpenseEntity:
        """Create a new expense."""
        pass

    @abstractmethod
    async def find_by_id(self, expense_id: UUID) -> Optional[ExpenseEntity]:
        """Find expense by ID."""
        pass

    @abstractmethod
    async def find_by_id_with_relations(self, expense_id: UUID) -> Optional[dict]:
        """Find expense by ID with all related data loaded.

        Returns dict with expense, category, merchant, payment_method loaded.
        """
        pass

    @abstractmethod
    async def find_by_user(
        self,
        user_id: UUID,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ExpenseEntity]:
        """Find expenses by user."""
        pass

    @abstractmethod
    async def find_with_filters(
        self,
        filters: ExpenseFilters,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "spent_at",
        sort_order: str = "desc",
    ) -> tuple[list[dict], int]:
        """Find expenses with filters and return with relations.

        Returns:
            Tuple of (expenses with relations loaded, total count).
        """
        pass

    @abstractmethod
    async def find_by_user_and_date_range(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
    ) -> list[ExpenseEntity]:
        """Find expenses by user and date range."""
        pass

    @abstractmethod
    async def get_stats_for_period(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
    ) -> dict:
        """Get statistics for a period.

        Returns dict with:
        - total_expenses: count
        - total_amount: sum
        - average_expense: avg
        - top_categories: list
        - top_merchants: list
        - daily_breakdown: list
        """
        pass

    @abstractmethod
    async def update(self, expense: ExpenseEntity) -> ExpenseEntity:
        """Update an expense."""
        pass

    @abstractmethod
    async def delete(self, expense_id: UUID) -> bool:
        """Delete an expense."""
        pass

    @abstractmethod
    async def count_by_user(self, user_id: UUID) -> int:
        """Count expenses for a user."""
        pass

    @abstractmethod
    async def count_with_filters(self, filters: ExpenseFilters) -> int:
        """Count expenses matching filters."""
        pass
