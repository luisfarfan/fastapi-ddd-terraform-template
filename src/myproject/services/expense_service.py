"""Expense service for intelligent expense creation."""

import re
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.db.models import Category, CategoryAlias, Expense, Merchant


def normalize_text(text: str) -> str:
    """Normalize text for matching (lowercase, no accents, no special chars).

    Args:
        text: Text to normalize.

    Returns:
        Normalized text.
    """
    # Convert to lowercase
    text = text.lower()

    # Remove accents
    replacements = {
        "á": "a",
        "é": "e",
        "í": "i",
        "ó": "o",
        "ú": "u",
        "ñ": "n",
        "ü": "u",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)

    # Remove special characters except spaces
    text = re.sub(r"[^a-z0-9\s]", "", text)

    # Remove extra spaces
    text = " ".join(text.split())

    return text


async def find_or_create_merchant(
    db: AsyncSession,
    user_id: uuid.UUID,
    merchant_data: dict[str, str] | None,
) -> tuple[uuid.UUID | None, bool]:
    """Find or create a merchant.

    Args:
        db: Database session.
        user_id: User ID.
        merchant_data: Merchant data with 'display_name' and 'normalized_name'.

    Returns:
        Tuple of (Merchant ID or None, was_created flag).
    """
    if not merchant_data or not merchant_data.get("display_name"):
        return None, False

    display_name = merchant_data["display_name"]
    normalized_name = merchant_data.get("normalized_name") or normalize_text(display_name)

    # Search for existing merchant
    stmt = select(Merchant).where(
        Merchant.user_id == user_id,
        Merchant.normalized_name == normalized_name,
    )
    result = await db.execute(stmt)
    merchant = result.scalar_one_or_none()

    # Create if doesn't exist
    if not merchant:
        merchant = Merchant(
            user_id=user_id,
            display_name=display_name,
            normalized_name=normalized_name,
        )
        db.add(merchant)
        await db.flush()
        return merchant.id, True  # Created

    return merchant.id, False  # Already existed


async def find_or_create_category(
    db: AsyncSession,
    user_id: uuid.UUID,
    category_path: str,
) -> uuid.UUID | None:
    """Find or create a category from a path like 'Comida/Restaurantes'.

    Args:
        db: Database session.
        user_id: User ID.
        category_path: Category path (e.g., 'Comida/Restaurantes').

    Returns:
        Category ID or None.
    """
    if not category_path:
        return None

    # Split path
    parts = category_path.split("/")

    if len(parts) == 1:
        # Single category
        category_name = parts[0].strip()

        # Search by exact name (global first, then user's)
        stmt = (
            select(Category)
            .where(
                Category.name == category_name,
                Category.parent_id.is_(None),
            )
            .order_by(Category.user_id.is_(None).desc())  # NULL (global) first
        )
        result = await db.execute(stmt)
        category = result.scalars().first()

        if not category:
            # Try searching by alias
            stmt = (
                select(CategoryAlias.category_id)
                .where(
                    CategoryAlias.user_id == user_id,
                    CategoryAlias.alias == normalize_text(category_name),
                )
                .limit(1)
            )
            result = await db.execute(stmt)
            found_category_id = result.scalar_one_or_none()

            if found_category_id:
                # Load the category
                stmt = select(Category).where(Category.id == found_category_id)
                result = await db.execute(stmt)
                category = result.scalar_one_or_none()

        if not category:
            # Create new category
            category = Category(
                user_id=user_id,
                name=category_name,
                kind="expense",
                color="#A0AEC0",
                icon="📦",
            )
            db.add(category)
            await db.flush()

        return category.id

    else:
        # Hierarchical category (Parent/Child)
        parent_name = parts[0].strip()
        child_name = parts[1].strip() if len(parts) > 1 else None

        # Find parent (global first, then user's)
        stmt = (
            select(Category)
            .where(
                Category.name == parent_name,
                Category.parent_id.is_(None),
            )
            .order_by(Category.user_id.is_(None).desc())  # NULL (global) first
        )
        result = await db.execute(stmt)
        parent_category = result.scalars().first()

        if not parent_category:
            # Create parent
            parent_category = Category(
                user_id=user_id,
                name=parent_name,
                kind="expense",
                color="#A0AEC0",
                icon="📦",
            )
            db.add(parent_category)
            await db.flush()

        if child_name:
            # Find child (from same parent)
            stmt = select(Category).where(
                Category.name == child_name,
                Category.parent_id == parent_category.id,
            )
            result = await db.execute(stmt)
            child_category = result.scalar_one_or_none()

            if not child_category:
                child_category = Category(
                    user_id=user_id,
                    parent_id=parent_category.id,
                    name=child_name,
                    kind=parent_category.kind,
                    color=parent_category.color,
                    icon="📌",
                )
                db.add(child_category)
                await db.flush()

            return child_category.id

        return parent_category.id


