"""Use Case: Delete Expense."""

from myproject.application.dtos.update_expense_dto import DeleteExpenseInput
from myproject.domain.repositories.expense_repository import ExpenseRepository


class DeleteExpense:
    """Use Case: Delete an expense.

    Business rules:
    - User can only delete their own expenses
    - Soft delete could be implemented here if needed
    - Could trigger events (ExpenseDeleted)
    """

    def __init__(self, expense_repo: ExpenseRepository):
        self.expense_repo = expense_repo

    async def execute(self, input_dto: DeleteExpenseInput) -> bool:
        """Execute the use case.

        Args:
            input_dto: Delete data with expense_id and user_id.

        Returns:
            True if deleted, False if not found.

        Raises:
            ValueError: If unauthorized.
        """
        # 1. Load expense to check ownership
        expense = await self.expense_repo.find_by_id(input_dto.expense_id)

        if not expense:
            return False

        # 2. Authorization check
        if expense.user_id != input_dto.user_id:
            raise ValueError("Unauthorized: User doesn't own this expense")

        # 3. Delete
        deleted = await self.expense_repo.delete(input_dto.expense_id)

        return deleted
