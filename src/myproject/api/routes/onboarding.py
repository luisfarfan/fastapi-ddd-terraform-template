"""Onboarding endpoints."""

from datetime import datetime, timezone
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.api.deps import CurrentUser, get_current_user_optional
from myproject.api.schemas.onboarding import (
    LifestyleProfile,
    OnboardingAnswersRequest,
    OnboardingPageResponse,
    OnboardingQuestionResponse,
    OnboardingResultResponse,
    OnboardingStatusResponse,
    ProfileType,
)
from myproject.db import get_db
from myproject.db.models import OnboardingAnswer, OnboardingQuestion, UserCategoryPreference
from myproject.services.onboarding_service import process_onboarding

router = APIRouter(tags=["onboarding"])


@router.get("/questions", response_model=OnboardingPageResponse)
async def get_onboarding_questions(
    page: int = Query(1, ge=1, le=4, description="Page number (1-4)"),
    current_user: Annotated[CurrentUser | None, Depends(get_current_user_optional)] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> OnboardingPageResponse:
    """Get onboarding questions for a specific page.

    Returns all questions for the requested page, including any existing answers.

    Args:
        page: Page number (1-4).
        current_user: Optional current user (for retrieving existing answers).
        db: Database session.

    Returns:
        Page with questions and optional existing answers.
    """
    # Get all questions for this page
    stmt = (
        select(OnboardingQuestion)
        .where(
            OnboardingQuestion.page_number == page,
            OnboardingQuestion.is_active == True,  # noqa: E712
        )
        .order_by(OnboardingQuestion.order_in_page)
    )
    result = await db.execute(stmt)
    questions = result.scalars().all()

    # Get total number of pages
    total_pages_stmt = select(OnboardingQuestion.page_number).distinct()
    total_pages_result = await db.execute(total_pages_stmt)
    total_pages = len(total_pages_result.scalars().all()) or 4

    # Get existing answers if user is authenticated
    existing_answers = {}
    if current_user:
        answers_stmt = select(OnboardingAnswer).where(
            OnboardingAnswer.user_id == current_user.id,
            OnboardingAnswer.page_number == page,
        )
        answers_result = await db.execute(answers_stmt)
        for answer in answers_result.scalars().all():
            existing_answers[answer.question_id] = answer.answer_value

    # Build response
    question_responses = []
    for question in questions:
        answer_value = existing_answers.get(question.id)
        question_responses.append(
            OnboardingQuestionResponse(
                id=question.id,
                question_number=question.question_number,
                page_number=question.page_number,
                order_in_page=question.order_in_page,
                question_text=question.question_text,
                question_type=question.question_type,
                field_name=question.field_name,
                options=question.options,
                is_required=question.is_required,
                help_text=question.help_text,
                answer_value=answer_value,
            )
        )

    # Check if page is completed (all required questions answered)
    is_completed = all(
        q.is_required and q.id in existing_answers for q in questions if q.is_required
    )

    return OnboardingPageResponse(
        page_number=page,
        total_pages=total_pages,
        questions=question_responses,
        is_completed=is_completed,
    )


@router.post("/questions/{page_number}/answers")
async def save_page_answers(
    page_number: int,
    answers: dict[str, Any],  # Dict with question_id -> answer_value
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, str]:
    """Save answers for a specific page.

    Allows saving partial progress without completing the entire onboarding.

    Args:
        page_number: Page number (1-4).
        answers: Dict mapping question_id (UUID string) to answer value.
        current_user: Current authenticated user.
        db: Database session.

    Returns:
        Success message.
    """
    # Validate page number
    if page_number < 1 or page_number > 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Page number must be between 1 and 4",
        )

    # Get questions for this page
    stmt = select(OnboardingQuestion).where(
        OnboardingQuestion.page_number == page_number,
        OnboardingQuestion.is_active == True,  # noqa: E712
    )
    result = await db.execute(stmt)
    page_questions = {str(q.id): q for q in result.scalars().all()}

    # Save or update answers
    for question_id_str, answer_value in answers.items():
        try:
            question_id = UUID(question_id_str)
        except ValueError:
            continue

        if question_id_str not in page_questions:
            continue

        question = page_questions[question_id_str]

        # Check if answer already exists
        existing_stmt = select(OnboardingAnswer).where(
            OnboardingAnswer.user_id == current_user.id,
            OnboardingAnswer.question_id == question_id,
        )
        existing_result = await db.execute(existing_stmt)
        existing_answer = existing_result.scalar_one_or_none()

        if existing_answer:
            # Update existing
            existing_answer.answer_value = answer_value
            existing_answer.updated_at = datetime.now(timezone.utc)
        else:
            # Create new
            new_answer = OnboardingAnswer(
                user_id=current_user.id,
                question_id=question_id,
                answer_value=answer_value,
                page_number=page_number,
            )
            db.add(new_answer)

    await db.commit()

    return {"message": f"Answers saved for page {page_number}"}


