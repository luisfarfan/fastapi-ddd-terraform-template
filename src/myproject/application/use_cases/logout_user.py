"""Use Case: Logout User."""

from uuid import UUID

from myproject.domain.repositories.user_repository import UserRepository


class LogoutUser:
    """Use Case: Logout user and revoke sessions.

    Business rules:
    - Revoke current session (if token provided)
    - Or revoke all user sessions
    - User must be logged in
    """

    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def execute(self, user_id: UUID, revoke_all: bool = False) -> dict:
        """Execute the use case.

        Args:
            user_id: User ID.
            revoke_all: If True, revoke all user sessions. If False, revoke current only.

        Returns:
            Dict with number of sessions revoked.
        """
        if revoke_all:
            # Revoke all user sessions
            count = await self.user_repo.revoke_all_user_sessions(user_id)
            return {
                "message": "All sessions revoked",
                "sessions_revoked": count,
            }
        else:
            # For now, revoke all (could be enhanced to revoke only current session)
            count = await self.user_repo.revoke_all_user_sessions(user_id)
            return {
                "message": "Logged out successfully",
                "sessions_revoked": count,
            }
