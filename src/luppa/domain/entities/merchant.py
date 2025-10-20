"""Merchant Domain Entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class MerchantEntity:
    """Merchant domain entity."""

    # Identity
    id: Optional[UUID] = None
    user_id: UUID = None

    # Core data
    display_name: str = ""
    normalized_name: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        """Generate ID and normalize name if not provided."""
        if self.id is None:
            self.id = uuid4()

        if not self.normalized_name and self.display_name:
            self.normalized_name = self._normalize(self.display_name)

    def validate(self) -> None:
        """Validate business rules."""
        if not self.display_name or len(self.display_name.strip()) == 0:
            raise ValueError("Merchant display name is required")

        if len(self.display_name) > 200:
            raise ValueError("Merchant name is too long (max 200 characters)")

        if self.user_id is None:
            raise ValueError("User ID is required")

    @staticmethod
    def _normalize(text: str) -> str:
        """Normalize text for matching."""
        import re

        text = text.lower()

        # Remove accents
        replacements = {
            "á": "a",
            "é": "e",
            "í": "i",
            "ó": "o",
            "ú": "u",
            "ñ": "n",
            "ü": "u",
        }
        for old, new in replacements.items():
            text = text.replace(old, new)

        # Remove special characters
        text = re.sub(r"[^a-z0-9\s]", "", text)

        # Remove extra spaces
        text = " ".join(text.split())

        return text
