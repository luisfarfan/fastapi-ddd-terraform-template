"""Schemas for updating expenses."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class UpdateExpenseRequest(BaseModel):
    """Request schema for updating an expense."""

    amount: Decimal | None = Field(None, description="New amount")
    currency: str | None = Field(None, description="New currency (PEN, USD, etc)")
    title: str | None = Field(None, max_length=255, description="New title")
    notes: str | None = Field(None, description="New notes")
    spent_at: datetime | None = Field(None, description="New spent date")
    category_id: UUID | None = Field(None, description="New category ID")
    merchant_id: UUID | None = Field(None, description="New merchant ID")
    payment_method_id: UUID | None = Field(None, description="New payment method ID")
    needs_review: bool | None = Field(None, description="Mark for review")

    class Config:
        json_schema_extra = {
            "example": {
                "amount": -75.50,
                "title": "Almuerzo actualizado",
                "category_id": "uuid-here",
                "notes": "Comida con postres",
            }
        }
