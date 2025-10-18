"""User management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from luppa.api.deps import CurrentUser
from luppa.api.schemas.user import PasswordChange, User, UserUpdate
from luppa.core.security import get_password_hash, verify_password
from luppa.db import get_db
from luppa.db.models import User as UserModel

router = APIRouter()


@router.get("/me", response_model=User)
async def get_current_user_profile(
    current_user: CurrentUser,
) -> UserModel:
    """Get current user profile.
    
    Args:
        current_user: Current authenticated user.
        
    Returns:
        User profile.
    """
    return current_user


@router.put("/me", response_model=User)
async def update_current_user(
    user_update: UserUpdate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> UserModel:
    """Update current user profile.
    
    Args:
        user_update: User update data.
        current_user: Current authenticated user.
        db: Database session.
        
    Returns:
        Updated user.
        
    Raises:
        HTTPException: If email already exists.
    """
    update_data = user_update.model_dump(exclude_unset=True)
    
    # If email is being updated, check if it already exists
    if "email" in update_data and update_data["email"] != current_user.email:
        stmt = select(UserModel).where(UserModel.email == update_data["email"])
        result = await db.execute(stmt)
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
    
    # Update user
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    await db.commit()
    await db.refresh(current_user)
    
    return current_user


@router.patch("/me/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    password_data: PasswordChange,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Change user password.
    
    Args:
        password_data: Password change data.
        current_user: Current authenticated user.
        db: Database session.
        
    Raises:
        HTTPException: If current password is incorrect.
    """
    # Verify current password
    if not verify_password(password_data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect password",
        )
    
    # Update password
    current_user.password_hash = get_password_hash(password_data.new_password)
    await db.commit()


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete current user account.
    
    Args:
        current_user: Current authenticated user.
        db: Database session.
    """
    await db.delete(current_user)
    await db.commit()


@router.get("/me/sessions", response_model=list[dict])
async def get_user_sessions(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    """Get all user sessions.
    
    Args:
        current_user: Current authenticated user.
        db: Database session.
        
    Returns:
        List of user sessions.
    """
    from luppa.db.models import UserSession
    
    stmt = (
        select(UserSession)
        .where(UserSession.user_id == current_user.id)
        .order_by(UserSession.created_at.desc())
    )
    result = await db.execute(stmt)
    sessions = result.scalars().all()
    
    return [
        {
            "id": str(session.id),
            "user_agent": session.user_agent,
            "ip_address": str(session.ip_address) if session.ip_address else None,
            "created_at": session.created_at,
            "expires_at": session.expires_at,
            "is_active": session.revoked_at is None,
        }
        for session in sessions
    ]

