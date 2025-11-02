"""Use Case: Update Expense."""

from myproject.application.dtos.expense_dto import ExpenseDTO
from myproject.application.dtos.update_expense_dto import UpdateExpenseInput
from myproject.domain.repositories.expense_repository import ExpenseRepository
from myproject.domain.value_objects.money import Money


class UpdateExpense:
    """Use Case: Update an existing expense.

    Business rules:
    - User can only update their own expenses
    - Amount must be valid if provided
    - All changes must maintain data integrity
    - Marks expense for review if significant changes
    """

    def __init__(self, expense_repo: ExpenseRepository):
        self.expense_repo = expense_repo

    async def execute(self, input_dto: UpdateExpenseInput) -> ExpenseDTO:
        """Execute the use case.

        Args:
            input_dto: Update data.

        Returns:
            Updated expense DTO.

        Raises:
            ValueError: If expense not found or unauthorized.
        """
        # 1. Load expense
        expense = await self.expense_repo.find_by_id(input_dto.expense_id)

        if not expense:
            raise ValueError("Expense not found")

        # 2. Authorization check
        if expense.user_id != input_dto.user_id:
            raise ValueError("Unauthorized: User doesn't own this expense")

        # 3. Update fields (business logic in entity)
        updated = False

        if input_dto.amount is not None or input_dto.currency is not None:
            new_amount = input_dto.amount if input_dto.amount is not None else expense.money.amount
            new_currency = input_dto.currency if input_dto.currency else expense.money.currency
            expense.money = Money(new_amount, new_currency)
            updated = True

        if input_dto.title is not None:
            expense.title = input_dto.title
            updated = True

        if input_dto.notes is not None:
            expense.notes = input_dto.notes
            updated = True

        if input_dto.spent_at is not None:
            expense.spent_at = input_dto.spent_at
            updated = True

        if input_dto.category_id is not None:
            expense.category_id = input_dto.category_id
            updated = True

        if input_dto.merchant_id is not None:
            expense.merchant_id = input_dto.merchant_id
            updated = True

        if input_dto.payment_method_id is not None:
            expense.payment_method_id = input_dto.payment_method_id
            updated = True

        if input_dto.needs_review is not None:
            expense.needs_review = input_dto.needs_review

        # 4. Mark for review if significant changes
        if updated and not expense.needs_review:
            if input_dto.amount is not None or input_dto.category_id is not None:
                expense.needs_review = True  # Significant change

        # 5. Validate business rules
        expense.validate()

        # 6. Persist
        updated_expense = await self.expense_repo.update(expense)

        # 7. Return DTO
        return ExpenseDTO(
            id=updated_expense.id,
            user_id=updated_expense.user_id,
            amount=updated_expense.money.amount,
            currency=updated_expense.money.currency,
            title=updated_expense.title,
            notes=updated_expense.notes,
            spent_at=updated_expense.spent_at,
            category_id=updated_expense.category_id,
            merchant_id=updated_expense.merchant_id,
            raw_text=updated_expense.raw_text,
            nlp_confidence=updated_expense.nlp_confidence,
            needs_review=updated_expense.needs_review,
            source=updated_expense.source,
            created_at=updated_expense.created_at,
        )
