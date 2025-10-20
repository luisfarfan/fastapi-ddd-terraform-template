"""Setup schemas for mobile app initialization."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class CategoryMinimal(BaseModel):
    """Minimal category info for setup."""

    id: UUID
    name: str
    icon: str | None = None
    color: str | None = None
    parent_id: UUID | None = None
    is_global: bool  # True if user_id is NULL
    children: list["CategoryMinimal"] = []

    class Config:
        from_attributes = True


class MerchantMinimal(BaseModel):
    """Minimal merchant info for setup."""

    id: UUID
    display_name: str
    normalized_name: str
    expense_count: int = 0  # For sorting by frequency
    created_at: datetime

    class Config:
        from_attributes = True


class SetupResponse(BaseModel):
    """Setup response with categories and merchants.

    This endpoint should be called:
    - On app login
    - When cache expires (24h)
    - When pull-to-refresh
    - When server returns "cache_invalidated" flag
    """

    categories: list[CategoryMinimal] = Field(
        ...,
        description="Hierarchical category tree (lightweight)",
    )
    merchants: list[MerchantMinimal] = Field(
        ...,
        description="All user merchants ordered by frequency",
    )
    user_config: dict[str, Any] = Field(
        ...,
        description="User configuration and basic stats",
    )
    server_time: datetime = Field(
        ...,
        description="Server timestamp for cache validation",
    )


class SetupMetadata(BaseModel):
    """Metadata returned with operations that might invalidate setup cache."""

    category_created: bool = False
    merchant_created: bool = False
    cache_invalidated: bool = False  # True if app should refresh /setup
    new_category_id: UUID | None = None
    new_merchant_id: UUID | None = None
