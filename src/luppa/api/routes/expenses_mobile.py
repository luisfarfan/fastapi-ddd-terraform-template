"""Expense endpoints for mobile app."""

import math
import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from luppa.api.deps import CurrentUser
from luppa.api.schemas.expense import (
    CategoryInfo,
    ExpenseDetailResponse,
    ExpenseListItem,
    ExpenseListResponse,
    ExpenseStats,
    MerchantInfo,
    PaymentMethodInfo,
)
from luppa.db import get_db
from luppa.db.models import Category, Expense, Merchant, PaymentMethod

router = APIRouter()


@router.get("", response_model=ExpenseListResponse)
async def list_expenses(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    # Pagination
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    # Filters
    start_date: date | None = Query(None, description="Filter by start date"),
    end_date: date | None = Query(None, description="Filter by end date"),
    merchant_id: uuid.UUID | None = Query(None, description="Filter by merchant"),
    category_id: uuid.UUID | None = Query(None, description="Filter by category"),
    currency: str | None = Query(None, description="Filter by currency (PEN, USD, etc)"),
    min_amount: Decimal | None = Query(None, description="Minimum amount (absolute value)"),
    max_amount: Decimal | None = Query(None, description="Maximum amount (absolute value)"),
    needs_review: bool | None = Query(None, description="Filter by review status"),
    search: str | None = Query(None, max_length=100, description="Search in title/notes"),
    # Sorting
    sort_by: str = Query("spent_at", description="Sort field: spent_at, amount, created_at"),
    sort_order: str = Query("desc", description="Sort order: asc or desc"),
) -> ExpenseListResponse:
    """List expenses with pagination and filters for mobile app.

    Returns a paginated list of expenses with merchant and category info.
    Supports filtering by date range, merchant, category, currency, amount, and search.
    """
    # Build base query
    stmt = select(Expense).where(Expense.user_id == current_user.id)

    # Apply filters
    filters = []

    if start_date:
        filters.append(Expense.spent_at >= datetime.combine(start_date, datetime.min.time()))

    if end_date:
        filters.append(Expense.spent_at <= datetime.combine(end_date, datetime.max.time()))

    if merchant_id:
        filters.append(Expense.merchant_id == merchant_id)

    if category_id:
        filters.append(Expense.category_id == category_id)

    if currency:
        filters.append(Expense.currency == currency.upper())

    if min_amount is not None:
        # Amount is negative for expenses, so we compare absolute value
        filters.append(func.abs(Expense.amount) >= min_amount)

    if max_amount is not None:
        filters.append(func.abs(Expense.amount) <= max_amount)

    if needs_review is not None:
        filters.append(Expense.needs_review == needs_review)

    if search:
        search_filter = or_(
            Expense.title.ilike(f"%{search}%"),
            Expense.notes.ilike(f"%{search}%"),
        )
        filters.append(search_filter)

    if filters:
        stmt = stmt.where(and_(*filters))

    # Count total (before pagination)
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    # Apply sorting
    if sort_order == "desc":
        order_col = desc(getattr(Expense, sort_by, Expense.spent_at))
    else:
        order_col = getattr(Expense, sort_by, Expense.spent_at)

    stmt = stmt.order_by(order_col)

    # Apply pagination
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    # Load relationships
    stmt = stmt.options(
        selectinload(Expense.merchant),
        selectinload(Expense.category),
    )

    # Execute query
    result = await db.execute(stmt)
    expenses = result.scalars().all()

    # Build response items
    items = []
    total_amount = Decimal("0.00")
    currency_breakdown: dict[str, Decimal] = {}

    for expense in expenses:
        # Build simplified item
        item = ExpenseListItem(
            id=expense.id,
            amount=expense.amount,
            currency=expense.currency,
            spent_at=expense.spent_at,
            title=expense.title,
            merchant_name=expense.merchant.display_name if expense.merchant else None,
            merchant_id=expense.merchant.id if expense.merchant else None,
            category_name=expense.category.name if expense.category else None,
            category_icon=expense.category.icon if expense.category else None,
            category_id=expense.category.id if expense.category else None,
            needs_review=expense.needs_review,
            has_photo=expense.photo_url is not None,
        )
        items.append(item)

        # Calculate totals
        total_amount += expense.amount
        curr = expense.currency
        currency_breakdown[curr] = currency_breakdown.get(curr, Decimal("0.00")) + expense.amount

    # Calculate total pages
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return ExpenseListResponse(
        expenses=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        total_amount=total_amount,
        currency_breakdown=currency_breakdown,
    )


