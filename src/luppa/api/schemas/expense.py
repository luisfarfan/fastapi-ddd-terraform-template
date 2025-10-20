"""Expense schemas."""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from luppa.api.schemas.setup import SetupMetadata


class ExpenseFromText(BaseModel):
    """Schema for creating expense from natural language text."""

    text: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        description="Natural language text describing the expense",
        examples=["Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles"],
    )


class MerchantInfo(BaseModel):
    """Merchant information."""

    id: uuid.UUID | None = None
    display_name: str
    normalized_name: str

    model_config = ConfigDict(from_attributes=True)


class CategoryInfo(BaseModel):
    """Category information."""

    id: uuid.UUID | None = None
    name: str
    parent_name: str | None = None
    full_path: str
    icon: str | None = None

    model_config = ConfigDict(from_attributes=True)


class ExpenseResponse(BaseModel):
    """Expense response schema."""

    id: uuid.UUID
    amount: Decimal
    currency: str
    spent_at: datetime
    title: str | None
    notes: str | None

    # Related entities
    merchant: MerchantInfo | None = None
    category: CategoryInfo | None = None

    # AI/NLP data
    raw_text: str | None
    nlp_confidence: Decimal | None
    needs_review: bool

    # Metadata
    source: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ExpenseCreateResponse(BaseModel):
    """Response when creating an expense (includes cache invalidation info)."""

    expense: ExpenseResponse
    setup_metadata: SetupMetadata = Field(
        ...,
        description="Info about cache invalidation (if categories/merchants were created)",
    )

    model_config = ConfigDict(from_attributes=True)


class GPTExtractionResponse(BaseModel):
    """Response from ChatGPT extraction."""

    description: str
    amount: float
    currency: str
    merchant: dict[str, str] | None
    category: str
    payment_method: str | None
    date: str | None
    notes: str | None
    confidence: float
    tags: list[str]

    # Metadata
    raw_text: str
    gpt_model: str
    gpt_response: str


# ============= SCHEMAS FOR MOBILE APP =============


class PaymentMethodInfo(BaseModel):
    """Payment method information."""

    id: uuid.UUID
    name: str
    type: str

    model_config = ConfigDict(from_attributes=True)


class ExpenseDetailResponse(BaseModel):
    """Detailed expense response for mobile app."""

    id: uuid.UUID
    amount: Decimal
    currency: str
    spent_at: datetime
    title: str | None
    notes: str | None
    photo_url: str | None

    # Related entities (full details)
    merchant: MerchantInfo | None = None
    category: CategoryInfo | None = None
    payment_method: PaymentMethodInfo | None = None

    # Location
    geo_lat: Decimal | None = None
    geo_lng: Decimal | None = None

    # AI/NLP data
    raw_text: str | None = None
    nlp_confidence: Decimal | None = None
    needs_review: bool = False

    # Metadata
    source: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ExpenseListItem(BaseModel):
    """Simplified expense for list view in mobile app."""

    id: uuid.UUID
    amount: Decimal
    currency: str
    spent_at: datetime
    title: str | None

    # Merchant info (simplified)
    merchant_name: str | None = None
    merchant_id: uuid.UUID | None = None

    # Category info (simplified)
    category_name: str | None = None
    category_icon: str | None = None
    category_id: uuid.UUID | None = None

    # Quick flags
    needs_review: bool = False
    has_photo: bool = False

    model_config = ConfigDict(from_attributes=True)


class ExpenseFilters(BaseModel):
    """Filters for expense listing."""

    start_date: date | None = None
    end_date: date | None = None
    merchant_id: uuid.UUID | None = None
    category_id: uuid.UUID | None = None
    currency: str | None = None
    min_amount: Decimal | None = None
    max_amount: Decimal | None = None
    needs_review: bool | None = None
    search: str | None = Field(None, max_length=100)


class ExpenseListResponse(BaseModel):
    """Paginated expense list response."""

    expenses: list[ExpenseListItem]
    total: int
    page: int
    page_size: int
    total_pages: int

    # Summary for this page
    total_amount: Decimal = Decimal("0.00")
    currency_breakdown: dict[str, Decimal] = {}


class ExpenseStats(BaseModel):
    """Expense statistics for dashboard."""

    # Period stats
    total_spent: Decimal
    total_income: Decimal
    net: Decimal
    total_transactions: int

    # By currency
    by_currency: dict[str, Decimal]

    # Top categories
    top_categories: list[dict[str, Any]]

    # Top merchants
    top_merchants: list[dict[str, Any]]

    # Daily breakdown
    daily_breakdown: list[dict[str, Any]]

    # Flags
    pending_review: int
