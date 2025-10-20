"""Category Domain Entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class CategoryEntity:
    """Category domain entity."""

    # Identity
    id: Optional[UUID] = None
    user_id: Optional[UUID] = None  # None = global category
    parent_id: Optional[UUID] = None

    # Core data
    name: str = ""
    kind: str = "expense"  # expense or income
    color: Optional[str] = None
    icon: Optional[str] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        """Generate ID if not provided."""
        if self.id is None:
            self.id = uuid4()

    def validate(self) -> None:
        """Validate business rules."""
        if not self.name or len(self.name.strip()) == 0:
            raise ValueError("Category name is required")

        if len(self.name) > 100:
            raise ValueError("Category name is too long (max 100 characters)")

        if self.kind not in ["expense", "income"]:
            raise ValueError(f"Invalid kind: {self.kind}")

    def is_global(self) -> bool:
        """Check if this is a global category."""
        return self.user_id is None

    def is_personal(self) -> bool:
        """Check if this is a personal category."""
        return self.user_id is not None

    def is_root(self) -> bool:
        """Check if this is a root category (no parent)."""
        return self.parent_id is None

    def is_subcategory(self) -> bool:
        """Check if this is a subcategory."""
        return self.parent_id is not None
