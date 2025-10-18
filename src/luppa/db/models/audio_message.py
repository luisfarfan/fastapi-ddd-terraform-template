"""Audio message models."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, Text, text, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from luppa.db.base import Base


class AudioMessage(Base):
    """Audio message model for storing voice messages and their processing."""
    
    __tablename__ = "audio_messages"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Audio file information
    audio_url: Mapped[str] = mapped_column(Text, nullable=False)
    audio_duration: Mapped[int | None] = mapped_column(Integer, nullable=True)  # Duration in seconds
    audio_format: Mapped[str | None] = mapped_column(Text, nullable=True)  # 'ogg', 'mp3', 'wav', etc.
    
    # Transcription
    transcription: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcription_service: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )  # 'whisper', 'google', 'azure', etc.
    
    # GPT Processing
    gpt_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    gpt_response: Mapped[str | None] = mapped_column(Text, nullable=True)  # Raw JSON response
    gpt_model: Mapped[str | None] = mapped_column(Text, nullable=True)  # 'gpt-4', 'gpt-3.5-turbo', etc.
    
    # Confidence and processing status
    confidence: Mapped[Decimal | None] = mapped_column(
        Numeric(5, 4),
        nullable=True,
    )  # 0.0000 to 1.0000
    processing_status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="pending",
    )  # 'pending', 'processing', 'completed', 'failed', 'needs_review'
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Source tracking
    source: Mapped[str | None] = mapped_column(Text, nullable=True)  # 'whatsapp', 'telegram', 'api'
    source_message_id: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        unique=True,
        index=True,
    )
    
    # Linked expense (if successfully processed)
    expense_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("expenses.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    
    # Timestamps
    processed_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="audio_messages")
    expense: Mapped["Expense | None"] = relationship(
        "Expense",
        foreign_keys=[expense_id],
        back_populates="audio_messages",
    )
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<AudioMessage(id={self.id}, status={self.processing_status})>"


# Import to avoid circular dependencies
from luppa.db.models.expense import Expense  # noqa: E402
from luppa.db.models.user import User  # noqa: E402

