"""Authentication endpoints."""

import secrets
import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from luppa.api.deps import CurrentUser
from luppa.api.schemas.user import Token, TokenRefresh, User, UserCreate, UserLogin
from luppa.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from luppa.db import get_db
from luppa.db.models import User as UserModel
from luppa.db.models import UserSession

router = APIRouter()


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> UserModel:
    """Register a new user.
    
    Args:
        user_data: User registration data.
        db: Database session.
        
    Returns:
        Created user.
        
    Raises:
        HTTPException: If email already exists.
    """
    # Check if email already exists
    stmt = select(UserModel).where(UserModel.email == user_data.email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    # Create user
    user = UserModel(
        email=user_data.email,
        full_name=user_data.full_name,
        password_hash=get_password_hash(user_data.password),
        is_active=True,
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return user


@router.post("/login", response_model=Token)
async def login(
    request: Request,
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
) -> Token:
    """Login and get access token.
    
    Args:
        request: HTTP request.
        credentials: User login credentials.
        db: Database session.
        
    Returns:
        Access and refresh tokens.
        
    Raises:
        HTTPException: If credentials are invalid.
    """
    # Find user by email
    stmt = select(UserModel).where(UserModel.email == credentials.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )
    
    # Create tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token_value = create_refresh_token(data={"sub": str(user.id)})
    
    # Store refresh token in database
    session = UserSession(
        user_id=user.id,
        refresh_token=secrets.token_urlsafe(32),  # Store a hash/reference, not the JWT
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )
    
    db.add(session)
    await db.commit()
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token_value,
        token_type="bearer",
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    token_data: TokenRefresh,
    db: AsyncSession = Depends(get_db),
) -> Token:
    """Refresh access token using refresh token.
    
    Args:
        token_data: Refresh token data.
        db: Database session.
        
    Returns:
        New access and refresh tokens.
        
    Raises:
        HTTPException: If refresh token is invalid.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = decode_token(token_data.refresh_token)
        
        # Verify it's a refresh token
        if payload.get("type") != "refresh":
            raise credentials_exception
        
        user_id_str: str | None = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception
        
        user_id = uuid.UUID(user_id_str)
    except (JWTError, ValueError):
        raise credentials_exception
    
    # Get user from database
    stmt = select(UserModel).where(UserModel.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user is None or not user.is_active:
        raise credentials_exception
    
    # Create new tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    new_refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Logout user (revoke all sessions).
    
    Args:
        current_user: Current authenticated user.
        db: Database session.
    """
    # Revoke all active sessions for this user
    stmt = select(UserSession).where(
        UserSession.user_id == current_user.id,
        UserSession.revoked_at.is_(None),
    )
    result = await db.execute(stmt)
    sessions = result.scalars().all()
    
    for session in sessions:
        session.revoked_at = datetime.now(UTC)
    
    await db.commit()

