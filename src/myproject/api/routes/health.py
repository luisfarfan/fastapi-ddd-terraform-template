"""Health check endpoints."""

from datetime import UTC, datetime

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict[str, str | datetime]:
    """Check API health status.

    Returns:
        Health status information.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now(UTC),
        "service": "myproject.api",
    }

