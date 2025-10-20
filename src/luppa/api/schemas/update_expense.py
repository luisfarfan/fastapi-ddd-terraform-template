"""Schemas for updating expenses."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class UpdateExpenseRequest(BaseModel):
    """Request schema for updating an expense."""

    amount: Optional[Decimal] = Field(None, description="New amount")
    currency: Optional[str] = Field(None, description="New currency (PEN, USD, etc)")
    title: Optional[str] = Field(None, max_length=255, description="New title")
    notes: Optional[str] = Field(None, description="New notes")
    spent_at: Optional[datetime] = Field(None, description="New spent date")
    category_id: Optional[UUID] = Field(None, description="New category ID")
    merchant_id: Optional[UUID] = Field(None, description="New merchant ID")
    payment_method_id: Optional[UUID] = Field(None, description="New payment method ID")
    needs_review: Optional[bool] = Field(None, description="Mark for review")

    class Config:
        json_schema_extra = {
            "example": {
                "amount": -75.50,
                "title": "Almuerzo actualizado",
                "category_id": "uuid-here",
                "notes": "Comida con postres",
            }
        }
