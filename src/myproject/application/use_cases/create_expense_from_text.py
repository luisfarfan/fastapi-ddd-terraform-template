"""Use Case: Create Expense from Natural Language Text."""

from decimal import Decimal
from typing import Any
from uuid import UUID

from myproject.application.dtos.expense_dto import CreateExpenseFromTextInput, ExpenseDTO
from myproject.domain.entities.category import CategoryEntity
from myproject.domain.entities.expense import ExpenseEntity
from myproject.domain.entities.merchant import MerchantEntity
from myproject.domain.repositories.category_repository import CategoryRepository
from myproject.domain.repositories.expense_repository import ExpenseRepository
from myproject.domain.repositories.merchant_repository import MerchantRepository


class CreateExpenseFromText:
    """Use Case: Create expense from natural language text.

    This encapsulates the business logic for:
    1. Extracting data from text using AI
    2. Creating or finding merchant
    3. Creating or finding category
    4. Creating expense entity
    5. Tracking what was created for cache invalidation

    Clean Architecture: Use Case coordinates repositories but doesn't
    know about SQLAlchemy, FastAPI, or any framework details.
    """

    def __init__(
        self,
        expense_repo: ExpenseRepository,
        merchant_repo: MerchantRepository,
        category_repo: CategoryRepository,
        openai_service: Any,  # Interface would be better, but keeping simple
    ):
        """Initialize with repository dependencies (injected)."""
        self.expense_repo = expense_repo
        self.merchant_repo = merchant_repo
        self.category_repo = category_repo
        self.openai_service = openai_service

    async def execute(self, input_dto: CreateExpenseFromTextInput) -> ExpenseDTO:
        """Execute the use case.

        Args:
            input_dto: Input with user_id, text, and email.

        Returns:
            ExpenseDTO with created expense and metadata.

        Raises:
            ValueError: If text is invalid or processing fails.
        """
        # Track what was created for cache invalidation
        metadata = {
            "category_created": False,
            "merchant_created": False,
            "new_category_id": None,
            "new_merchant_id": None,
        }

        # 1. Extract data from text using ChatGPT
        gpt_data = await self.openai_service.extract_expense_data_from_text(
            input_dto.text,
            input_dto.user_email,
            None,  # db session - handled by service
        )

        # Validate it's a valid expense
        if not gpt_data.get("is_valid_expense", True):
            raise ValueError(gpt_data.get("reason", "Text does not describe a valid expense"))

        # 2. Find or create merchant
        merchant_id = None
        if gpt_data.get("merchant"):
            merchant_id, was_created = await self._find_or_create_merchant(
                input_dto.user_id,
                gpt_data["merchant"],
            )
            if was_created:
                metadata["merchant_created"] = True
                metadata["new_merchant_id"] = merchant_id

        # 3. Find or create category
        category_id = None
        if gpt_data.get("category_suggestion"):
            # ChatGPT suggests a new category
            category_id, was_created = await self._create_suggested_category(
                input_dto.user_id,
                gpt_data["category_suggestion"],
                gpt_data.get("parent_category"),
            )
            if was_created:
                metadata["category_created"] = True
                metadata["new_category_id"] = category_id
        elif gpt_data.get("category"):
            # Use existing category
            category_id = await self._find_category_by_name(
                input_dto.user_id,
                gpt_data["category"],
            )

        # 4. Create expense entity (domain logic)
        expense_entity = ExpenseEntity.create_from_text(
            user_id=input_dto.user_id,
            amount=Decimal(str(gpt_data["amount"])),
            currency=gpt_data.get("currency", "PEN"),
            title=gpt_data.get("description", "")[:255],
            raw_text=input_dto.text,
            confidence=Decimal(str(gpt_data.get("confidence", 0.0))),
            category_id=category_id,
            merchant_id=merchant_id,
            notes=gpt_data.get("notes"),
            spent_at=None,  # Could parse gpt_data["date"] here
        )

        # 5. Persist expense
        created_expense = await self.expense_repo.create(expense_entity)

        # 6. Build response DTO
        cache_invalidated = metadata["category_created"] or metadata["merchant_created"]

        return ExpenseDTO(
            id=created_expense.id,
            user_id=created_expense.user_id,
            amount=created_expense.money.amount,
            currency=created_expense.money.currency,
            title=created_expense.title,
            notes=created_expense.notes,
            spent_at=created_expense.spent_at,
            category_id=created_expense.category_id,
            merchant_id=created_expense.merchant_id,
            raw_text=created_expense.raw_text,
            nlp_confidence=created_expense.nlp_confidence,
            needs_review=created_expense.needs_review,
            source=created_expense.source,
            created_at=created_expense.created_at,
            category_created=metadata["category_created"],
            merchant_created=metadata["merchant_created"],
            cache_invalidated=cache_invalidated,
            new_category_id=metadata["new_category_id"],
            new_merchant_id=metadata["new_merchant_id"],
        )

    async def _find_or_create_merchant(
        self,
        user_id: UUID,
        merchant_data: dict[str, str],
    ) -> tuple[UUID, bool]:
        """Find or create merchant.

        Returns:
            Tuple of (merchant_id, was_created).
        """
        display_name = merchant_data.get("display_name", "")
        normalized_name = merchant_data.get("normalized_name") or MerchantEntity._normalize(
            display_name
        )

        # Try to find existing
        existing = await self.merchant_repo.find_by_normalized_name(
            user_id,
            normalized_name,
        )

        if existing:
            return existing.id, False

        # Create new
        merchant = MerchantEntity(
            user_id=user_id,
            display_name=display_name,
            normalized_name=normalized_name,
        )
        merchant.validate()

        created = await self.merchant_repo.create(merchant)
        return created.id, True

    async def _create_suggested_category(
        self,
        user_id: UUID,
        category_name: str,
        parent_name: str | None,
    ) -> tuple[UUID, bool]:
        """Create category from ChatGPT suggestion.

        Returns:
            Tuple of (category_id, was_created).
        """
        # Find parent if specified
        parent_id = None
        if parent_name:
            parent = await self.category_repo.find_by_name(
                name=parent_name,
                user_id=None,  # Search global parents only
                parent_id=None,
            )
            if parent:
                parent_id = parent.id

        # Check if already exists
        existing = await self.category_repo.find_by_name(
            name=category_name,
            user_id=user_id,
            parent_id=parent_id,
        )

        if existing:
            return existing.id, False

        # Create new
        category = CategoryEntity(
            user_id=user_id,
            parent_id=parent_id,
            name=category_name,
            kind="expense",
            color="#A0AEC0",
            icon="📦",
        )
        category.validate()

        created = await self.category_repo.create(category)
        return created.id, True

    async def _find_category_by_name(
        self,
        user_id: UUID,
        category_name: str,
    ) -> UUID | None:
        """Find category by name (global or user's)."""
        # Try global first
        category = await self.category_repo.find_by_name(
            name=category_name,
            user_id=None,
            parent_id=None,
        )

        if category:
            return category.id

        # Try user's personal categories
        category = await self.category_repo.find_by_name(
            name=category_name,
            user_id=user_id,
            parent_id=None,
        )

        return category.id if category else None