@router.get("/status", response_model=OnboardingStatusResponse)
async def get_onboarding_status(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OnboardingStatusResponse:
    """Get onboarding completion status for current user.

    Returns:
        Onboarding status with completion info and current page.
    """
    is_completed = current_user.onboarding_completed_at is not None

    # Count answered questions
    answers_stmt = select(OnboardingAnswer).where(OnboardingAnswer.user_id == current_user.id)
    answers_result = await db.execute(answers_stmt)
    questions_answered = len(answers_result.scalars().all())

    # Find current page (first page with unanswered required question)
    current_page = 1
    for page_num in range(1, 5):
        page_questions_stmt = select(OnboardingQuestion).where(
            OnboardingQuestion.page_number == page_num,
            OnboardingQuestion.is_active == True,  # noqa: E712
            OnboardingQuestion.is_required == True,  # noqa: E712
        )
        page_questions_result = await db.execute(page_questions_stmt)
        page_questions = page_questions_result.scalars().all()

        # Check if all required questions on this page are answered
        page_question_ids = {q.id for q in page_questions}
        page_answers_stmt = select(OnboardingAnswer).where(
            OnboardingAnswer.user_id == current_user.id,
            OnboardingAnswer.question_id.in_(page_question_ids),
        )
        page_answers_result = await db.execute(page_answers_stmt)
        page_answers = {a.question_id for a in page_answers_result.scalars().all()}

        if not page_question_ids.issubset(page_answers):
            current_page = page_num
            break
        current_page = page_num + 1

    if current_page > 4:
        current_page = 4

    profile_type = None
    lifestyle_profile = None
    if current_user.profile_type:
        try:
            profile_type = ProfileType(current_user.profile_type)
        except ValueError:
            pass

    return OnboardingStatusResponse(
        is_completed=is_completed,
        onboarding_completed_at=current_user.onboarding_completed_at,
        profile_type=profile_type,
        lifestyle_profile=None,  # We don't store this in User, would need a separate table
        current_page=current_page,
        total_pages=4,
        questions_answered=questions_answered,
    )


@router.post(
    "/complete",
    response_model=OnboardingResultResponse,
    status_code=status.HTTP_201_CREATED,
)
async def complete_onboarding(
    answers: OnboardingAnswersRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OnboardingResultResponse:
    """Complete onboarding process with user answers.

    This endpoint:
    1. Processes all onboarding answers
    2. Infers financial and lifestyle profiles
    3. Assigns category preferences based on profile
    4. Updates user profile and onboarding completion status

    Args:
        answers: All onboarding question answers.
        current_user: Current authenticated user.
        db: Database session.

    Returns:
        Onboarding result with assigned profile and category preferences.

    Raises:
        HTTPException: If onboarding already completed.
    """
    # Check if already completed
    if current_user.onboarding_completed_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Onboarding already completed. Use update endpoint to modify preferences.",
        )

    # Process onboarding
    result = await process_onboarding(db, current_user, answers)

    return result


@router.get("/categories/preferences", response_model=list[dict])
async def get_user_category_preferences(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[dict]:
    """Get current user's category preferences.

    Returns all categories with their visibility and priority settings.

    Returns:
        List of category preferences.
    """
    # Get all user category preferences
    stmt = (
        select(UserCategoryPreference)
        .where(UserCategoryPreference.user_id == current_user.id)
        .order_by(UserCategoryPreference.priority, UserCategoryPreference.is_preferred.desc())
    )
    result = await db.execute(stmt)
    preferences = result.scalars().all()

    return [
        {
            "category_id": str(pref.category_id),
            "is_preferred": pref.is_preferred,
            "priority": pref.priority,
            "is_visible": pref.is_visible,
        }
        for pref in preferences
    ]

