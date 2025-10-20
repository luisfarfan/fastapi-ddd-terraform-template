"""User endpoints - Clean Architecture."""


from fastapi import APIRouter

from luppa.api.deps import CurrentUser
from luppa.api.schemas.user import User

router = APIRouter()


@router.get("/me", response_model=User)
async def get_current_user_profile(
    current_user: CurrentUser,
) -> User:
    """Get current user profile - Clean Architecture.

    Simply returns the authenticated user.
    No use case needed as it's a simple read.
    """
    return User(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
    )
