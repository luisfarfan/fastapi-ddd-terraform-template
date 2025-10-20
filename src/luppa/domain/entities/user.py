"""User Domain Entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class UserEntity:
    """User domain entity.

    Contains user business logic and validation.
    Independent of database or framework.
    """

    # Identity
    id: Optional[UUID] = None

    # Core data
    email: str = ""
    full_name: str = ""
    password_hash: str = ""
    is_active: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        """Generate ID if not provided."""
        if self.id is None:
            self.id = uuid4()

    def validate(self) -> None:
        """Validate business rules."""
        if not self.email or "@" not in self.email:
            raise ValueError("Valid email is required")

        if len(self.email) > 255:
            raise ValueError("Email is too long (max 255 characters)")

        if not self.full_name or len(self.full_name.strip()) == 0:
            raise ValueError("Full name is required")

        if len(self.full_name) > 200:
            raise ValueError("Full name is too long (max 200 characters)")

        if not self.password_hash:
            raise ValueError("Password hash is required")

    def activate(self) -> None:
        """Activate user account."""
        self.is_active = True

    def deactivate(self) -> None:
        """Deactivate user account."""
        self.is_active = False

    def is_email_valid(self) -> bool:
        """Check if email format is valid."""
        return "@" in self.email and "." in self.email.split("@")[1]

    @classmethod
    def create_new_user(
        cls,
        email: str,
        full_name: str,
        password_hash: str,
    ) -> "UserEntity":
        """Factory method for creating a new user.

        Args:
            email: User email.
            full_name: User full name.
            password_hash: Hashed password.

        Returns:
            New UserEntity.

        Raises:
            ValueError: If validation fails.
        """
        user = cls(
            email=email.lower().strip(),
            full_name=full_name.strip(),
            password_hash=password_hash,
            is_active=True,
        )

        user.validate()
        return user
