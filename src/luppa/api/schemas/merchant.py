"""Merchant schemas for API requests and responses."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class MerchantBase(BaseModel):
    """Base merchant schema."""

    display_name: str = Field(..., description="Merchant display name")
    normalized_name: str = Field(..., description="Normalized merchant name for matching")


class MerchantCreate(MerchantBase):
    """Schema for creating a new merchant."""

    pass


class MerchantInfo(BaseModel):
    """Simplified merchant info for nested responses."""

    id: UUID
    display_name: str
    normalized_name: str

    class Config:
        from_attributes = True


class MerchantWithStats(BaseModel):
    """Merchant with usage statistics."""

    id: UUID
    display_name: str
    normalized_name: str
    expense_count: int = 0  # Number of expenses at this merchant
    total_amount: float = 0.0  # Total amount spent at this merchant
    last_expense_date: datetime | None = None  # Last time user spent here
    avg_amount: float = 0.0  # Average amount per expense
    top_category: str | None = None  # Most common category for this merchant
    created_at: datetime

    class Config:
        from_attributes = True


class MerchantListResponse(BaseModel):
    """Response for listing merchants."""

    merchants: list[MerchantWithStats]
    total: int
    top_merchants: list[MerchantWithStats] = []  # Top 10 by expense count


class MerchantDetailResponse(BaseModel):
    """Detailed merchant information."""

    id: UUID
    display_name: str
    normalized_name: str
    expense_count: int
    total_amount: float
    avg_amount: float
    last_expense_date: datetime | None
    first_expense_date: datetime | None
    top_categories: list[dict[str, Any]] = []  # Categories with counts
    monthly_spending: list[dict[str, Any]] = []  # Spending by month
    created_at: datetime

    class Config:
        from_attributes = True
