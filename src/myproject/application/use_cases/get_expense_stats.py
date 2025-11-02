"""Use Case: Get Expense Statistics."""

from datetime import date, timedelta
from uuid import UUID

from myproject.domain.repositories.expense_repository import ExpenseRepository


class GetExpenseStats:
    """Use Case: Get expense statistics for dashboard.

    Calculates:
    - Total expenses
    - Total amount
    - Average expense
    - Top categories
    - Top merchants
    - Daily breakdown
    """

    def __init__(self, expense_repo: ExpenseRepository):
        self.expense_repo = expense_repo

    async def execute(
        self,
        user_id: UUID,
        days: int = 30,
    ) -> dict:
        """Execute the use case.

        Args:
            user_id: User ID.
            days: Number of days to include in stats (default: 30).

        Returns:
            Statistics dict.
        """
        # Calculate date range
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        # Get stats from repository
        stats = await self.expense_repo.get_stats_for_period(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
        )

        # Add period info
        stats["period_days"] = days
        stats["start_date"] = start_date
        stats["end_date"] = end_date

        return stats
