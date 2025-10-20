"""Use Case: Get Expenses with Filters."""

import math
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from luppa.domain.repositories.expense_repository import ExpenseFilters, ExpenseRepository


class GetExpensesWithFilters:
    """Use Case: Get paginated expenses with filters.

    Handles:
    - Pagination
    - Multiple filters (dates, merchant, category, amount, search)
    - Sorting
    - Loading related entities efficiently
    """

    def __init__(self, expense_repo: ExpenseRepository):
        self.expense_repo = expense_repo

    async def execute(
        self,
        user_id: UUID,
        page: int = 1,
        page_size: int = 20,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        merchant_ids: Optional[list[UUID]] = None,  # Multiple merchants
        category_ids: Optional[list[UUID]] = None,  # Multiple categories
        currency: Optional[str] = None,
        min_amount: Optional[Decimal] = None,
        max_amount: Optional[Decimal] = None,
        needs_review: Optional[bool] = None,
        search: Optional[str] = None,
        sort_by: str = "spent_at",
        sort_order: str = "desc",
    ) -> dict:
        """Execute the use case.

        Returns dict with expenses, pagination, and metadata.
        """
        # Build filters
        filters = ExpenseFilters(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            merchant_ids=merchant_ids,
            category_ids=category_ids,
            currency=currency,
            min_amount=min_amount,
            max_amount=max_amount,
            needs_review=needs_review,
            search=search,
        )

        # Calculate offset
        offset = (page - 1) * page_size

        # Get expenses with relations
        expenses_with_relations, total = await self.expense_repo.find_with_filters(
            filters=filters,
            limit=page_size,
            offset=offset,
            sort_by=sort_by,
            sort_order=sort_order,
        )

        # Calculate pagination
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return {
            "expenses": expenses_with_relations,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        }