@router.get("/stats", response_model=ExpenseStats)
async def get_expense_stats(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    start_date: date | None = Query(None, description="Stats start date"),
    end_date: date | None = Query(None, description="Stats end date"),
    days: int = Query(30, ge=1, le=365, description="Last N days (if dates not provided)"),
) -> ExpenseStats:
    """Get expense statistics for dashboard.

    Returns aggregated statistics including:
    - Total spent/income/net
    - Breakdown by currency
    - Top categories
    - Top merchants
    - Daily breakdown
    """
    # Determine date range
    if not end_date:
        end_date = date.today()

    if not start_date:
        start_date = end_date - timedelta(days=days - 1)

    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())

    # Base query for the period
    base_stmt = select(Expense).where(
        Expense.user_id == current_user.id,
        Expense.spent_at >= start_dt,
        Expense.spent_at <= end_dt,
    )

    # Get all expenses for the period
    result = await db.execute(
        base_stmt.options(
            selectinload(Expense.merchant),
            selectinload(Expense.category),
        )
    )
    expenses = result.scalars().all()

    # Calculate basic stats
    total_spent = Decimal("0.00")
    total_income = Decimal("0.00")
    by_currency: dict[str, Decimal] = {}
    category_totals: dict[str, dict] = {}
    merchant_totals: dict[str, dict] = {}
    daily_totals: dict[date, Decimal] = {}
    pending_review = 0

    for expense in expenses:
        amount = expense.amount
        curr = expense.currency

        # Income vs expense
        if amount < 0:
            total_spent += abs(amount)
        else:
            total_income += amount

        # By currency
        by_currency[curr] = by_currency.get(curr, Decimal("0.00")) + amount

        # By category
        if expense.category:
            cat_id = str(expense.category.id)
            if cat_id not in category_totals:
                category_totals[cat_id] = {
                    "category_id": cat_id,
                    "category_name": expense.category.name,
                    "category_icon": expense.category.icon,
                    "total": Decimal("0.00"),
                    "count": 0,
                }
            category_totals[cat_id]["total"] += abs(amount)
            category_totals[cat_id]["count"] += 1

        # By merchant
        if expense.merchant:
            merch_id = str(expense.merchant.id)
            if merch_id not in merchant_totals:
                merchant_totals[merch_id] = {
                    "merchant_id": merch_id,
                    "merchant_name": expense.merchant.display_name,
                    "total": Decimal("0.00"),
                    "count": 0,
                }
            merchant_totals[merch_id]["total"] += abs(amount)
            merchant_totals[merch_id]["count"] += 1

        # Daily breakdown
        day = expense.spent_at.date()
        daily_totals[day] = daily_totals.get(day, Decimal("0.00")) + amount

        # Pending review
        if expense.needs_review:
            pending_review += 1

    # Sort and get top 5 categories
    top_categories = sorted(
        category_totals.values(),
        key=lambda x: x["total"],
        reverse=True,
    )[:5]

    # Sort and get top 5 merchants
    top_merchants = sorted(
        merchant_totals.values(),
        key=lambda x: x["total"],
        reverse=True,
    )[:5]

    # Build daily breakdown (fill missing days with 0)
    daily_breakdown = []
    current = start_date
    while current <= end_date:
        daily_breakdown.append({
            "date": current.isoformat(),
            "total": float(daily_totals.get(current, Decimal("0.00"))),
            "count": sum(1 for e in expenses if e.spent_at.date() == current),
        })
        current += timedelta(days=1)

    return ExpenseStats(
        total_spent=total_spent,
        total_income=total_income,
        net=total_income - total_spent,
        total_transactions=len(expenses),
        by_currency={k: float(v) for k, v in by_currency.items()},
        top_categories=[
            {
                **cat,
                "total": float(cat["total"]),
            }
            for cat in top_categories
        ],
        top_merchants=[
            {
                **merch,
                "total": float(merch["total"]),
            }
            for merch in top_merchants
        ],
        daily_breakdown=daily_breakdown,
        pending_review=pending_review,
    )


@router.get("/{expense_id}", response_model=ExpenseDetailResponse)
async def get_expense_detail(
    expense_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> ExpenseDetailResponse:
    """Get detailed information for a single expense.

    Returns complete expense details including:
    - Full merchant information
    - Full category information with hierarchy
    - Payment method details
    - Location data
    - AI/NLP metadata
    """
    stmt = (
        select(Expense)
        .where(
            Expense.id == expense_id,
            Expense.user_id == current_user.id,
        )
        .options(
            selectinload(Expense.merchant),
            selectinload(Expense.category).selectinload(Category.parent),
            selectinload(Expense.payment_method),
        )
    )

    result = await db.execute(stmt)
    expense = result.scalar_one_or_none()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )

    # Build merchant info
    merchant_info = None
    if expense.merchant:
        merchant_info = MerchantInfo(
            id=expense.merchant.id,
            display_name=expense.merchant.display_name,
            normalized_name=expense.merchant.normalized_name,
        )

    # Build category info
    category_info = None
    if expense.category:
        parent_name = expense.category.parent.name if expense.category.parent else None
        full_path = (
            f"{parent_name}/{expense.category.name}"
            if parent_name
            else expense.category.name
        )

        category_info = CategoryInfo(
            id=expense.category.id,
            name=expense.category.name,
            parent_name=parent_name,
            full_path=full_path,
            icon=expense.category.icon,
        )

    # Build payment method info
    payment_method_info = None
    if expense.payment_method:
        payment_method_info = PaymentMethodInfo(
            id=expense.payment_method.id,
            name=expense.payment_method.name,
            type=expense.payment_method.type,
        )

    return ExpenseDetailResponse(
        id=expense.id,
        amount=expense.amount,
        currency=expense.currency,
        spent_at=expense.spent_at,
        title=expense.title,
        notes=expense.notes,
        photo_url=expense.photo_url,
        merchant=merchant_info,
        category=category_info,
        payment_method=payment_method_info,
        geo_lat=expense.geo_lat,
        geo_lng=expense.geo_lng,
        raw_text=expense.raw_text,
        nlp_confidence=expense.nlp_confidence,
        needs_review=expense.needs_review,
        source=expense.source,
        created_at=expense.created_at,
    )

