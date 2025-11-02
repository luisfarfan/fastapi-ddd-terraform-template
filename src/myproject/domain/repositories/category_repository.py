"""Category Repository Interface (Abstract)."""

from abc import ABC, abstractmethod
from uuid import UUID

from myproject.domain.entities.category import CategoryEntity


class CategoryRepository(ABC):
    """Abstract repository for Category entity."""

    @abstractmethod
    async def create(self, category: CategoryEntity) -> CategoryEntity:
        """Create a new category."""
        pass

    @abstractmethod
    async def find_by_id(self, category_id: UUID) -> CategoryEntity | None:
        """Find category by ID."""
        pass

    @abstractmethod
    async def find_by_name(
        self,
        name: str,
        user_id: UUID | None = None,
        parent_id: UUID | None = None,
    ) -> CategoryEntity | None:
        """Find category by name.

        Args:
            name: Category name.
            user_id: User ID (None for global categories).
            parent_id: Parent category ID.

        Returns:
            Category entity or None if not found.
        """
        pass

    @abstractmethod
    async def find_all_for_user(
        self,
        user_id: UUID,
        include_global: bool = True,
    ) -> list[CategoryEntity]:
        """Find all categories available to user.

        Args:
            user_id: User ID.
            include_global: Include global categories.

        Returns:
            List of category entities.
        """
        pass

    @abstractmethod
    async def find_root_categories(
        self,
        user_id: UUID | None = None,
    ) -> list[CategoryEntity]:
        """Find root categories (without parent).

        Args:
            user_id: User ID (None for global only).

        Returns:
            List of root categories.
        """
        pass

    @abstractmethod
    async def exists(
        self,
        name: str,
        user_id: UUID | None = None,
        parent_id: UUID | None = None,
    ) -> bool:
        """Check if category exists."""
        pass
