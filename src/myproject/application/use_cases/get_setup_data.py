"""Use Case: Get Setup Data for Mobile App."""

from datetime import datetime
from uuid import UUID

from myproject.application.dtos.setup_dto import CategoryMinimalDTO, MerchantMinimalDTO, SetupDataDTO
from myproject.domain.repositories.category_repository import CategoryRepository
from myproject.domain.repositories.expense_repository import ExpenseRepository
from myproject.domain.repositories.merchant_repository import MerchantRepository


class GetSetupData:
    """Use Case: Get setup data for mobile app initialization.

    Returns lightweight data that should be cached by the app:
    - Categories (hierarchical, no stats)
    - Merchants (ordered by frequency)
    - User config (basic totals)
    """

    def __init__(
        self,
        category_repo: CategoryRepository,
        merchant_repo: MerchantRepository,
        expense_repo: ExpenseRepository,
    ):
        self.category_repo = category_repo
        self.merchant_repo = merchant_repo
        self.expense_repo = expense_repo

    async def execute(self, user_id: UUID) -> SetupDataDTO:
        """Execute the use case.

        Args:
            user_id: User ID.

        Returns:
            Setup data DTO.
        """
        # 1. Get categories (global + user's)
        categories = await self.category_repo.find_all_for_user(
            user_id=user_id,
            include_global=True,
        )

        # Build category tree
        category_tree = self._build_category_tree(categories)

        # 2. Get merchants (all, ordered by frequency would need stats from expense_repo)
        merchants = await self.merchant_repo.find_by_user(user_id=user_id)

        # Convert to DTOs
        merchant_dtos = [
            MerchantMinimalDTO(
                id=m.id,
                display_name=m.display_name,
                normalized_name=m.normalized_name,
                expense_count=0,  # Would need to get from expenses
            )
            for m in merchants
        ]

        # 3. Get user config
        total_expenses = await self.expense_repo.count_by_user(user_id)
        has_personal_categories = any(c.is_personal() for c in categories)

        user_config = {
            "user_id": str(user_id),
            "default_currency": "PEN",
            "total_expenses": total_expenses,
            "total_categories": len(categories),
            "total_merchants": len(merchants),
            "has_personal_categories": has_personal_categories,
        }

        return SetupDataDTO(
            categories=category_tree,
            merchants=merchant_dtos,
            user_config=user_config,
            server_time=datetime.utcnow(),
        )

    def _build_category_tree(self, categories: list) -> list[CategoryMinimalDTO]:
        """Build hierarchical category tree."""
        nodes = {}

        for cat in categories:
            nodes[cat.id] = CategoryMinimalDTO(
                id=cat.id,
                name=cat.name,
                icon=cat.icon,
                color=cat.color,
                parent_id=cat.parent_id,
                is_global=cat.is_global(),
                children=[],
            )

        roots = []
        for cat in categories:
            node = nodes[cat.id]
            if cat.parent_id and cat.parent_id in nodes:
                nodes[cat.parent_id].children.append(node)
            else:
                roots.append(node)

        return roots
