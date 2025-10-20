"""Category schemas for API requests and responses."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    """Base category schema."""

    name: str = Field(..., description="Category name")
    kind: str = Field(default="expense", description="Category kind (expense/income)")
    color: str | None = Field(None, description="Category color in hex (#RRGGBB)")
    icon: str | None = Field(None, description="Category icon (emoji or icon name)")


class CategoryCreate(CategoryBase):
    """Schema for creating a new category."""

    parent_id: UUID | None = Field(None, description="Parent category ID for hierarchical categories")


class CategoryInfo(BaseModel):
    """Simplified category info for nested responses."""

    id: UUID
    name: str
    icon: str | None = None
    color: str | None = None

    class Config:
        from_attributes = True


class CategoryWithStats(BaseModel):
    """Category with usage statistics."""

    id: UUID
    name: str
    icon: str | None = None
    color: str | None = None
    kind: str
    parent_id: UUID | None = None
    parent_name: str | None = None
    full_path: str  # e.g., "Salud > Veterinaria"
    is_global: bool  # True if user_id is NULL
    expense_count: int = 0  # Number of expenses in this category
    total_amount: float = 0.0  # Total amount spent in this category
    children: list["CategoryWithStats"] = []  # Subcategories
    created_at: datetime

    class Config:
        from_attributes = True


class CategoryListResponse(BaseModel):
    """Response for listing categories."""

    categories: list[CategoryWithStats]
    total: int
    has_personal_categories: bool  # True if user has created custom categories


class CategoryTreeNode(BaseModel):
    """Category tree node for hierarchical view."""

    id: UUID
    name: str
    icon: str | None = None
    color: str | None = None
    kind: str
    is_global: bool
    expense_count: int = 0
    total_amount: float = 0.0
    children: list["CategoryTreeNode"] = []

    class Config:
        from_attributes = True


class CategoryTreeResponse(BaseModel):
    """Response for category tree."""

    tree: list[CategoryTreeNode]
    total_categories: int
    total_levels: int  # Maximum depth of the tree

