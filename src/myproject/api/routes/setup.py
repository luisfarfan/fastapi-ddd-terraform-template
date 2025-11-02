"""Setup endpoint - Clean Architecture."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.api.deps import CurrentUser
from myproject.api.schemas.setup import CategoryMinimal, MerchantMinimal, SetupResponse
from myproject.application.use_cases.get_setup_data import GetSetupData
from myproject.db import get_db
from myproject.infrastructure.persistence.repositories.category_repository_impl import (
    CategoryRepositoryImpl,
)
from myproject.infrastructure.persistence.repositories.expense_repository_impl import (
    ExpenseRepositoryImpl,
)
from myproject.infrastructure.persistence.repositories.merchant_repository_impl import (
    MerchantRepositoryImpl,
)

router = APIRouter(prefix="/setup", tags=["setup"])


def get_setup_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GetSetupData:
    """Dependency injection for GetSetupData use case."""
    category_repo = CategoryRepositoryImpl(db)
    merchant_repo = MerchantRepositoryImpl(db)
    expense_repo = ExpenseRepositoryImpl(db)

    return GetSetupData(
        category_repo=category_repo,
        merchant_repo=merchant_repo,
        expense_repo=expense_repo,
    )


@router.get("", response_model=SetupResponse)
async def get_setup(
    current_user: CurrentUser,
    use_case: Annotated[GetSetupData, Depends(get_setup_use_case)],
) -> SetupResponse:
    """Get setup data for mobile app initialization - Clean Architecture.

    Returns lightweight data that should be cached by the app:
    - Categories (hierarchical, no stats)
    - Merchants (ordered by frequency)
    - User config (basic totals)

    Cache Strategy:
    - Cache this response for 24 hours
    - Invalidate when server returns "cache_invalidated: true"
    - Refresh on pull-to-refresh or manual action

    Args:
        current_user: Current authenticated user.
        use_case: Injected use case.

    Returns:
        Setup data for caching.
    """
    # Execute use case
    setup_dto = await use_case.execute(current_user.id)

    # Convert DTOs to API schemas
    categories = [_convert_category_dto_to_schema(cat) for cat in setup_dto.categories]

    merchants = [
        MerchantMinimal(
            id=m.id,
            display_name=m.display_name,
            normalized_name=m.normalized_name,
            expense_count=m.expense_count,
            created_at=datetime.utcnow(),  # Placeholder, could come from DTO
        )
        for m in setup_dto.merchants
    ]

    return SetupResponse(
        categories=categories,
        merchants=merchants,
        user_config=setup_dto.user_config,
        server_time=setup_dto.server_time,
    )


def _convert_category_dto_to_schema(dto) -> CategoryMinimal:
    """Convert CategoryMinimalDTO to CategoryMinimal schema recursively."""
    return CategoryMinimal(
        id=dto.id,
        name=dto.name,
        icon=dto.icon,
        color=dto.color,
        parent_id=dto.parent_id,
        is_global=dto.is_global,
        children=[_convert_category_dto_to_schema(child) for child in dto.children],
    )
