"""Merchant Repository Interface (Abstract)."""

from abc import ABC, abstractmethod
from uuid import UUID

from myproject.domain.entities.merchant import MerchantEntity


class MerchantRepository(ABC):
    """Abstract repository for Merchant entity."""

    @abstractmethod
    async def create(self, merchant: MerchantEntity) -> MerchantEntity:
        """Create a new merchant."""
        pass

    @abstractmethod
    async def find_by_id(self, merchant_id: UUID) -> MerchantEntity | None:
        """Find merchant by ID."""
        pass

    @abstractmethod
    async def find_by_normalized_name(
        self,
        user_id: UUID,
        normalized_name: str,
    ) -> MerchantEntity | None:
        """Find merchant by normalized name.

        Args:
            user_id: User ID.
            normalized_name: Normalized merchant name.

        Returns:
            Merchant entity or None if not found.
        """
        pass

    @abstractmethod
    async def find_by_user(
        self,
        user_id: UUID,
        limit: int | None = None,
    ) -> list[MerchantEntity]:
        """Find all merchants for a user.

        Args:
            user_id: User ID.
            limit: Maximum number of results (None for all).

        Returns:
            List of merchant entities.
        """
        pass

    @abstractmethod
    async def exists(
        self,
        user_id: UUID,
        normalized_name: str,
    ) -> bool:
        """Check if merchant exists."""
        pass
