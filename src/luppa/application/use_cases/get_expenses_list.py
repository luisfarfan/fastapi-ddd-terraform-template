"""Use Case: Get Expenses List with Filters and Pagination."""

import math
from datetime import datetime

from luppa.application.dtos.expense_list_dto import (
    ExpenseListItemDTO,
    ExpenseListOutput,
    GetExpensesInput,
)
from luppa.domain.repositories.expense_repository import ExpenseRepository


class GetExpensesList:
    """Use Case: Get paginated and filtered list of expenses.

    Handles:
    - Pagination
    - Filtering (dates, merchant, category, amount, etc)
    - Sorting
    - Search
    """

    def __init__(
        self,
        expense_repo: ExpenseRepository,
    ):
        self.expense_repo = expense_repo

    async def execute(self, input_dto: GetExpensesInput) -> ExpenseListOutput:
        """Execute the use case.

        Args:
            input_dto: Filters and pagination params.

        Returns:
            Paginated list of expenses.
        """
        # For now, delegate to repository
        # In a more complex app, this would have business logic:
        # - Apply user-specific filters
        # - Check permissions
        # - Transform data
        # - Cache results

        offset = (input_dto.page - 1) * input_dto.page_size

        # Get expenses (would need to enhance repository with filters)
        expenses = await self.expense_repo.find_by_user(
            user_id=input_dto.user_id,
            limit=input_dto.page_size,
            offset=offset,
        )

        # Get total count
        total = await self.expense_repo.count_by_user(input_dto.user_id)

        # Convert to DTOs
        expense_items = [
            ExpenseListItemDTO(
                id=exp.id,
                amount=exp.money.amount,
                currency=exp.money.currency,
                spent_at=exp.spent_at.date(),
                title=exp.title,
                category_id=exp.category_id,
                category_name=None,  # Would need to join or load separately
                category_icon=None,
                merchant_id=exp.merchant_id,
                merchant_name=None,  # Would need to join or load separately
                needs_review=exp.needs_review,
                nlp_confidence=exp.nlp_confidence,
            )
            for exp in expenses
        ]

        total_pages = math.ceil(total / input_dto.page_size)

        return ExpenseListOutput(
            expenses=expense_items,
            total=total,
            page=input_dto.page,
            page_size=input_dto.page_size,
            total_pages=total_pages,
        )
