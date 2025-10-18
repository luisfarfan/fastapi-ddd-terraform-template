"""Merchant endpoints."""

import uuid
from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from luppa.api.deps import CurrentUser
from luppa.api.schemas.merchant import (
    Merchant,
    MerchantCreate,
    MerchantDetail,
    MerchantList,
    MerchantStats,
    MerchantUpdate,
)
from luppa.db import get_db
from luppa.db.models import Expense
from luppa.db.models import Merchant as MerchantModel

router = APIRouter()


@router.get("", response_model=MerchantList)
async def list_merchants(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    search: str | None = Query(None, description="Search in merchant names"),
    order_by: str = Query("name", description="Order by: name, total_spent, last_visit"),
) -> MerchantList:
    """List all merchants for the current user with statistics.

    Args:
        current_user: Current authenticated user.
        db: Database session.
        page: Page number (starting from 1).
        page_size: Number of items per page (max 100).
        search: Optional search term for filtering merchants.
        order_by: Field to order by (name, total_spent, last_visit).

    Returns:
        Paginated list of merchants with statistics.
    """
    # Base query for merchants
    merchants_query = select(MerchantModel).where(MerchantModel.user_id == current_user.id)

    # Apply search filter
    if search:
        search_term = f"%{search.lower()}%"
        merchants_query = merchants_query.where(
            MerchantModel.normalized_name.ilike(search_term)
        )

    # Get total count
    count_query = select(func.count()).select_from(merchants_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # Apply ordering
    if order_by == "name":
        merchants_query = merchants_query.order_by(MerchantModel.display_name)
    # For other orderings, we'll sort after getting stats

    # Apply pagination
    offset = (page - 1) * page_size
    merchants_query = merchants_query.offset(offset).limit(page_size)

    # Execute query
    result = await db.execute(merchants_query)
    merchants = result.scalars().all()

    # Get statistics for each merchant
    merchant_details = []

    for merchant in merchants:
        # Query expenses for this merchant
        stats_query = select(
            func.count(Expense.id).label("total_expenses"),
            func.sum(Expense.amount).label("total_spent"),
            func.avg(Expense.amount).label("avg_expense"),
            func.max(Expense.spent_at).label("last_expense_date"),
            func.min(Expense.spent_at).label("first_expense_date"),
        ).where(
            Expense.user_id == current_user.id,
            Expense.merchant_id == merchant.id,
        )

        stats_result = await db.execute(stats_query)
        stats_row = stats_result.first()

        # Build stats
        stats = MerchantStats(
            total_expenses=stats_row.total_expenses or 0,
            total_spent=stats_row.total_spent or Decimal("0.00"),
            avg_expense=stats_row.avg_expense or Decimal("0.00"),
            last_expense_date=stats_row.last_expense_date,
            first_expense_date=stats_row.first_expense_date,
        )

        merchant_detail = MerchantDetail(
            id=merchant.id,
            user_id=merchant.user_id,
            display_name=merchant.display_name,
            normalized_name=merchant.normalized_name,
            created_at=merchant.created_at,
            stats=stats,
        )

        merchant_details.append(merchant_detail)

    # Apply ordering if needed
    if order_by == "total_spent":
        merchant_details.sort(key=lambda x: x.stats.total_spent)
    elif order_by == "last_visit":
        merchant_details.sort(
            key=lambda x: x.stats.last_expense_date or datetime.min,
            reverse=True,
        )

    return MerchantList(
        merchants=merchant_details,
        total=total,
        page=page,
        page_size=page_size,
        has_more=(page * page_size) < total,
    )


@router.get("/{merchant_id}", response_model=MerchantDetail)
async def get_merchant(
    merchant_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> MerchantDetail:
    """Get a specific merchant with detailed statistics.

    Args:
        merchant_id: Merchant ID.
        current_user: Current authenticated user.
        db: Database session.

    Returns:
        Merchant with statistics.

    Raises:
        HTTPException: If merchant not found or doesn't belong to user.
    """
    # Get merchant
    stmt = select(MerchantModel).where(
        MerchantModel.id == merchant_id,
        MerchantModel.user_id == current_user.id,
    )
    result = await db.execute(stmt)
    merchant = result.scalar_one_or_none()

    if not merchant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Merchant not found",
        )

    # Get statistics
    stats_query = select(
        func.count(Expense.id).label("total_expenses"),
        func.sum(Expense.amount).label("total_spent"),
        func.avg(Expense.amount).label("avg_expense"),
        func.max(Expense.spent_at).label("last_expense_date"),
        func.min(Expense.spent_at).label("first_expense_date"),
    ).where(
        Expense.user_id == current_user.id,
        Expense.merchant_id == merchant.id,
    )

    stats_result = await db.execute(stats_query)
    stats_row = stats_result.first()

    stats = MerchantStats(
        total_expenses=stats_row.total_expenses or 0,
        total_spent=stats_row.total_spent or Decimal("0.00"),
        avg_expense=stats_row.avg_expense or Decimal("0.00"),
        last_expense_date=stats_row.last_expense_date,
        first_expense_date=stats_row.first_expense_date,
    )

    return MerchantDetail(
        id=merchant.id,
        user_id=merchant.user_id,
        display_name=merchant.display_name,
        normalized_name=merchant.normalized_name,
        created_at=merchant.created_at,
        stats=stats,
    )


@router.post("", response_model=Merchant, status_code=status.HTTP_201_CREATED)
async def create_merchant(
    merchant_data: MerchantCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> MerchantModel:
    """Create a new merchant manually.

    Args:
        merchant_data: Merchant data.
        current_user: Current authenticated user.
        db: Database session.

    Returns:
        Created merchant.

    Raises:
        HTTPException: If merchant with same normalized_name already exists.
    """
    # Check if already exists
    stmt = select(MerchantModel).where(
        MerchantModel.user_id == current_user.id,
        MerchantModel.normalized_name == merchant_data.normalized_name,
    )
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Merchant with this normalized name already exists",
        )

    merchant = MerchantModel(
        user_id=current_user.id,
        display_name=merchant_data.display_name,
        normalized_name=merchant_data.normalized_name,
    )

    db.add(merchant)
    await db.commit()
    await db.refresh(merchant)

    return merchant


@router.put("/{merchant_id}", response_model=Merchant)
async def update_merchant(
    merchant_id: uuid.UUID,
    merchant_data: MerchantUpdate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> MerchantModel:
    """Update a merchant.

    Args:
        merchant_id: Merchant ID.
        merchant_data: Updated merchant data.
        current_user: Current authenticated user.
        db: Database session.

    Returns:
        Updated merchant.

    Raises:
        HTTPException: If merchant not found.
    """
    stmt = select(MerchantModel).where(
        MerchantModel.id == merchant_id,
        MerchantModel.user_id == current_user.id,
    )
    result = await db.execute(stmt)
    merchant = result.scalar_one_or_none()

    if not merchant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Merchant not found",
        )

    # Update fields
    update_data = merchant_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(merchant, field, value)

    await db.commit()
    await db.refresh(merchant)

    return merchant


@router.delete("/{merchant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_merchant(
    merchant_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a merchant.

    Args:
        merchant_id: Merchant ID.
        current_user: Current authenticated user.
        db: Database session.

    Raises:
        HTTPException: If merchant not found.
    """
    stmt = select(MerchantModel).where(
        MerchantModel.id == merchant_id,
        MerchantModel.user_id == current_user.id,
    )
    result = await db.execute(stmt)
    merchant = result.scalar_one_or_none()

    if not merchant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Merchant not found",
        )

    await db.delete(merchant)
    await db.commit()

