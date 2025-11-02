"""Category and currency cache service using Redis."""

import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.core.cache import cache
from myproject.db.models import Category, Currency

CACHE_KEY_TOP_CATEGORIES = "categories:top_level"
CACHE_KEY_CURRENCIES = "currencies:all_with_keywords"


async def get_top_level_categories_cached(db: AsyncSession) -> list[dict[str, str]]:
    """Get top-level categories from cache or database.

    Returns list of categories in format:
    [
        {"name": "Comida", "description": "restaurantes, supermercado, delivery"},
        {"name": "Transporte", "description": "taxi, gasolina, pasajes"},
        ...
    ]
    """
    # Try cache first
    cached = await cache.get(CACHE_KEY_TOP_CATEGORIES)
    if cached:
        return cached

    # Query database
    stmt = (
        select(Category)
        .where(
            Category.parent_id.is_(None),
            Category.user_id.is_(None),
        )
        .order_by(Category.name)
    )
    result = await db.execute(stmt)
    categories = result.scalars().all()

    # Build response
    top_categories = []
    for cat in categories:
        # Get subcategories for description
        sub_stmt = (
            select(Category.name)
            .where(Category.parent_id == cat.id)
            .limit(5)
        )
        sub_result = await db.execute(sub_stmt)
        subcategories = sub_result.scalars().all()

        top_categories.append({
            "name": cat.name,
            "description": ", ".join(subcategories) if subcategories else "",
        })

    # Cache for 1 hour
    await cache.set(CACHE_KEY_TOP_CATEGORIES, top_categories)

    return top_categories


async def get_currencies_cached(db: AsyncSession) -> list[dict[str, any]]:
    """Get all active currencies with keywords from cache or database.

    Returns list of currencies in format:
    [
        {
            "code": "PEN",
            "name": "Sol Peruano",
            "symbol": "S/",
            "keywords": ["soles", "sol", "lucas", "luca", "palos", ...]
        },
        ...
    ]
    """
    # Try cache first
    cached = await cache.get(CACHE_KEY_CURRENCIES)
    if cached:
        return cached

    # Query database
    stmt = (
        select(Currency)
        .where(Currency.is_active == True)  # noqa: E712
        .order_by(Currency.code)
    )
    result = await db.execute(stmt)
    currencies = result.scalars().all()

    # Build response
    currencies_data = []
    for curr in currencies:
        # Parse keywords from JSON string
        keywords = []
        if curr.keywords:
            try:
                keywords = json.loads(curr.keywords)
            except (json.JSONDecodeError, TypeError):
                keywords = []

        currencies_data.append({
            "code": curr.code,
            "name": curr.name,
            "symbol": curr.symbol,
            "keywords": keywords,
        })

    # Cache for 1 hour
    await cache.set(CACHE_KEY_CURRENCIES, currencies_data)

    return currencies_data


async def invalidate_all_cache() -> None:
    """Invalidate all caches (call when data is updated)."""
    await cache.delete(CACHE_KEY_TOP_CATEGORIES)
    await cache.delete(CACHE_KEY_CURRENCIES)


async def invalidate_category_cache() -> None:
    """Invalidate category cache (call when categories are updated)."""
    await cache.delete(CACHE_KEY_TOP_CATEGORIES)


async def invalidate_currency_cache() -> None:
    """Invalidate currency cache (call when currencies are updated)."""
    await cache.delete(CACHE_KEY_CURRENCIES)

