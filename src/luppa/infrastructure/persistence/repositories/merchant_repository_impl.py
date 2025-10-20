"""SQLAlchemy implementation of MerchantRepository."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from luppa.db.models import Merchant as MerchantModel
from luppa.domain.entities.merchant import MerchantEntity
from luppa.domain.repositories.merchant_repository import MerchantRepository
from luppa.infrastructure.persistence.mappers.merchant_mapper import MerchantMapper


class MerchantRepositoryImpl(MerchantRepository):
    """SQLAlchemy implementation of MerchantRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize with database session."""
        self.session = session
        self.mapper = MerchantMapper()

    async def create(self, merchant: MerchantEntity) -> MerchantEntity:
        """Create a new merchant."""
        model = self.mapper.to_model(merchant)
        self.session.add(model)
        await self.session.flush()
        return self.mapper.to_domain(model)

    async def find_by_id(self, merchant_id: UUID) -> Optional[MerchantEntity]:
        """Find merchant by ID."""
        stmt = select(MerchantModel).where(MerchantModel.id == merchant_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.mapper.to_domain(model) if model else None

    async def find_by_normalized_name(
        self,
        user_id: UUID,
        normalized_name: str,
    ) -> Optional[MerchantEntity]:
        """Find merchant by normalized name."""
        stmt = select(MerchantModel).where(
            MerchantModel.user_id == user_id,
            MerchantModel.normalized_name == normalized_name,
        )
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()

        return self.mapper.to_domain(model) if model else None

    async def find_by_user(
        self,
        user_id: UUID,
        limit: Optional[int] = None,
    ) -> list[MerchantEntity]:
        """Find all merchants for a user."""
        stmt = (
            select(MerchantModel)
            .where(MerchantModel.user_id == user_id)
            .order_by(MerchantModel.display_name)
        )

        if limit:
            stmt = stmt.limit(limit)

        result = await self.session.execute(stmt)
        models = result.scalars().all()

        return [self.mapper.to_domain(model) for model in models]

    async def exists(
        self,
        user_id: UUID,
        normalized_name: str,
    ) -> bool:
        """Check if merchant exists."""
        merchant = await self.find_by_normalized_name(user_id, normalized_name)
        return merchant is not None
