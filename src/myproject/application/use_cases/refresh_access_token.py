"""Use Case: Refresh Access Token."""

from myproject.application.dtos.user_dto import RefreshTokenInput
from myproject.domain.repositories.user_repository import UserRepository


class RefreshAccessToken:
    """Use Case: Refresh access token using refresh token.

    Business rules:
    - Refresh token must be valid (not expired, not revoked)
    - User must be active
    - Generate new access token
    """

    def __init__(
        self,
        user_repo: UserRepository,
        token_generator,
        token_decoder,
    ):
        self.user_repo = user_repo
        self.token_generator = token_generator
        self.token_decoder = token_decoder

    async def execute(self, input_dto: RefreshTokenInput) -> dict:
        """Execute the use case.

        Args:
            input_dto: Refresh token.

        Returns:
            New access token.

        Raises:
            ValueError: If refresh token is invalid.
        """
        # Decode refresh token
        try:
            payload = self.token_decoder.decode(input_dto.refresh_token)

            if payload.get("type") != "refresh":
                raise ValueError("Invalid token type")

            user_id_str = payload.get("sub")
            if not user_id_str:
                raise ValueError("Invalid token")

        except Exception:
            raise ValueError("Invalid refresh token")

        # Get user
        from uuid import UUID

        user_id = UUID(user_id_str)
        user = await self.user_repo.find_by_id(user_id)

        if not user:
            raise ValueError("User not found")

        if not user.is_active:
            raise ValueError("Inactive user")

        # Generate new access token
        new_access_token = self.token_generator.create_access_token(data={"sub": str(user.id)})

        return {
            "access_token": new_access_token,
            "token_type": "bearer",
        }
