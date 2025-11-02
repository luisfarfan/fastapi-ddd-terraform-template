"""Expense endpoints - Clean Architecture."""

import uuid
from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from myproject.api.deps import CurrentUser
from myproject.api.schemas.expense import (
    CategoryInfo,
    ExpenseCreateResponse,
    ExpenseDetailResponse,
    ExpenseFromText,
    ExpenseListItem,
    ExpenseListResponse,
    ExpenseResponse,
    ExpenseStats,
    GPTExtractionResponse,
    MerchantInfo,
    PaymentMethodInfo,
)
from myproject.api.schemas.setup import SetupMetadata
from myproject.api.schemas.update_expense import UpdateExpenseRequest
from myproject.application.dtos.expense_dto import CreateExpenseFromTextInput
from myproject.application.dtos.update_expense_dto import DeleteExpenseInput, UpdateExpenseInput
from myproject.application.use_cases.create_expense_from_text import CreateExpenseFromText
from myproject.application.use_cases.delete_expense import DeleteExpense
from myproject.application.use_cases.get_expense_by_id import GetExpenseById
from myproject.application.use_cases.get_expense_stats import GetExpenseStats
from myproject.application.use_cases.get_expenses_with_filters import GetExpensesWithFilters
from myproject.application.use_cases.update_expense import UpdateExpense
from myproject.db import get_db
from myproject.db.models import Category, Expense
from myproject.infrastructure.persistence.repositories.category_repository_impl import (
    CategoryRepositoryImpl,
)
from myproject.infrastructure.persistence.repositories.expense_repository_impl import (
    ExpenseRepositoryImpl,
)
from myproject.infrastructure.persistence.repositories.merchant_repository_impl import (
    MerchantRepositoryImpl,
)
from myproject.services.openai_service import extract_expense_data_from_text

router = APIRouter(tags=["expenses"])


# ========================================
# Dependency Injection for Use Cases
# ========================================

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


def get_expenses_list_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GetExpensesWithFilters:
    """Dependency injection for GetExpensesWithFilters use case."""
    expense_repo = ExpenseRepositoryImpl(db)
    return GetExpensesWithFilters(expense_repo=expense_repo)


def get_expense_by_id_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GetExpenseById:
    """Dependency injection for GetExpenseById use case."""
    expense_repo = ExpenseRepositoryImpl(db)
    return GetExpenseById(expense_repo=expense_repo)


def get_stats_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GetExpenseStats:
    """Dependency injection for GetExpenseStats use case."""
    expense_repo = ExpenseRepositoryImpl(db)
    return GetExpenseStats(expense_repo=expense_repo)


def get_update_expense_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UpdateExpense:
    """Dependency injection for UpdateExpense use case."""
    expense_repo = ExpenseRepositoryImpl(db)
    return UpdateExpense(expense_repo=expense_repo)


def get_delete_expense_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DeleteExpense:
    """Dependency injection for DeleteExpense use case."""
    expense_repo = ExpenseRepositoryImpl(db)
    return DeleteExpense(expense_repo=expense_repo)


# ========================================
# Endpoints
# ========================================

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


