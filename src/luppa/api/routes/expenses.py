"""Expense endpoints - Clean Architecture."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from luppa.api.deps import CurrentUser
from luppa.api.schemas.expense import (
    CategoryInfo,
    ExpenseCreateResponse,
    ExpenseFromText,
    ExpenseResponse,
    GPTExtractionResponse,
    MerchantInfo,
)
from luppa.api.schemas.setup import SetupMetadata
from luppa.application.dtos.expense_dto import CreateExpenseFromTextInput
from luppa.application.use_cases.create_expense_from_text import CreateExpenseFromText
from luppa.db import get_db
from luppa.db.models import Category, Expense
from luppa.infrastructure.persistence.repositories.category_repository_impl import (
    CategoryRepositoryImpl,
)
from luppa.infrastructure.persistence.repositories.expense_repository_impl import (
    ExpenseRepositoryImpl,
)
from luppa.infrastructure.persistence.repositories.merchant_repository_impl import (
    MerchantRepositoryImpl,
)
from luppa.services.openai_service import extract_expense_data_from_text

router = APIRouter()


def get_create_expense_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CreateExpenseFromText:
    """Dependency injection for CreateExpenseFromText use case."""
    expense_repo = ExpenseRepositoryImpl(db)
    merchant_repo = MerchantRepositoryImpl(db)
    category_repo = CategoryRepositoryImpl(db)

    # OpenAI service wrapper
    class OpenAIServiceWrapper:
        async def extract_expense_data_from_text(self, text: str, email: str, _db):
            return await extract_expense_data_from_text(text, email, db)

    return CreateExpenseFromText(
        expense_repo=expense_repo,
        merchant_repo=merchant_repo,
        category_repo=category_repo,
        openai_service=OpenAIServiceWrapper(),
    )


@router.post(
    "/from-text", response_model=ExpenseCreateResponse, status_code=status.HTTP_201_CREATED
)
async def create_expense_from_text(
    data: ExpenseFromText,
    current_user: CurrentUser,
    use_case: Annotated[CreateExpenseFromText, Depends(get_create_expense_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExpenseCreateResponse:
    """Create an expense from natural language text using ChatGPT.

    This endpoint:
    1. Sends the text to ChatGPT to extract structured data
    2. Automatically finds or creates the merchant
    3. Automatically finds or creates the category (using aliases)
    4. Creates the expense with all extracted data

    Args:
        data: Text input with the expense description.
        current_user: Current authenticated user.
        db: Database session.

    Returns:
        Created expense with all related data.

    Example:
        Input: "Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles"

        ChatGPT extracts:
        - merchant: "Pardo's Chicken"
        - category: "Comida/Restaurantes" (via alias "pollo a la brasa")
        - amount: 50
        - currency: PEN

        API creates:
        - Merchant if doesn't exist
        - Category if doesn't exist
        - Expense with all data linked
    """
    try:
        # Create input DTO
        input_dto = CreateExpenseFromTextInput(
            user_id=current_user.id,
            text=data.text,
            user_email=current_user.email,
        )

        # Execute use case (all business logic is here)
        expense_dto = await use_case.execute(input_dto)

        # Commit transaction
        await db.commit()

        # Load relationships for response
        stmt = (
            select(Expense)
            .options(
                selectinload(Expense.merchant),
                selectinload(Expense.category).selectinload(Category.parent),
            )
            .where(Expense.id == expense_dto.id)
        )
        result = await db.execute(stmt)
        expense_model = result.scalar_one()

        # Build setup metadata
        setup_metadata = SetupMetadata(
            category_created=expense_dto.category_created,
            merchant_created=expense_dto.merchant_created,
            cache_invalidated=expense_dto.cache_invalidated,
            new_category_id=expense_dto.new_category_id,
            new_merchant_id=expense_dto.new_merchant_id,
        )

        # Build response with full details
        merchant_info = None
        if expense_model.merchant:
            merchant_info = MerchantInfo(
                id=expense_model.merchant.id,
                display_name=expense_model.merchant.display_name,
                normalized_name=expense_model.merchant.normalized_name,
            )

        category_info = None
        if expense_model.category:
            parent_name = (
                expense_model.category.parent.name if expense_model.category.parent else None
            )
            full_path = (
                f"{parent_name}/{expense_model.category.name}"
                if parent_name
                else expense_model.category.name
            )

            category_info = CategoryInfo(
                id=expense_model.category.id,
                name=expense_model.category.name,
                parent_name=parent_name,
                full_path=full_path,
                icon=expense_model.category.icon,
            )

        # Return response with cache invalidation info
        expense_response = ExpenseResponse(
            id=expense_model.id,
            amount=expense_model.amount,
            currency=expense_model.currency,
            spent_at=expense_model.spent_at,
            title=expense_model.title,
            notes=expense_model.notes,
            merchant=merchant_info,
            category=category_info,
            raw_text=expense_model.raw_text,
            nlp_confidence=expense_model.nlp_confidence,
            needs_review=expense_model.needs_review,
            source=expense_model.source,
            created_at=expense_model.created_at,
        )

        return ExpenseCreateResponse(
            expense=expense_response,
            setup_metadata=setup_metadata,
        )

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating expense: {str(e)}",
        )


@router.post("/from-text/extract", response_model=GPTExtractionResponse)
async def extract_expense_data(
    data: ExpenseFromText,
    current_user: CurrentUser,
) -> dict:
    """Extract expense data from text using ChatGPT WITHOUT creating the expense.

    This is useful for:
    - Previewing what ChatGPT extracted
    - Testing the extraction
    - Allowing user to review before creating

    Args:
        data: Text input with the expense description.
        current_user: Current authenticated user.

    Returns:
        Extracted data from ChatGPT.
    """
    gpt_data = await extract_expense_data_from_text(data.text, current_user.email)

    if "error" in gpt_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error extracting data: {gpt_data['error']}",
        )

    return gpt_data