async def search_category_by_alias(
    db: AsyncSession,
    user_id: uuid.UUID,
    text: str,
) -> uuid.UUID | None:
    """Search for category using aliases.

    Priority:
    1. Global aliases (user_id = NULL) - exact match
    2. User's personal aliases - exact match
    3. Global aliases - partial match
    4. User's personal aliases - partial match

    Args:
        db: Database session.
        user_id: User ID.
        text: Text to search for in aliases.

    Returns:
        Category ID if found, None otherwise.
    """
    normalized = normalize_text(text)

    # Priority 1: Global aliases - exact match
    stmt = (
        select(CategoryAlias.category_id)
        .where(
            CategoryAlias.user_id.is_(None),  # Global
            CategoryAlias.alias == normalized,
        )
        .limit(1)
    )
    result = await db.execute(stmt)
    category_id = result.scalar_one_or_none()
    if category_id:
        return category_id

    # Priority 2: User's personal aliases - exact match
    stmt = (
        select(CategoryAlias.category_id)
        .where(
            CategoryAlias.user_id == user_id,
            CategoryAlias.alias == normalized,
        )
        .limit(1)
    )
    result = await db.execute(stmt)
    category_id = result.scalar_one_or_none()
    if category_id:
        return category_id

    # Priority 3: Global aliases - partial match
    stmt = (
        select(CategoryAlias.category_id)
        .where(
            CategoryAlias.user_id.is_(None),
            CategoryAlias.alias.contains(normalized),
        )
        .limit(1)
    )
    result = await db.execute(stmt)
    category_id = result.scalar_one_or_none()
    if category_id:
        return category_id

    # Priority 4: User's personal aliases - partial match
    stmt = (
        select(CategoryAlias.category_id)
        .where(
            CategoryAlias.user_id == user_id,
            CategoryAlias.alias.contains(normalized),
        )
        .limit(1)
    )
    result = await db.execute(stmt)
    category_id = result.scalar_one_or_none()

    return category_id


async def create_category_from_suggestion(
    db: AsyncSession,
    user_id: uuid.UUID,
    category_suggestion: str,
    parent_category_name: str | None,
) -> tuple[uuid.UUID, bool]:
    """Create a new category from ChatGPT suggestion.

    Args:
        db: Database session.
        user_id: User ID.
        category_suggestion: Suggested category name (e.g., "Veterinaria").
        parent_category_name: Parent category name (e.g., "Salud").

    Returns:
        Tuple of (Created category ID, was_created flag).
    """
    parent_id = None

    # Find parent category if specified
    if parent_category_name:
        stmt = (
            select(Category)
            .where(
                Category.name == parent_category_name,
                Category.parent_id.is_(None),
            )
            .order_by(Category.user_id.is_(None).desc())  # NULL (global) first
        )
        result = await db.execute(stmt)
        parent_category = result.scalars().first()

        if parent_category:
            parent_id = parent_category.id

    # Check if category already exists
    stmt = (
        select(Category)
        .where(
            Category.name == category_suggestion,
            Category.parent_id == parent_id if parent_id else Category.parent_id.is_(None),
        )
        .order_by(Category.user_id.is_(None).desc())
    )
    result = await db.execute(stmt)
    existing_category = result.scalars().first()

    if existing_category:
        return existing_category.id, False  # Already existed

    # Create new category (as user-specific)
    new_category = Category(
        user_id=user_id,
        parent_id=parent_id,
        name=category_suggestion,
        kind="expense",
        color="#A0AEC0",
        icon="📦",
    )
    db.add(new_category)
    await db.flush()

    return new_category.id, True  # Created


async def create_expense_from_gpt_data(
    db: AsyncSession,
    user_id: uuid.UUID,
    gpt_data: dict[str, Any],
) -> tuple[Expense, dict[str, Any]]:
    """Create an expense from ChatGPT extracted data.

    Args:
        db: Database session.
        user_id: User ID.
        gpt_data: Data extracted by ChatGPT.

    Returns:
        Tuple of (Created expense, metadata dict with cache invalidation info).
    """
    # Track what was created
    metadata = {
        "category_created": False,
        "merchant_created": False,
        "cache_invalidated": False,
        "new_category_id": None,
        "new_merchant_id": None,
    }

    # Find or create merchant
    merchant_id, merchant_created = await find_or_create_merchant(
        db,
        user_id,
        gpt_data.get("merchant"),
    )

    if merchant_created:
        metadata["merchant_created"] = True
        metadata["new_merchant_id"] = merchant_id
        metadata["cache_invalidated"] = True

    # Find or create category
    category_id = None
    category_created = False

    # Priority 1: Use suggested category (if ChatGPT suggests a new one)
    if gpt_data.get("category_suggestion"):
        category_id, category_created = await create_category_from_suggestion(
            db,
            user_id,
            gpt_data["category_suggestion"],
            gpt_data.get("parent_category"),
        )

        if category_created:
            metadata["category_created"] = True
            metadata["new_category_id"] = category_id
            metadata["cache_invalidated"] = True

    # Priority 2: Use existing category from ChatGPT
    elif gpt_data.get("category"):
        category_path = gpt_data["category"]

        # First try to find by alias in the description/notes
        description_text = f"{gpt_data.get('description', '')} {gpt_data.get('notes', '')}"
        category_id = await search_category_by_alias(db, user_id, description_text)

        # If not found, create from path
        if not category_id:
            category_id = await find_or_create_category(db, user_id, category_path)

    # Parse date
    spent_at = datetime.utcnow()
    if gpt_data.get("date"):
        try:
            spent_at = datetime.fromisoformat(gpt_data["date"])
        except (ValueError, TypeError):
            pass

    # Create expense
    expense = Expense(
        user_id=user_id,
        amount=Decimal(str(-abs(float(gpt_data["amount"])))),  # Negative for expenses
        currency=gpt_data.get("currency", "PEN"),
        spent_at=spent_at,
        title=gpt_data.get("description", "")[:255],
        notes=gpt_data.get("notes"),
        category_id=category_id,
        merchant_id=merchant_id,
        raw_text=gpt_data.get("raw_text"),
        nlp_confidence=Decimal(str(gpt_data.get("confidence", 0.0))),
        needs_review=gpt_data.get("confidence", 1.0) < 0.8,
        source="text_api",
    )

    db.add(expense)
    await db.flush()

    return expense, metadata
