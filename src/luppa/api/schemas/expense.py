"""Expense schemas."""

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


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

