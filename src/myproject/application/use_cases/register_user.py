"""Use Case: Register New User."""

from myproject.application.dtos.user_dto import RegisterUserInput, UserDTO
from myproject.domain.entities.user import UserEntity
from myproject.domain.repositories.user_repository import UserRepository


class RegisterUser:
    """Use Case: Register a new user.

    Business rules:
    - Email must be unique
    - Password must be hashed
    - User is active by default
    """

    def __init__(
        self,
        user_repo: UserRepository,
        password_hasher,  # Interface for hashing passwords
    ):
        self.user_repo = user_repo
        self.password_hasher = password_hasher

    async def execute(self, input_dto: RegisterUserInput) -> UserDTO:
        """Execute the use case.

        Args:
            input_dto: Registration data.

        Returns:
            Created user DTO.

        Raises:
            ValueError: If email already exists or validation fails.
        """
        # Check if email already exists
        existing_user = await self.user_repo.find_by_email(input_dto.email)
        if existing_user:
            raise ValueError("Email already registered")

        # Hash password
        password_hash = self.password_hasher.hash(input_dto.password)

        # Create user entity
        user_entity = UserEntity.create_new_user(
            email=input_dto.email,
            full_name=input_dto.full_name,
            password_hash=password_hash,
        )

        # Persist
        created_user = await self.user_repo.create(user_entity)

        # Return DTO
        return UserDTO(
            id=created_user.id,
            email=created_user.email,
            full_name=created_user.full_name,
            is_active=created_user.is_active,
            created_at=created_user.created_at,
        )
