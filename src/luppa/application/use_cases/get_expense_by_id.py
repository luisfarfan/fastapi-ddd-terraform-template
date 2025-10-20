"""Use Case: Get Expense by ID."""

from typing import Optional
from uuid import UUID

from luppa.domain.repositories.expense_repository import ExpenseRepository


class GetExpenseById:
    """Use Case: Get detailed expense by ID.

    Loads expense with all related entities:
    - Category (with parent)
    - Merchant
    - Payment method
    """

    def __init__(self, expense_repo: ExpenseRepository):
        self.expense_repo = expense_repo

    async def execute(self, expense_id: UUID, user_id: UUID) -> Optional[dict]:
        """Execute the use case.

        Args:
            expense_id: Expense ID.
            user_id: User ID (for authorization).

        Returns:
            Expense with relations or None if not found.

        Raises:
            ValueError: If user doesn't own the expense.
        """
        # Load expense with relations
        expense_data = await self.expense_repo.find_by_id_with_relations(expense_id)

        if not expense_data:
            return None

        # Check authorization
        if expense_data["expense"].user_id != user_id:
            raise ValueError("Unauthorized: User doesn't own this expense")

        return expense_data
