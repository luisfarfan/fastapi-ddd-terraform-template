"""Onboarding question models."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Integer, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from myproject.db.base import Base


class OnboardingQuestion(Base):
    """Onboarding question model for managing onboarding flow."""

    __tablename__ = "onboarding_questions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    question_number: Mapped[int] = mapped_column(
        Integer,
        unique=True,
        nullable=False,
        index=True,
        comment="Question number (1-14)",
    )
    page_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
        comment="Page number (1-4) where this question appears",
    )
    order_in_page: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Order of question within the page (1, 2, 3, ...)",
    )
    question_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Question text to display to user",
    )
    question_type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Question type: single, multiple",
    )
    field_name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
        comment="Field name in OnboardingAnswersRequest (e.g., 'question_1_financial_goal')",
    )
    options: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        comment="JSON with available options for this question",
    )
    is_required: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        comment="Whether this question is required",
    )
    help_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Optional help text or description",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
        comment="Whether this question is currently active",
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<OnboardingQuestion(id={self.id}, question_number={self.question_number}, "
            f"page_number={self.page_number}, question_text={self.question_text[:50]}...)>"
        )


class OnboardingAnswer(Base):
    """Onboarding answer model for tracking partial progress."""

    __tablename__ = "onboarding_answers"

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
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("onboarding_questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    answer_value: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        comment="JSON with the answer value(s) - can be string, array, etc.",
    )
    page_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
        comment="Page number where this answer was provided",
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="onboarding_answers")
    question: Mapped["OnboardingQuestion"] = relationship("OnboardingQuestion")

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<OnboardingAnswer(id={self.id}, user_id={self.user_id}, "
            f"question_id={self.question_id}, page_number={self.page_number})>"
        )


# Import to avoid circular dependencies
from myproject.db.models.user import User  # noqa: E402, F401

