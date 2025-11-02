"""Onboarding service for processing user onboarding."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.api.schemas.onboarding import (
    CategoryPreferenceResult,
    LifestyleProfile,
    OnboardingAnswersRequest,
    OnboardingResultResponse,
    ProfileType,
)
from myproject.db.models import Category, User, UserCategoryPreference
from myproject.services.profile_inference import (
    get_category_mapping_by_profile,
    get_preferred_currency,
    infer_financial_profile,
    infer_lifestyle_profile,
)


async def process_onboarding(
    db: AsyncSession,
    user: User,
    answers: OnboardingAnswersRequest,
) -> OnboardingResultResponse:
    """Process onboarding answers and assign profile and categories.

    Args:
        db: Database session.
        user: User to assign profile to.
        answers: Onboarding answers.

    Returns:
        Onboarding result with profile and category preferences.
    """
    # Infer profiles
    profile_type = infer_financial_profile(answers)
    lifestyle_profile = infer_lifestyle_profile(answers)
    preferred_currency = get_preferred_currency(answers)

    # Update user
    user.profile_type = profile_type.value
    user.onboarding_completed_at = datetime.now(timezone.utc)
    user.preferred_currency = preferred_currency

    # Get category mapping for the lifestyle profile
    category_mapping = get_category_mapping_by_profile(lifestyle_profile)

    # Get all global categories (user_id is NULL)
    stmt = select(Category).where(Category.user_id.is_(None))
    result = await db.execute(stmt)
    all_categories = result.scalars().all()

    # Create category preferences
    category_preferences = []
    assigned_category_ids = set()

    for category in all_categories:
        # Check if category name matches any in mapping
        category_info = None
        category_name_lower = category.name.lower()

        # Direct match
        for mapped_name, info in category_mapping.items():
            if mapped_name.lower() == category_name_lower:
                category_info = info
                break

        # If no direct match, check aliases
        if category_info is None:
            for alias_rel in category.aliases:
                alias_lower = alias_rel.alias.lower()
                for mapped_name, info in category_mapping.items():
                    if mapped_name.lower() == alias_lower:
                        category_info = info
                        break
                if category_info:
                    break

        # Default priority if not found in mapping
        if category_info is None:
            priority = 3
            is_preferred = False
        else:
            priority = category_info["priority"]
            is_preferred = category_info["is_preferred"]

        # Check if preference already exists
        existing_pref = await db.execute(
            select(UserCategoryPreference).where(
                UserCategoryPreference.user_id == user.id,
                UserCategoryPreference.category_id == category.id,
            )
        )
        existing_pref_obj = existing_pref.scalar_one_or_none()

        if existing_pref_obj:
            # Update existing
            existing_pref_obj.is_preferred = is_preferred
            existing_pref_obj.priority = priority
            existing_pref_obj.updated_at = datetime.now(timezone.utc)
            pref_obj = existing_pref_obj
        else:
            # Create new
            pref_obj = UserCategoryPreference(
                user_id=user.id,
                category_id=category.id,
                is_preferred=is_preferred,
                priority=priority,
                is_visible=True,
            )
            db.add(pref_obj)

        category_preferences.append(
            CategoryPreferenceResult(
                category_id=category.id,
                category_name=category.name,
                is_preferred=is_preferred,
                priority=priority,
            )
        )
        assigned_category_ids.add(category.id)

    # Commit changes
    await db.commit()
    await db.refresh(user)

    # Generate motivational message
    message = _generate_motivational_message(profile_type, lifestyle_profile, user.full_name)

    return OnboardingResultResponse(
        profile_type=profile_type,
        lifestyle_profile=lifestyle_profile,
        onboarding_completed_at=user.onboarding_completed_at,
        preferred_currency=preferred_currency,
        category_preferences=category_preferences,
        message=message,
    )


def _generate_motivational_message(
    profile_type: ProfileType,
    lifestyle_profile: LifestyleProfile,
    user_name: str,
) -> str:
    """Generate a motivational message based on profile."""
    messages = {
        ProfileType.CONTROLLER: f"Perfecto, {user_name} 💪 Te ayudaremos a organizar tus finanzas con precisión. Tu primera meta: tener control total de tu flujo de dinero este mes.",
        ProfileType.SAVER: f"Excelente, {user_name} 🎯 Juntos vamos a lograr tus metas de ahorro. Comencemos a rastrear cada gasto para maximizar tus ahorros.",
        ProfileType.EXPLORER: f"¡Bienvenido, {user_name}! 🌟 Empecemos a entender mejor tus hábitos de gasto. Con el tiempo verás patrones interesantes.",
        ProfileType.LAISSEZ_FAIRE: f"Hola {user_name} 😊 Trabajaremos en segundo plano para que no tengas que preocuparte. Solo relájate y déjanos hacer el trabajo.",
    }

    base_message = messages.get(profile_type, f"¡Bienvenido, {user_name}! 🎉 Empecemos a organizar tus finanzas.")

    # Add lifestyle-specific note
    lifestyle_notes = {
        LifestyleProfile.DIGITAL_TECH: " Hemos activado categorías para tus servicios digitales y suscripciones.",
        LifestyleProfile.PARENT_FAMILY: " Hemos preparado categorías especialmente para familias, como educación y salud familiar.",
        LifestyleProfile.STUDENT: " Hemos configurado categorías ideales para estudiantes, como materiales y transporte.",
    }

    note = lifestyle_notes.get(lifestyle_profile, "")
    return base_message + note

