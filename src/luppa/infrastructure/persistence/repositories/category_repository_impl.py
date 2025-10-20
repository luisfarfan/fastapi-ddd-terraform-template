"""SQLAlchemy implementation of CategoryRepository."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from luppa.db.models import Category as CategoryModel
from luppa.domain.entities.category import CategoryEntity
from luppa.domain.repositories.category_repository import CategoryRepository
from luppa.infrastructure.persistence.mappers.category_mapper import CategoryMapper


class CategoryRepositoryImpl(CategoryRepository):
    """SQLAlchemy implementation of CategoryRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.mapper = CategoryMapper()

    async def create(self, category: CategoryEntity) -> CategoryEntity:
        """Create a new category."""
        model = self.mapper.to_model(category)
        self.session.add(model)
        await self.session.flush()
        return self.mapper.to_domain(model)

    async def find_by_id(self, category_id: UUID) -> Optional[CategoryEntity]:
        """Find category by ID."""
        stmt = select(CategoryModel).where(CategoryModel.id == category_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.mapper.to_domain(model) if model else None

    async def find_by_name(
        self,
        name: str,
        user_id: Optional[UUID] = None,
        parent_id: Optional[UUID] = None,
    ) -> Optional[CategoryEntity]:
        """Find category by name."""
        stmt = select(CategoryModel).where(CategoryModel.name == name)

        if user_id is None:
            stmt = stmt.where(CategoryModel.user_id.is_(None))
        else:
            stmt = stmt.where(CategoryModel.user_id == user_id)

        if parent_id is None:
            stmt = stmt.where(CategoryModel.parent_id.is_(None))
        else:
            stmt = stmt.where(CategoryModel.parent_id == parent_id)

        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.mapper.to_domain(model) if model else None

    async def find_all_for_user(
        self,
        user_id: UUID,
        include_global: bool = True,
    ) -> list[CategoryEntity]:
        """Find all categories available to user."""
        if include_global:
            stmt = select(CategoryModel).where(
                (CategoryModel.user_id.is_(None)) | (CategoryModel.user_id == user_id)
            )
        else:
            stmt = select(CategoryModel).where(CategoryModel.user_id == user_id)

        stmt = stmt.order_by(CategoryModel.name)
        result = await self.session.execute(stmt)
        models = result.scalars().all()

        return [self.mapper.to_domain(model) for model in models]

    async def find_root_categories(
        self,
        user_id: Optional[UUID] = None,
    ) -> list[CategoryEntity]:
        """Find root categories (without parent)."""
        stmt = select(CategoryModel).where(CategoryModel.parent_id.is_(None))

        if user_id is None:
            stmt = stmt.where(CategoryModel.user_id.is_(None))
        else:
            stmt = stmt.where(
                (CategoryModel.user_id.is_(None)) | (CategoryModel.user_id == user_id)
            )

        stmt = stmt.order_by(CategoryModel.name)
        result = await self.session.execute(stmt)
        models = result.scalars().all()

        return [self.mapper.to_domain(model) for model in models]

    async def exists(
        self,
        name: str,
        user_id: Optional[UUID] = None,
        parent_id: Optional[UUID] = None,
    ) -> bool:
        """Check if category exists."""
        category = await self.find_by_name(name, user_id, parent_id)
        return category is not None
