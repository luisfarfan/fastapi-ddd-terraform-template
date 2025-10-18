"""Item schemas."""

from pydantic import BaseModel, ConfigDict, Field


class ItemBase(BaseModel):
    """Base item schema."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Item name")
    description: str | None = Field(None, max_length=500, description="Item description")
    price: float = Field(..., gt=0, description="Item price")
    is_available: bool = Field(True, description="Item availability")


class ItemCreate(ItemBase):
    """Schema for creating an item."""
    
    pass


class ItemUpdate(BaseModel):
    """Schema for updating an item."""
    
    name: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)
    price: float | None = Field(None, gt=0)
    is_available: bool | None = None


class Item(ItemBase):
    """Complete item schema with ID."""
    
    id: int = Field(..., description="Item ID")
    
    model_config = ConfigDict(from_attributes=True)

