"""Authentication endpoints - Clean Architecture."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.api.deps import CurrentUser
from myproject.api.schemas.user import Token, User, UserCreate, UserLogin
from myproject.application.dtos.user_dto import LoginUserInput, RegisterUserInput
from myproject.application.use_cases.login_user import LoginUser
from myproject.application.use_cases.logout_user import LogoutUser
from myproject.application.use_cases.refresh_access_token import RefreshAccessToken
from myproject.application.use_cases.register_user import RegisterUser
from myproject.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from myproject.db import get_db
from myproject.infrastructure.persistence.repositories.user_repository_impl import (
    UserRepositoryImpl,
)

router = APIRouter(tags=["authentication"])


# ========================================
# Dependency Injection for Use Cases
# ========================================


def get_register_user_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> RegisterUser:
    """Inject RegisterUser use case."""
    user_repo = UserRepositoryImpl(db)

    # Password hasher wrapper
    class PasswordHasher:
        @staticmethod
        def hash(password: str) -> str:
            return get_password_hash(password)

    return RegisterUser(
        user_repo=user_repo,
        password_hasher=PasswordHasher(),
    )


def get_login_user_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> LoginUser:
    """Inject LoginUser use case."""
    user_repo = UserRepositoryImpl(db)

    # Password verifier wrapper
    class PasswordVerifier:
        @staticmethod
        def verify(plain_password: str, hashed_password: str) -> bool:
            return verify_password(plain_password, hashed_password)

    # Token generator wrapper
    class TokenGenerator:
        @staticmethod
        def create_access_token(data: dict) -> str:
            return create_access_token(data)

        @staticmethod
        def create_refresh_token(data: dict) -> str:
            return create_refresh_token(data)

    return LoginUser(
        user_repo=user_repo,
        password_verifier=PasswordVerifier(),
        token_generator=TokenGenerator(),
    )


def get_refresh_token_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> RefreshAccessToken:
    """Inject RefreshAccessToken use case."""
    user_repo = UserRepositoryImpl(db)

    class TokenGenerator:
        @staticmethod
        def create_access_token(data: dict) -> str:
            return create_access_token(data)

    class TokenDecoder:
        @staticmethod
        def decode(token: str) -> dict:
            return decode_token(token)

    return RefreshAccessToken(
        user_repo=user_repo,
        token_generator=TokenGenerator(),
        token_decoder=TokenDecoder(),
    )


def get_logout_user_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> LogoutUser:
    """Inject LogoutUser use case."""
    user_repo = UserRepositoryImpl(db)
    return LogoutUser(user_repo=user_repo)


# ========================================
# Endpoints
# ========================================


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    use_case: Annotated[RegisterUser, Depends(get_register_user_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Register a new user - Clean Architecture.

    Uses RegisterUser use case.
    Business rules enforced in domain layer.
    """
    try:
        # Create input DTO
        input_dto = RegisterUserInput(
            email=user_data.email,
            password=user_data.password,
            full_name=user_data.full_name,
        )

        # Execute use case
        user_dto = await use_case.execute(input_dto)

        # Commit
        await db.commit()

        # Return API schema
        return User(
            id=user_dto.id,
            email=user_dto.email,
            full_name=user_dto.full_name,
            is_active=user_dto.is_active,
            created_at=user_dto.created_at,
        )

    except ValueError as e:
        # Business rule violation
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error registering user: {str(e)}",
        )


@router.post("/login", response_model=Token)
async def login(
    request: Request,
    credentials: UserLogin,
    use_case: Annotated[LoginUser, Depends(get_login_user_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Token:
    """Login and get access token - Clean Architecture.

    Uses LoginUser use case.
    Handles authentication and session creation.
    """
    try:
        # Create input DTO
        input_dto = LoginUserInput(
            email=credentials.email,
            password=credentials.password,
            user_agent=request.headers.get("user-agent"),
            ip_address=request.client.host if request.client else None,
        )

        # Execute use case
        auth_tokens = await use_case.execute(input_dto)

        # Commit
        await db.commit()

        # Return tokens
        return Token(
            access_token=auth_tokens.access_token,
            refresh_token=auth_tokens.refresh_token,
            token_type=auth_tokens.token_type,
        )

    except ValueError as e:
        # Business rule violation (invalid credentials, inactive user)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during login: {str(e)}",
        )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    use_case: Annotated[RefreshAccessToken, Depends(get_refresh_token_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Token:
    """Refresh access token - Clean Architecture.

    Uses RefreshAccessToken use case.
    Validates refresh token and generates new access token.
    """
    try:
        from myproject.application.dtos.user_dto import RefreshTokenInput

        # Create input DTO
        input_dto = RefreshTokenInput(refresh_token=refresh_token)

        # Execute use case
        result = await use_case.execute(input_dto)

        # Return new access token
        return Token(
            access_token=result["access_token"],
            refresh_token=refresh_token,  # Same refresh token
            token_type=result["token_type"],
        )

    except ValueError as e:
        # Invalid refresh token
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/logout")
async def logout(
    current_user: CurrentUser,
    use_case: Annotated[LogoutUser, Depends(get_logout_user_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
    revoke_all: bool = False,
) -> dict:
    """Logout user - Clean Architecture.

    Uses LogoutUser use case.
    Revokes user sessions to invalidate refresh tokens.

    Args:
        current_user: Current authenticated user.
        use_case: Injected logout use case.
        db: Database session.
        revoke_all: If True, revoke ALL user sessions (all devices).

    Returns:
        Logout confirmation message.
    """
    try:
        # Execute use case
        result = await use_case.execute(
            user_id=current_user.id,
            revoke_all=revoke_all,
        )

        # Commit
        await db.commit()

        return result

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during logout: {str(e)}",
        )
