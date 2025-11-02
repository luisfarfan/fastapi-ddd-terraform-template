"""Merchant routes for listing and managing merchants."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.api.deps import CurrentUser
from myproject.api.schemas.merchant import (
    MerchantDetailResponse,
    MerchantListResponse,
    MerchantWithStats,
)
from myproject.db import get_db
from myproject.db.models import Category, Expense, Merchant

router = APIRouter(prefix="/merchants", tags=["merchants"])


@router.get("", response_model=MerchantListResponse)
async def list_merchants(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
    search: str | None = Query(None, description="Search merchant by name"),
    sort_by: str = Query("expense_count", description="Sort by: expense_count, total_amount, display_name"),
    sort_order: str = Query("desc", description="Sort order: asc, desc"),
    limit: int = Query(100, ge=1, le=500),
) -> MerchantListResponse:
    """List all merchants for the current user.

    Args:
        db: Database session.
        current_user: Current authenticated user.
        search: Optional search query.
        sort_by: Field to sort by.
        sort_order: Sort order (asc/desc).
        limit: Maximum number of results.

    Returns:
        List of merchants with statistics.
    """
    # Build base query for merchants with stats
    subquery = (
        select(
            Merchant.id,
            Merchant.display_name,
            Merchant.normalized_name,
            Merchant.created_at,
            func.count(Expense.id).label("expense_count"),
            func.sum(func.abs(Expense.amount)).label("total_amount"),
            func.avg(func.abs(Expense.amount)).label("avg_amount"),
            func.max(Expense.spent_at).label("last_expense_date"),
        )
        .select_from(Merchant)
        .join(Expense, Expense.merchant_id == Merchant.id)
        .where(
            Merchant.user_id == current_user.id,
            Expense.user_id == current_user.id,
        )
        .group_by(Merchant.id, Merchant.display_name, Merchant.normalized_name, Merchant.created_at)
    )

    # Apply search filter
    if search:
        search_lower = search.lower()
        subquery = subquery.where(
            (Merchant.display_name.ilike(f"%{search}%"))
            | (Merchant.normalized_name.ilike(f"%{search_lower}%"))
        )

    subquery = subquery.subquery()

    # Build main query
    stmt = select(
        subquery.c.id,
        subquery.c.display_name,
        subquery.c.normalized_name,
        subquery.c.created_at,
        subquery.c.expense_count,
        subquery.c.total_amount,
        subquery.c.avg_amount,
        subquery.c.last_expense_date,
    )

    # Apply sorting
    if sort_by == "expense_count":
        order_col = subquery.c.expense_count
    elif sort_by == "total_amount":
        order_col = subquery.c.total_amount
    elif sort_by == "display_name":
        order_col = subquery.c.display_name
    else:
        order_col = subquery.c.expense_count

    if sort_order == "asc":
        stmt = stmt.order_by(order_col.asc())
    else:
        stmt = stmt.order_by(order_col.desc())

    stmt = stmt.limit(limit)

    # Execute query
    result = await db.execute(stmt)
    rows = result.all()

    # Get top category for each merchant
    merchants_with_stats = []
    for row in rows:
        # Get top category for this merchant
        top_category_stmt = (
            select(Category.name, func.count(Expense.id).label("count"))
            .select_from(Expense)
            .join(Category, Expense.category_id == Category.id)
            .where(
                Expense.user_id == current_user.id,
                Expense.merchant_id == row.id,
            )
            .group_by(Category.name)
            .order_by(func.count(Expense.id).desc())
            .limit(1)
        )
        top_category_result = await db.execute(top_category_stmt)
        top_category_row = top_category_result.first()
        top_category = top_category_row[0] if top_category_row else None

        merchants_with_stats.append(
            MerchantWithStats(
                id=row.id,
                display_name=row.display_name,
                normalized_name=row.normalized_name,
                expense_count=row.expense_count,
                total_amount=float(row.total_amount) if row.total_amount else 0.0,
                avg_amount=float(row.avg_amount) if row.avg_amount else 0.0,
                last_expense_date=row.last_expense_date,
                top_category=top_category,
                created_at=row.created_at,
            )
        )

    # Get top 10 merchants
    top_merchants = merchants_with_stats[:10]

    return MerchantListResponse(
        merchants=merchants_with_stats,
        total=len(merchants_with_stats),
        top_merchants=top_merchants,
    )


@router.get("/{merchant_id}", response_model=MerchantDetailResponse)
async def get_merchant(
    merchant_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> MerchantDetailResponse:
    """Get detailed merchant information.

    Args:
        merchant_id: Merchant ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Detailed merchant information.

    Raises:
        HTTPException: If merchant not found or not accessible.
    """
    # Get merchant
    stmt = select(Merchant).where(
        Merchant.id == merchant_id,
        Merchant.user_id == current_user.id,
    )
    result = await db.execute(stmt)
    merchant = result.scalar_one_or_none()

    if not merchant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Merchant not found",
        )

    # Get basic stats
    stats_stmt = (
        select(
            func.count(Expense.id).label("expense_count"),
            func.sum(func.abs(Expense.amount)).label("total_amount"),
            func.avg(func.abs(Expense.amount)).label("avg_amount"),
            func.max(Expense.spent_at).label("last_expense_date"),
            func.min(Expense.spent_at).label("first_expense_date"),
        )
        .where(
            Expense.user_id == current_user.id,
            Expense.merchant_id == merchant_id,
        )
    )
    stats_result = await db.execute(stats_stmt)
    stats = stats_result.one()

    # Get top categories
    top_categories_stmt = (
        select(
            Category.name,
            func.count(Expense.id).label("count"),
            func.sum(func.abs(Expense.amount)).label("total"),
        )
        .select_from(Expense)
        .join(Category, Expense.category_id == Category.id)
        .where(
            Expense.user_id == current_user.id,
            Expense.merchant_id == merchant_id,
        )
        .group_by(Category.name)
        .order_by(func.count(Expense.id).desc())
        .limit(5)
    )
    top_categories_result = await db.execute(top_categories_stmt)
    top_categories = [
        {
            "category": row.name,
            "count": row.count,
            "total": float(row.total) if row.total else 0.0,
        }
        for row in top_categories_result
    ]

    # Get monthly spending
    monthly_spending_stmt = (
        select(
            func.to_char(Expense.spent_at, "YYYY-MM").label("month"),
            func.count(Expense.id).label("count"),
            func.sum(func.abs(Expense.amount)).label("total"),
        )
        .where(
            Expense.user_id == current_user.id,
            Expense.merchant_id == merchant_id,
        )
        .group_by(func.to_char(Expense.spent_at, "YYYY-MM"))
        .order_by(func.to_char(Expense.spent_at, "YYYY-MM").desc())
        .limit(12)
    )
    monthly_spending_result = await db.execute(monthly_spending_stmt)
    monthly_spending = [
        {
            "month": row.month,
            "count": row.count,
            "total": float(row.total) if row.total else 0.0,
        }
        for row in monthly_spending_result
    ]

    return MerchantDetailResponse(
        id=merchant.id,
        display_name=merchant.display_name,
        normalized_name=merchant.normalized_name,
        expense_count=stats.expense_count,
        total_amount=float(stats.total_amount) if stats.total_amount else 0.0,
        avg_amount=float(stats.avg_amount) if stats.avg_amount else 0.0,
        last_expense_date=stats.last_expense_date,
        first_expense_date=stats.first_expense_date,
        top_categories=top_categories,
        monthly_spending=monthly_spending,
        created_at=merchant.created_at,
    )
