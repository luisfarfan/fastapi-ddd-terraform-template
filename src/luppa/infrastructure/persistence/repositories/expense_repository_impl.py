"""SQLAlchemy implementation of ExpenseRepository."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from luppa.db.models import Category as CategoryModel
from luppa.db.models import Expense as ExpenseModel
from luppa.db.models import Merchant as MerchantModel
from luppa.domain.entities.expense import ExpenseEntity
from luppa.domain.repositories.expense_repository import ExpenseFilters, ExpenseRepository
from luppa.infrastructure.persistence.mappers.expense_mapper import ExpenseMapper


class ExpenseRepositoryImpl(ExpenseRepository):
    """SQLAlchemy implementation of ExpenseRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.mapper = ExpenseMapper()

    async def create(self, expense: ExpenseEntity) -> ExpenseEntity:
        """Create a new expense."""
        model = self.mapper.to_model(expense)
        self.session.add(model)
        await self.session.flush()
        return self.mapper.to_domain(model)

    async def find_by_id(self, expense_id: UUID) -> Optional[ExpenseEntity]:
        """Find expense by ID."""
        stmt = select(ExpenseModel).where(ExpenseModel.id == expense_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.mapper.to_domain(model) if model else None

    async def find_by_id_with_relations(self, expense_id: UUID) -> Optional[dict]:
        """Find expense by ID with all related data loaded."""
        stmt = (
            select(ExpenseModel)
            .options(
                selectinload(ExpenseModel.merchant),
                selectinload(ExpenseModel.category).selectinload(CategoryModel.parent),
                selectinload(ExpenseModel.payment_method),
            )
            .where(ExpenseModel.id == expense_id)
        )
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if not model:
            return None

        return {
            "expense": model,
            "category": model.category,
            "merchant": model.merchant,
            "payment_method": model.payment_method,
        }

    async def find_by_user(
        self,
        user_id: UUID,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ExpenseEntity]:
        """Find expenses by user."""
        stmt = (
            select(ExpenseModel)
            .where(ExpenseModel.user_id == user_id)
            .order_by(ExpenseModel.spent_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        models = result.scalars().all()

        return [self.mapper.to_domain(model) for model in models]

    async def find_with_filters(
        self,
        filters: ExpenseFilters,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "spent_at",
        sort_order: str = "desc",
    ) -> tuple[list[dict], int]:
        """Find expenses with filters and return with relations."""
        # Build base query
        stmt = (
            select(ExpenseModel)
            .options(
                selectinload(ExpenseModel.merchant),
                selectinload(ExpenseModel.category),
                selectinload(ExpenseModel.payment_method),
            )
            .where(ExpenseModel.user_id == filters.user_id)
        )

        # Apply filters
        conditions = []

        if filters.start_date:
            conditions.append(
                ExpenseModel.spent_at >= datetime.combine(filters.start_date, datetime.min.time())
            )

        if filters.end_date:
            conditions.append(
                ExpenseModel.spent_at <= datetime.combine(filters.end_date, datetime.max.time())
            )

        if filters.merchant_ids:
            conditions.append(ExpenseModel.merchant_id.in_(filters.merchant_ids))

        if filters.category_ids:
            conditions.append(ExpenseModel.category_id.in_(filters.category_ids))

        if filters.currency:
            conditions.append(ExpenseModel.currency == filters.currency.upper())

        if filters.min_amount is not None:
            conditions.append(func.abs(ExpenseModel.amount) >= filters.min_amount)

        if filters.max_amount is not None:
            conditions.append(func.abs(ExpenseModel.amount) <= filters.max_amount)

        if filters.needs_review is not None:
            conditions.append(ExpenseModel.needs_review == filters.needs_review)

        if filters.search:
            search_term = f"%{filters.search}%"
            conditions.append(
                or_(
                    ExpenseModel.title.ilike(search_term),
                    ExpenseModel.notes.ilike(search_term),
                )
            )

        if conditions:
            stmt = stmt.where(and_(*conditions))

        # Apply sorting
        if sort_by == "amount":
            order_col = ExpenseModel.amount
        elif sort_by == "created_at":
            order_col = ExpenseModel.created_at
        else:
            order_col = ExpenseModel.spent_at

        if sort_order == "asc":
            stmt = stmt.order_by(order_col.asc())
        else:
            stmt = stmt.order_by(order_col.desc())

        # Count total (before pagination)
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.session.execute(count_stmt)
        total = total_result.scalar_one()

        # Apply pagination
        stmt = stmt.limit(limit).offset(offset)

        # Execute
        result = await self.session.execute(stmt)
        models = result.scalars().all()

        # Convert to dicts with relations
        expenses_with_relations = [
            {
                "expense": model,
                "category": model.category,
                "merchant": model.merchant,
                "payment_method": model.payment_method,
            }
            for model in models
        ]

        return expenses_with_relations, total

    async def find_by_user_and_date_range(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
    ) -> list[ExpenseEntity]:
        """Find expenses by user and date range."""
        stmt = (
            select(ExpenseModel)
            .where(
                ExpenseModel.user_id == user_id,
                ExpenseModel.spent_at >= datetime.combine(start_date, datetime.min.time()),
                ExpenseModel.spent_at <= datetime.combine(end_date, datetime.max.time()),
            )
            .order_by(ExpenseModel.spent_at.desc())
        )
        result = await self.session.execute(stmt)
        models = result.scalars().all()

        return [self.mapper.to_domain(model) for model in models]

    async def get_stats_for_period(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
    ) -> dict:
        """Get statistics for a period."""
        # Basic stats
        stats_stmt = select(
            func.count(ExpenseModel.id).label("total_count"),
            func.sum(func.abs(ExpenseModel.amount)).label("total_amount"),
            func.avg(func.abs(ExpenseModel.amount)).label("avg_amount"),
        ).where(
            ExpenseModel.user_id == user_id,
            ExpenseModel.spent_at >= datetime.combine(start_date, datetime.min.time()),
            ExpenseModel.spent_at <= datetime.combine(end_date, datetime.max.time()),
        )
        stats_result = await self.session.execute(stats_stmt)
        stats_row = stats_result.one()

        # Top categories
        top_categories_stmt = (
            select(
                CategoryModel.name,
                CategoryModel.icon,
                func.count(ExpenseModel.id).label("count"),
                func.sum(func.abs(ExpenseModel.amount)).label("total"),
            )
            .select_from(ExpenseModel)
            .join(CategoryModel, ExpenseModel.category_id == CategoryModel.id)
            .where(
                ExpenseModel.user_id == user_id,
                ExpenseModel.spent_at >= datetime.combine(start_date, datetime.min.time()),
                ExpenseModel.spent_at <= datetime.combine(end_date, datetime.max.time()),
            )
            .group_by(CategoryModel.name, CategoryModel.icon)
            .order_by(func.sum(func.abs(ExpenseModel.amount)).desc())
            .limit(5)
        )
        top_categories_result = await self.session.execute(top_categories_stmt)
        top_categories = [
            {
                "category": row.name,
                "icon": row.icon,
                "count": row.count,
                "total": float(row.total) if row.total else 0.0,
            }
            for row in top_categories_result
        ]

        # Top merchants
        top_merchants_stmt = (
            select(
                MerchantModel.display_name,
                func.count(ExpenseModel.id).label("count"),
                func.sum(func.abs(ExpenseModel.amount)).label("total"),
            )
            .select_from(ExpenseModel)
            .join(MerchantModel, ExpenseModel.merchant_id == MerchantModel.id)
            .where(
                ExpenseModel.user_id == user_id,
                ExpenseModel.spent_at >= datetime.combine(start_date, datetime.min.time()),
                ExpenseModel.spent_at <= datetime.combine(end_date, datetime.max.time()),
            )
            .group_by(MerchantModel.display_name)
            .order_by(func.sum(func.abs(ExpenseModel.amount)).desc())
            .limit(5)
        )
        top_merchants_result = await self.session.execute(top_merchants_stmt)
        top_merchants = [
            {
                "merchant": row.display_name,
                "count": row.count,
                "total": float(row.total) if row.total else 0.0,
            }
            for row in top_merchants_result
        ]

        # Daily breakdown
        daily_stmt = (
            select(
                func.date(ExpenseModel.spent_at).label("date"),
                func.count(ExpenseModel.id).label("count"),
                func.sum(func.abs(ExpenseModel.amount)).label("total"),
            )
            .where(
                ExpenseModel.user_id == user_id,
                ExpenseModel.spent_at >= datetime.combine(start_date, datetime.min.time()),
                ExpenseModel.spent_at <= datetime.combine(end_date, datetime.max.time()),
            )
            .group_by(func.date(ExpenseModel.spent_at))
            .order_by(func.date(ExpenseModel.spent_at).desc())
        )
        daily_result = await self.session.execute(daily_stmt)
        daily_breakdown = [
            {
                "date": str(row.date),
                "count": row.count,
                "total": float(row.total) if row.total else 0.0,
            }
            for row in daily_result
        ]

        return {
            "total_expenses": stats_row.total_count,
            "total_amount": float(stats_row.total_amount) if stats_row.total_amount else 0.0,
            "average_expense": float(stats_row.avg_amount) if stats_row.avg_amount else 0.0,
            "top_categories": top_categories,
            "top_merchants": top_merchants,
            "daily_breakdown": daily_breakdown,
        }

    async def update(self, expense: ExpenseEntity) -> ExpenseEntity:
        """Update an expense."""
        stmt = select(ExpenseModel).where(ExpenseModel.id == expense.id)
        result = await self.session.execute(stmt)
        model = result.scalar_one()

        self.mapper.update_model_from_entity(model, expense)
        await self.session.flush()

        return self.mapper.to_domain(model)

    async def delete(self, expense_id: UUID) -> bool:
        """Delete an expense."""
        stmt = select(ExpenseModel).where(ExpenseModel.id == expense_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            await self.session.delete(model)
            await self.session.flush()
            return True

        return False

    async def count_by_user(self, user_id: UUID) -> int:
        """Count expenses for a user."""
        stmt = select(func.count(ExpenseModel.id)).where(ExpenseModel.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def count_with_filters(self, filters: ExpenseFilters) -> int:
        """Count expenses matching filters."""
        stmt = select(func.count(ExpenseModel.id)).where(ExpenseModel.user_id == filters.user_id)

        # Apply same filters as find_with_filters
        conditions = []

        if filters.start_date:
            conditions.append(
                ExpenseModel.spent_at >= datetime.combine(filters.start_date, datetime.min.time())
            )

        if filters.end_date:
            conditions.append(
                ExpenseModel.spent_at <= datetime.combine(filters.end_date, datetime.max.time())
            )

        if filters.merchant_ids:
            conditions.append(ExpenseModel.merchant_id.in_(filters.merchant_ids))

        if filters.category_ids:
            conditions.append(ExpenseModel.category_id.in_(filters.category_ids))

        if filters.currency:
            conditions.append(ExpenseModel.currency == filters.currency.upper())

        if filters.min_amount is not None:
            conditions.append(func.abs(ExpenseModel.amount) >= filters.min_amount)

        if filters.max_amount is not None:
            conditions.append(func.abs(ExpenseModel.amount) <= filters.max_amount)

        if filters.needs_review is not None:
            conditions.append(ExpenseModel.needs_review == filters.needs_review)

        if filters.search:
            search_term = f"%{filters.search}%"
            conditions.append(
                or_(
                    ExpenseModel.title.ilike(search_term),
                    ExpenseModel.notes.ilike(search_term),
                )
            )

        if conditions:
            stmt = stmt.where(and_(*conditions))

        result = await self.session.execute(stmt)
        return result.scalar_one()