@router.get("", response_model=ExpenseListResponse)
async def list_expenses(
    current_user: CurrentUser,
    use_case: Annotated[GetExpensesWithFilters, Depends(get_expenses_list_use_case)],
    # Pagination
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    # Filters
    start_date: date | None = Query(None, description="Filter by start date"),
    end_date: date | None = Query(None, description="Filter by end date"),
    merchant_ids: list[uuid.UUID] | None = Query(
        None, description="Filter by merchants (multiple)"
    ),
    category_ids: list[uuid.UUID] | None = Query(
        None, description="Filter by categories (multiple)"
    ),
    currency: str | None = Query(None, description="Filter by currency (PEN, USD, etc)"),
    min_amount: Decimal | None = Query(None, description="Minimum amount (absolute value)"),
    max_amount: Decimal | None = Query(None, description="Maximum amount (absolute value)"),
    needs_review: bool | None = Query(None, description="Filter by review status"),
    search: str | None = Query(None, max_length=100, description="Search in title/notes"),
    # Sorting
    sort_by: str = Query("spent_at", description="Sort field: spent_at, amount, created_at"),
    sort_order: str = Query("desc", description="Sort order: asc or desc"),
) -> ExpenseListResponse:
    """List expenses with pagination and filters - Clean Architecture.

    Uses GetExpensesWithFilters use case.
    All business logic is in the use case and repository.
    """
    # Execute use case
    result = await use_case.execute(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        start_date=start_date,
        end_date=end_date,
        merchant_ids=merchant_ids,
        category_ids=category_ids,
        currency=currency,
        min_amount=min_amount,
        max_amount=max_amount,
        needs_review=needs_review,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    # Convert to response schema
    expense_items = []
    for exp_data in result["expenses"]:
        exp_model = exp_data["expense"]

        # Build category info
        category_info = None
        if exp_data["category"]:
            cat = exp_data["category"]
            category_info = CategoryInfo(
                id=cat.id,
                name=cat.name,
                icon=cat.icon,
                color=cat.color,
                full_path=cat.name,
            )

        # Build merchant info
        merchant_info = None
        if exp_data["merchant"]:
            merch = exp_data["merchant"]
            merchant_info = MerchantInfo(
                id=merch.id,
                display_name=merch.display_name,
                normalized_name=merch.normalized_name,
            )

        # Build payment method info
        payment_method_info = None
        if exp_data["payment_method"]:
            pm = exp_data["payment_method"]
            payment_method_info = PaymentMethodInfo(
                id=pm.id,
                name=pm.name,
                kind=pm.kind,
            )

        expense_items.append(
            ExpenseListItem(
                id=exp_model.id,
                amount=float(exp_model.amount),
                currency=exp_model.currency,
                spent_at=exp_model.spent_at,
                title=exp_model.title,
                category=category_info,
                merchant=merchant_info,
                payment_method=payment_method_info,
                needs_review=exp_model.needs_review,
                nlp_confidence=(
                    float(exp_model.nlp_confidence) if exp_model.nlp_confidence else None
                ),
            )
        )

    return ExpenseListResponse(
        expenses=expense_items,
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
        has_next=result["has_next"],
        has_prev=result["has_prev"],
    )


@router.get("/stats", response_model=ExpenseStats)
async def get_expense_statistics(
    current_user: CurrentUser,
    use_case: Annotated[GetExpenseStats, Depends(get_stats_use_case)],
    days: int = Query(30, ge=1, le=365, description="Number of days for statistics"),
) -> ExpenseStats:
    """Get expense statistics for dashboard - Clean Architecture.

    Uses GetExpenseStats use case.
    Returns aggregated statistics for the specified period.
    """
    # Execute use case
    stats = await use_case.execute(
        user_id=current_user.id,
        days=days,
    )

    return ExpenseStats(
        total_expenses=stats["total_expenses"],
        total_amount=stats["total_amount"],
        average_expense=stats["average_expense"],
        period_days=stats["period_days"],
        start_date=stats["start_date"],
        end_date=stats["end_date"],
        top_categories=stats["top_categories"],
        top_merchants=stats["top_merchants"],
        daily_breakdown=stats["daily_breakdown"],
    )


@router.get("/{expense_id}", response_model=ExpenseDetailResponse)
async def get_expense_detail(
    expense_id: uuid.UUID,
    current_user: CurrentUser,
    use_case: Annotated[GetExpenseById, Depends(get_expense_by_id_use_case)],
) -> ExpenseDetailResponse:
    """Get detailed expense information - Clean Architecture.

    Uses GetExpenseById use case.
    Returns expense with all related entities loaded.
    """
    try:
        # Execute use case
        expense_data = await use_case.execute(
            expense_id=expense_id,
            user_id=current_user.id,
        )

        if not expense_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense not found",
            )

        exp_model = expense_data["expense"]

        # Build category info
        category_info = None
        if expense_data["category"]:
            cat = expense_data["category"]
            parent_name = cat.parent.name if cat.parent else None
            full_path = f"{parent_name}/{cat.name}" if parent_name else cat.name

            category_info = CategoryInfo(
                id=cat.id,
                name=cat.name,
                parent_name=parent_name,
                full_path=full_path,
                icon=cat.icon,
            )

        # Build merchant info
        merchant_info = None
        if expense_data["merchant"]:
            merch = expense_data["merchant"]
            merchant_info = MerchantInfo(
                id=merch.id,
                display_name=merch.display_name,
                normalized_name=merch.normalized_name,
            )

        # Build payment method info
        payment_method_info = None
        if expense_data["payment_method"]:
            pm = expense_data["payment_method"]
            payment_method_info = PaymentMethodInfo(
                id=pm.id,
                name=pm.name,
                kind=pm.kind,
            )

        return ExpenseDetailResponse(
            id=exp_model.id,
            amount=float(exp_model.amount),
            currency=exp_model.currency,
            spent_at=exp_model.spent_at,
            title=exp_model.title,
            notes=exp_model.notes,
            category=category_info,
            merchant=merchant_info,
            payment_method=payment_method_info,
            raw_text=exp_model.raw_text,
            nlp_confidence=float(exp_model.nlp_confidence) if exp_model.nlp_confidence else None,
            needs_review=exp_model.needs_review,
            source=exp_model.source,
            created_at=exp_model.created_at,
        )

    except ValueError as e:
        # Business rule violation (e.g., unauthorized)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: uuid.UUID,
    data: UpdateExpenseRequest,
    current_user: CurrentUser,
    use_case: Annotated[UpdateExpense, Depends(get_update_expense_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExpenseResponse:
    """Update an expense - Clean Architecture.

    Uses UpdateExpense use case.
    Only updates provided fields (partial update).

    Business rules:
    - User can only update their own expenses
    - Significant changes mark expense for review
    - All validations enforced in domain layer
    """
    try:
        # Create input DTO
        input_dto = UpdateExpenseInput(
            expense_id=expense_id,
            user_id=current_user.id,
            amount=data.amount,
            currency=data.currency,
            title=data.title,
            notes=data.notes,
            spent_at=data.spent_at,
            category_id=data.category_id,
            merchant_id=data.merchant_id,
            payment_method_id=data.payment_method_id,
            needs_review=data.needs_review,
        )

        # Execute use case
        expense_dto = await use_case.execute(input_dto)

        # Commit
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

        # Build response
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

        return ExpenseResponse(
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

    except ValueError as e:
        # Business rule violation or unauthorized
        if "Unauthorized" in str(e):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=str(e),
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(e),
            )
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating expense: {str(e)}",
        )


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: uuid.UUID,
    current_user: CurrentUser,
    use_case: Annotated[DeleteExpense, Depends(get_delete_expense_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """Delete an expense - Clean Architecture.

    Uses DeleteExpense use case.

    Business rules:
    - User can only delete their own expenses
    - Returns 204 No Content on success
    - Returns 404 if expense not found
    """
    try:
        # Create input DTO
        input_dto = DeleteExpenseInput(
            expense_id=expense_id,
            user_id=current_user.id,
        )

        # Execute use case
        deleted = await use_case.execute(input_dto)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense not found",
            )

        # Commit
        await db.commit()

        # Return 204 No Content (no body)
        return None

    except ValueError as e:
        # Unauthorized
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting expense: {str(e)}",
        )
