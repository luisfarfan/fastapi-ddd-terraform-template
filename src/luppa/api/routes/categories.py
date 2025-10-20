"""Category routes for listing and managing categories."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from luppa.api.deps import CurrentUser
from luppa.api.schemas.category import (
    CategoryListResponse,
    CategoryTreeNode,
    CategoryTreeResponse,
    CategoryWithStats,
)
from luppa.db import get_db
from luppa.db.models import Category, Expense

router = APIRouter(prefix="/categories", tags=["categories"])


async def build_category_tree(
    categories: list[Category],
    expense_counts: dict[UUID, int],
    expense_totals: dict[UUID, float],
) -> list[CategoryTreeNode]:
    """Build hierarchical category tree.

    Args:
        categories: List of categories.
        expense_counts: Dictionary of category_id -> expense count.
        expense_totals: Dictionary of category_id -> total amount.

    Returns:
        List of root category nodes.
    """
    # Create nodes
    nodes: dict[UUID, CategoryTreeNode] = {}
    for cat in categories:
        nodes[cat.id] = CategoryTreeNode(
            id=cat.id,
            name=cat.name,
            icon=cat.icon,
            color=cat.color,
            kind=cat.kind,
            is_global=cat.user_id is None,
            expense_count=expense_counts.get(cat.id, 0),
            total_amount=expense_totals.get(cat.id, 0.0),
            children=[],
        )

    # Build tree
    roots: list[CategoryTreeNode] = []
    for cat in categories:
        node = nodes[cat.id]
        if cat.parent_id and cat.parent_id in nodes:
            nodes[cat.parent_id].children.append(node)
        else:
            roots.append(node)

    return roots


def calculate_tree_depth(nodes: list[CategoryTreeNode], current_depth: int = 1) -> int:
    """Calculate maximum depth of category tree.

    Args:
        nodes: List of tree nodes.
        current_depth: Current depth level.

    Returns:
        Maximum depth.
    """
    if not nodes:
        return current_depth - 1

    max_depth = current_depth
    for node in nodes:
        if node.children:
            child_depth = calculate_tree_depth(node.children, current_depth + 1)
            max_depth = max(max_depth, child_depth)

    return max_depth


@router.get("", response_model=CategoryListResponse)
async def list_categories(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
    include_empty: bool = False,
) -> CategoryListResponse:
    """List all categories available to the user.

    Includes:
    - Global categories (user_id = NULL)
    - User's personal categories (user_id = current_user.id)

    Args:
        db: Database session.
        current_user: Current authenticated user.
        include_empty: Include categories with no expenses.

    Returns:
        List of categories with statistics.
    """
    # Get categories (global + user's personal)
    stmt = (
        select(Category)
        .where(
            (Category.user_id.is_(None)) | (Category.user_id == current_user.id)
        )
        .order_by(
            Category.parent_id.is_(None).desc(),  # Parents first
            Category.name,
        )
    )
    result = await db.execute(stmt)
    categories = result.scalars().all()

    # Get expense counts per category
    expense_counts_stmt = (
        select(
            Expense.category_id,
            func.count(Expense.id).label("count"),
            func.sum(func.abs(Expense.amount)).label("total"),
        )
        .where(Expense.user_id == current_user.id)
        .group_by(Expense.category_id)
    )
    expense_counts_result = await db.execute(expense_counts_stmt)
    expense_stats = {
        row.category_id: (row.count, float(row.total))
        for row in expense_counts_result
    }

    # Build parent name lookup
    parent_names = {cat.id: cat.name for cat in categories if cat.parent_id is None}

    # Build response
    categories_with_stats = []
    for cat in categories:
        expense_count, total_amount = expense_stats.get(cat.id, (0, 0.0))

        if not include_empty and expense_count == 0:
            continue

        # Build full path
        if cat.parent_id and cat.parent_id in parent_names:
            full_path = f"{parent_names[cat.parent_id]} > {cat.name}"
            parent_name = parent_names[cat.parent_id]
        else:
            full_path = cat.name
            parent_name = None

        categories_with_stats.append(
            CategoryWithStats(
                id=cat.id,
                name=cat.name,
                icon=cat.icon,
                color=cat.color,
                kind=cat.kind,
                parent_id=cat.parent_id,
                parent_name=parent_name,
                full_path=full_path,
                is_global=cat.user_id is None,
                expense_count=expense_count,
                total_amount=total_amount,
                children=[],
                created_at=cat.created_at,
            )
        )

    # Check if user has personal categories
    has_personal = any(cat.user_id == current_user.id for cat in categories)

    return CategoryListResponse(
        categories=categories_with_stats,
        total=len(categories_with_stats),
        has_personal_categories=has_personal,
    )


@router.get("/tree", response_model=CategoryTreeResponse)
async def get_category_tree(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> CategoryTreeResponse:
    """Get categories as a hierarchical tree.

    Args:
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Hierarchical category tree.
    """
    # Get categories
    stmt = (
        select(Category)
        .where(
            (Category.user_id.is_(None)) | (Category.user_id == current_user.id)
        )
        .order_by(Category.name)
    )
    result = await db.execute(stmt)
    categories = result.scalars().all()

    # Get expense stats
    expense_counts_stmt = (
        select(
            Expense.category_id,
            func.count(Expense.id).label("count"),
            func.sum(func.abs(Expense.amount)).label("total"),
        )
        .where(Expense.user_id == current_user.id)
        .group_by(Expense.category_id)
    )
    expense_counts_result = await db.execute(expense_counts_stmt)
    expense_counts = {}
    expense_totals = {}
    for row in expense_counts_result:
        expense_counts[row.category_id] = row.count
        expense_totals[row.category_id] = float(row.total)

    # Build tree
    tree = await build_category_tree(categories, expense_counts, expense_totals)

    # Calculate depth
    max_depth = calculate_tree_depth(tree)

    return CategoryTreeResponse(
        tree=tree,
        total_categories=len(categories),
        total_levels=max_depth,
    )


@router.get("/{category_id}", response_model=CategoryWithStats)
async def get_category(
    category_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> CategoryWithStats:
    """Get a single category by ID.

    Args:
        category_id: Category ID.
        db: Database session.
        current_user: Current authenticated user.

    Returns:
        Category with statistics.

    Raises:
        HTTPException: If category not found or not accessible.
    """
    # Get category
    stmt = select(Category).where(Category.id == category_id)
    result = await db.execute(stmt)
    category = result.scalar_one_or_none()

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    # Check access (global or user's personal)
    if category.user_id and category.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this category",
        )

    # Get expense stats
    expense_count_stmt = (
        select(
            func.count(Expense.id).label("count"),
            func.sum(func.abs(Expense.amount)).label("total"),
        )
        .where(
            Expense.user_id == current_user.id,
            Expense.category_id == category_id,
        )
    )
    result = await db.execute(expense_count_stmt)
    stats = result.one()

    # Get parent name
    parent_name = None
    full_path = category.name
    if category.parent_id:
        parent_stmt = select(Category.name).where(Category.id == category.parent_id)
        parent_result = await db.execute(parent_stmt)
        parent_name = parent_result.scalar_one_or_none()
        if parent_name:
            full_path = f"{parent_name} > {category.name}"

    # Get children
    children_stmt = select(Category).where(Category.parent_id == category_id)
    children_result = await db.execute(children_stmt)
    children = children_result.scalars().all()

    children_with_stats = []
    for child in children:
        child_stats_stmt = (
            select(
                func.count(Expense.id).label("count"),
                func.sum(func.abs(Expense.amount)).label("total"),
            )
            .where(
                Expense.user_id == current_user.id,
                Expense.category_id == child.id,
            )
        )
        child_stats_result = await db.execute(child_stats_stmt)
        child_stats = child_stats_result.one()

        children_with_stats.append(
            CategoryWithStats(
                id=child.id,
                name=child.name,
                icon=child.icon,
                color=child.color,
                kind=child.kind,
                parent_id=child.parent_id,
                parent_name=category.name,
                full_path=f"{category.name} > {child.name}",
                is_global=child.user_id is None,
                expense_count=child_stats.count,
                total_amount=float(child_stats.total) if child_stats.total else 0.0,
                children=[],
                created_at=child.created_at,
            )
        )

    return CategoryWithStats(
        id=category.id,
        name=category.name,
        icon=category.icon,
        color=category.color,
        kind=category.kind,
        parent_id=category.parent_id,
        parent_name=parent_name,
        full_path=full_path,
        is_global=category.user_id is None,
        expense_count=stats.count,
        total_amount=float(stats.total) if stats.total else 0.0,
        children=children_with_stats,
        created_at=category.created_at,
    )

