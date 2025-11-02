"""Use Case: Login User."""

import secrets
from datetime import UTC, datetime, timedelta

from myproject.application.dtos.user_dto import AuthTokensDTO, LoginUserInput, UserDTO
from myproject.domain.entities.user_session import UserSessionEntity
from myproject.domain.repositories.user_repository import UserRepository


class LoginUser:
    """Use Case: Authenticate user and create session.

    Business rules:
    - Email and password must be correct
    - User must be active
    - Create session for refresh token
    - Generate access and refresh tokens
    """

    def __init__(
        self,
        user_repo: UserRepository,
        password_verifier,  # Interface for verifying passwords
        token_generator,  # Interface for generating tokens
    ):
        self.user_repo = user_repo
        self.password_verifier = password_verifier
        self.token_generator = token_generator

    async def execute(self, input_dto: LoginUserInput) -> AuthTokensDTO:
        """Execute the use case.

        Args:
            input_dto: Login credentials.

        Returns:
            Authentication tokens.

        Raises:
            ValueError: If credentials are invalid or user is inactive.
        """
        # Find user by email
        user = await self.user_repo.find_by_email(input_dto.email)

        if not user:
            raise ValueError("Incorrect email or password")

        # Verify password
        if not self.password_verifier.verify(input_dto.password, user.password_hash):
            raise ValueError("Incorrect email or password")

        # Check if user is active
        if not user.is_active:
            raise ValueError("Inactive user")

        # Generate tokens
        access_token = self.token_generator.create_access_token(data={"sub": str(user.id)})
        refresh_token_jwt = self.token_generator.create_refresh_token(data={"sub": str(user.id)})

        # Create session
        session = UserSessionEntity(
            user_id=user.id,
            refresh_token=secrets.token_urlsafe(32),  # Store hash/reference
            user_agent=input_dto.user_agent,
            ip_address=input_dto.ip_address,
            expires_at=datetime.now(UTC) + timedelta(days=30),
        )
        session.validate()

        await self.user_repo.create_session(session)

        # Return tokens
        user_dto = UserDTO(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            created_at=user.created_at,
        )

        return AuthTokensDTO(
            access_token=access_token,
            refresh_token=refresh_token_jwt,
            token_type="bearer",
            user=user_dto,
        )
