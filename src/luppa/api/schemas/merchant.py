"""Merchant schemas."""

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class MerchantBase(BaseModel):
    """Base merchant schema."""

    display_name: str = Field(..., min_length=1, max_length=255, description="Merchant display name")
    normalized_name: str = Field(..., min_length=1, max_length=255, description="Normalized name for matching")


class MerchantCreate(MerchantBase):
    """Schema for creating a merchant."""

    pass


class MerchantUpdate(BaseModel):
    """Schema for updating a merchant."""

    display_name: str | None = Field(None, min_length=1, max_length=255)
    normalized_name: str | None = Field(None, min_length=1, max_length=255)


class Merchant(MerchantBase):
    """Merchant schema."""

    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MerchantStats(BaseModel):
    """Merchant statistics."""

    total_expenses: int = Field(..., description="Total number of expenses")
    total_spent: Decimal = Field(..., description="Total amount spent (negative)")
    avg_expense: Decimal = Field(..., description="Average expense amount")
    last_expense_date: datetime | None = Field(None, description="Date of last expense")
    first_expense_date: datetime | None = Field(None, description="Date of first expense")


class MerchantDetail(Merchant):
    """Merchant with detailed statistics."""

    stats: MerchantStats

    model_config = ConfigDict(from_attributes=True)


class MerchantList(BaseModel):
    """List of merchants with pagination."""

    merchants: list[MerchantDetail]
    total: int
    page: int
    page_size: int
    has_more: bool

