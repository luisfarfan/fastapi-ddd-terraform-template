"""Version endpoint."""

import subprocess
from datetime import datetime

from fastapi import APIRouter

from myproject.core.config import settings

router = APIRouter(tags=["version"])


def get_git_commit() -> str:
    """Get current git commit hash."""
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
    except Exception:
        return "unknown"


def get_git_branch() -> str:
    """Get current git branch."""
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
    except Exception:
        return "unknown"


@router.get("/version")
async def get_version() -> dict[str, str]:
    """Get API version and build information.

    Returns:
        Version information including semantic version, git commit, and build time.
    """
    return {
        "version": settings.api_version,
        "commit": get_git_commit(),
        "branch": get_git_branch(),
        "environment": "production" if not settings.debug else "development",
        "build_time": datetime.utcnow().isoformat() + "Z",
    }

