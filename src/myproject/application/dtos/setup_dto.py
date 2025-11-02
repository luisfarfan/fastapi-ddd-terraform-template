"""Setup DTOs for Application Layer."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class CategoryMinimalDTO:
    """Minimal category for setup."""

    id: UUID
    name: str
    icon: str | None
    color: str | None
    parent_id: UUID | None
    is_global: bool
    children: list["CategoryMinimalDTO"]


@dataclass
class MerchantMinimalDTO:
    """Minimal merchant for setup."""

    id: UUID
    display_name: str
    normalized_name: str
    expense_count: int


@dataclass
class SetupDataDTO:
    """Setup data output."""

    categories: list[CategoryMinimalDTO]
    merchants: list[MerchantMinimalDTO]
    user_config: dict
    server_time: datetime
