"""Profile inference service for onboarding."""

from typing import Any

from myproject.api.schemas.onboarding import (
    LifestyleProfile,
    OnboardingAnswersRequest,
    PaymentMethodType,
    ProfileType,
)


def infer_financial_profile(answers: OnboardingAnswersRequest) -> ProfileType:
    """Infer financial profile from question 1."""
    mapping = {
        "controlar_gastos": ProfileType.CONTROLLER,
        "ahorrar_mas": ProfileType.SAVER,
        "saber_en_que_gasto": ProfileType.EXPLORER,
        "todo_eso": ProfileType.CONTROLLER,
    }
    return mapping.get(answers.question_1_financial_goal.value, ProfileType.EXPLORER)


def infer_lifestyle_profile(answers: OnboardingAnswersRequest) -> LifestyleProfile:
    """Infer lifestyle profile from all answers."""

    # Score each profile based on answers
    scores: dict[LifestyleProfile, int] = {
        LifestyleProfile.DIGITAL_TECH: 0,
        LifestyleProfile.PARENT_FAMILY: 0,
        LifestyleProfile.STUDENT: 0,
        LifestyleProfile.OFFICE_EMPLOYEE: 0,
        LifestyleProfile.FREELANCER: 0,
        LifestyleProfile.RETIRED: 0,
        LifestyleProfile.BASIC: 0,
    }

    # Question 6: Work situation (strong indicator)
    work_situation = answers.question_6_work_situation.value
    if work_situation == "estudiante":
        scores[LifestyleProfile.STUDENT] += 10
    elif work_situation == "trabajo_remoto":
        scores[LifestyleProfile.DIGITAL_TECH] += 8
        scores[LifestyleProfile.FREELANCER] += 3
    elif work_situation == "freelancer":
        scores[LifestyleProfile.FREELANCER] += 10
    elif work_situation == "empleado_oficina":
        scores[LifestyleProfile.OFFICE_EMPLOYEE] += 8
    elif work_situation == "jubilado":
        scores[LifestyleProfile.RETIRED] += 10

    # Question 5: Children (strong indicator for family profile)
    if answers.question_5_children.value == "si":
        scores[LifestyleProfile.PARENT_FAMILY] += 10
    elif answers.question_5_children.value == "planeando":
        scores[LifestyleProfile.PARENT_FAMILY] += 3

    # Question 13: Household size (family indicator)
    household = answers.question_13_household_size.value
    if household in ["familia_pequena", "familia_grande"]:
        scores[LifestyleProfile.PARENT_FAMILY] += 5

    # Question 7: Digital services (tech indicator)
    digital_services = [s.value for s in answers.question_7_digital_services]
    if len(digital_services) >= 3 and "ninguno" not in digital_services:
        scores[LifestyleProfile.DIGITAL_TECH] += 8
    elif len(digital_services) >= 2:
        scores[LifestyleProfile.DIGITAL_TECH] += 4

    # Question 8: Delivery services (tech/digital lifestyle)
    delivery_services = [s.value for s in answers.question_8_delivery_services]
    if len(delivery_services) >= 2 and "no_uso" not in delivery_services:
        scores[LifestyleProfile.DIGITAL_TECH] += 5

    # Question 4: Payment methods (tech indicator)
    payment_methods = [p.value for p in answers.question_4_payment_methods]
    if PaymentMethodType.DIGITAL_WALLET.value in payment_methods:
        scores[LifestyleProfile.DIGITAL_TECH] += 3

    # Question 11: Housing (family/independent indicator)
    if answers.question_11_housing.value == "alquilo" and work_situation == "trabajo_remoto":
        scores[LifestyleProfile.DIGITAL_TECH] += 3

    # Question 12: Vehicle (office employee indicator)
    if answers.question_12_vehicle.value != "no" and work_situation == "empleado_oficina":
        scores[LifestyleProfile.OFFICE_EMPLOYEE] += 3

    # Find the profile with highest score
    max_score = max(scores.values())
    if max_score == 0:
        return LifestyleProfile.BASIC

    # Get profile with highest score
    for profile, score in scores.items():
        if score == max_score:
            return profile

    return LifestyleProfile.BASIC


def get_preferred_currency(answers: OnboardingAnswersRequest) -> str:
    """Get preferred currency (defaults to PEN for now)."""
    # TODO: Add currency detection logic based on answers
    return "PEN"


def get_category_mapping_by_profile(
    lifestyle_profile: LifestyleProfile,
) -> dict[str, dict[str, Any]]:
    """Get category priority mapping based on lifestyle profile.

    Returns a dict with category names/aliases as keys and priority info as values.
    Priority: 1 = high (preferred), 2 = medium, 3 = low (less visible)
    """
    # Base mapping - all profiles get basic categories
    base_categories = {
        "Supermercado": {"priority": 1, "is_preferred": True},
        "Comida": {"priority": 1, "is_preferred": True},
        "Servicios": {"priority": 1, "is_preferred": True},
        "Transporte": {"priority": 2, "is_preferred": True},
        "Salud": {"priority": 2, "is_preferred": True},
        "Ropa": {"priority": 2, "is_preferred": False},
    }

    profile_mappings = {
        LifestyleProfile.DIGITAL_TECH: {
            **base_categories,
            # Suscripciones Digitales - Raíz
            "Suscripciones Digitales": {"priority": 1, "is_preferred": True},
            # Streaming Video
            "Streaming Video": {"priority": 1, "is_preferred": True},
            "Netflix": {"priority": 1, "is_preferred": True},
            "Disney+": {"priority": 1, "is_preferred": True},
            "HBO Max": {"priority": 1, "is_preferred": True},
            "Amazon Prime Video": {"priority": 1, "is_preferred": True},
            "Apple TV+": {"priority": 1, "is_preferred": True},
            "YouTube Premium": {"priority": 1, "is_preferred": True},
            "Crunchyroll": {"priority": 1, "is_preferred": True},
            # Música
            "Música": {"priority": 1, "is_preferred": True},
            "Spotify": {"priority": 1, "is_preferred": True},
            "Apple Music": {"priority": 1, "is_preferred": True},
            "YouTube Music": {"priority": 1, "is_preferred": True},
            # Software y Productividad
            "Software y Productividad": {"priority": 1, "is_preferred": True},
            "Adobe Creative Cloud": {"priority": 1, "is_preferred": True},
            "Adobe Photoshop": {"priority": 1, "is_preferred": True},
            "Microsoft 365": {"priority": 1, "is_preferred": True},
            "Google Workspace": {"priority": 1, "is_preferred": True},
            "Notion": {"priority": 1, "is_preferred": True},
            "Figma": {"priority": 1, "is_preferred": True},
            "Linear": {"priority": 1, "is_preferred": True},
            "Raycast": {"priority": 1, "is_preferred": True},
            "Zoom": {"priority": 1, "is_preferred": True},
            "Slack": {"priority": 1, "is_preferred": True},
            "Todoist": {"priority": 1, "is_preferred": True},
            # Cloud Storage
            "Cloud Storage": {"priority": 1, "is_preferred": True},
            "iCloud": {"priority": 1, "is_preferred": True},
            "Google One": {"priority": 1, "is_preferred": True},
            "Dropbox": {"priority": 1, "is_preferred": True},
            # Gaming
            "Gaming": {"priority": 1, "is_preferred": True},
            "PlayStation Plus": {"priority": 1, "is_preferred": True},
            "Xbox Game Pass": {"priority": 1, "is_preferred": True},
            "Steam": {"priority": 1, "is_preferred": True},
            "Nintendo Switch Online": {"priority": 1, "is_preferred": True},
            # Desarrollo y DevOps
            "Desarrollo y DevOps": {"priority": 1, "is_preferred": True},
            "GitHub Copilot": {"priority": 1, "is_preferred": True},
            "AWS": {"priority": 1, "is_preferred": True},
            "Vercel": {"priority": 1, "is_preferred": True},
            # IA y Herramientas
            "IA y Herramientas": {"priority": 1, "is_preferred": True},
            "ChatGPT Plus": {"priority": 1, "is_preferred": True},
            "Claude Pro": {"priority": 1, "is_preferred": True},
            "Midjourney": {"priority": 1, "is_preferred": True},
            # Delivery (para comida)
            "Delivery": {"priority": 1, "is_preferred": True},
            "Rappi": {"priority": 1, "is_preferred": True},
            "Uber Eats": {"priority": 1, "is_preferred": True},
            "Glovo": {"priority": 1, "is_preferred": True},
            # Tech básico
            "Internet": {"priority": 1, "is_preferred": True},
            "Tecnología": {"priority": 1, "is_preferred": True},
            "Electrónica": {"priority": 1, "is_preferred": True},
            # Hidden categories
            "Educación": {"priority": 3, "is_preferred": False},
            "Salud infantil": {"priority": 3, "is_preferred": False},
            "Veterinaria": {"priority": 3, "is_preferred": False},
        },
        LifestyleProfile.PARENT_FAMILY: {
            **base_categories,
            # Education
            "Educación": {"priority": 1, "is_preferred": True},
            "Mensualidad colegio": {"priority": 1, "is_preferred": True},
            "Matrícula": {"priority": 1, "is_preferred": True},
            "Útiles escolares": {"priority": 1, "is_preferred": True},
            "Materiales escolares": {"priority": 1, "is_preferred": True},
            # Family entertainment
            "Entretenimiento familiar": {"priority": 1, "is_preferred": True},
            "Parques": {"priority": 1, "is_preferred": True},
            "Cine familiar": {"priority": 1, "is_preferred": True},
            "Juguetes": {"priority": 1, "is_preferred": True},
            # Health
            "Salud": {"priority": 1, "is_preferred": True},
            "Pediatra": {"priority": 1, "is_preferred": True},
            "Medicinas": {"priority": 1, "is_preferred": True},
            "Seguro médico": {"priority": 1, "is_preferred": True},
            # Supermarket (larger scale)
            "Supermercado": {"priority": 1, "is_preferred": True},
            # Services
            "Luz": {"priority": 1, "is_preferred": True},
            "Agua": {"priority": 1, "is_preferred": True},
            "Internet": {"priority": 1, "is_preferred": True},
            "Gas": {"priority": 1, "is_preferred": True},
            # Clothing (mainly for kids)
            "Ropa": {"priority": 1, "is_preferred": True},
            "Ropa niños": {"priority": 1, "is_preferred": True},
            # Activities
            "Actividades extraescolares": {"priority": 1, "is_preferred": True},
            # Transport
            "Transporte": {"priority": 1, "is_preferred": True},
            "Gasolina": {"priority": 1, "is_preferred": True},
            "Estacionamiento": {"priority": 1, "is_preferred": True},
            # Pets
            "Veterinaria": {"priority": 2, "is_preferred": True},
            "Comida mascotas": {"priority": 2, "is_preferred": True},
            # Hidden
            "Gaming": {"priority": 3, "is_preferred": False},
            "Bares": {"priority": 3, "is_preferred": False},
            "Software": {"priority": 3, "is_preferred": False},
        },
        LifestyleProfile.STUDENT: {
            **base_categories,
            "Educación": {"priority": 1, "is_preferred": True},
            "Matrícula": {"priority": 1, "is_preferred": True},
            "Mensualidad": {"priority": 1, "is_preferred": True},
            "Materiales": {"priority": 1, "is_preferred": True},
            "Cursos": {"priority": 1, "is_preferred": True},
            "Transporte": {"priority": 1, "is_preferred": True},
            "Pasajes": {"priority": 1, "is_preferred": True},
            "Uber": {"priority": 1, "is_preferred": True},
            "Taxi": {"priority": 1, "is_preferred": True},
            "Comida": {"priority": 1, "is_preferred": True},
            "Restaurantes": {"priority": 1, "is_preferred": True},
            "Delivery": {"priority": 1, "is_preferred": True},
            "Tecnología": {"priority": 1, "is_preferred": True},
            "Laptop": {"priority": 1, "is_preferred": True},
            "Software educativo": {"priority": 1, "is_preferred": True},
            "Entretenimiento": {"priority": 1, "is_preferred": True},
            "Streaming": {"priority": 1, "is_preferred": True},
            "Gaming": {"priority": 1, "is_preferred": True},
            "Cine": {"priority": 1, "is_preferred": True},
            "Ropa básica": {"priority": 2, "is_preferred": True},
            "Servicios básicos": {"priority": 2, "is_preferred": True},
            # Hidden
            "Mantenimiento hogar": {"priority": 3, "is_preferred": False},
            "Veterinaria": {"priority": 3, "is_preferred": False},
            "Educación hijos": {"priority": 3, "is_preferred": False},
        },
        LifestyleProfile.OFFICE_EMPLOYEE: {
            **base_categories,
            "Transporte": {"priority": 1, "is_preferred": True},
            "Gasolina": {"priority": 1, "is_preferred": True},
            "Estacionamiento": {"priority": 1, "is_preferred": True},
            "Mantenimiento": {"priority": 1, "is_preferred": True},
            "Comida fuera": {"priority": 1, "is_preferred": True},
            "Almuerzos": {"priority": 1, "is_preferred": True},
            "Restaurantes": {"priority": 1, "is_preferred": True},
            "Servicios": {"priority": 1, "is_preferred": True},
            "Luz": {"priority": 1, "is_preferred": True},
            "Agua": {"priority": 1, "is_preferred": True},
            "Internet": {"priority": 1, "is_preferred": True},
            "Supermercado": {"priority": 1, "is_preferred": True},
            "Alquiler": {"priority": 2, "is_preferred": True},
            "Mantenimiento": {"priority": 2, "is_preferred": True},
            "Ropa": {"priority": 2, "is_preferred": True},
            "Ropa profesional": {"priority": 2, "is_preferred": True},
            "Salud": {"priority": 2, "is_preferred": True},
            "Seguro médico": {"priority": 2, "is_preferred": True},
            "Doctor": {"priority": 2, "is_preferred": True},
            # Hidden
            "Streaming": {"priority": 3, "is_preferred": False},
            "Veterinaria": {"priority": 3, "is_preferred": False},
            "Educación": {"priority": 3, "is_preferred": False},
        },
        LifestyleProfile.FREELANCER: {
            **base_categories,
            "Tecnología": {"priority": 1, "is_preferred": True},
            "Software": {"priority": 1, "is_preferred": True},
            "Internet": {"priority": 1, "is_preferred": True},
            "Telecomunicaciones": {"priority": 1, "is_preferred": True},
            "Servicios": {"priority": 1, "is_preferred": True},
            "Transporte": {"priority": 2, "is_preferred": True},
            "Comida": {"priority": 2, "is_preferred": True},
            "Delivery": {"priority": 2, "is_preferred": True},
            "Restaurantes": {"priority": 2, "is_preferred": True},
            "Salud": {"priority": 2, "is_preferred": True},
            "Seguro independiente": {"priority": 2, "is_preferred": True},
            "Educación": {"priority": 1, "is_preferred": True},
            "Cursos": {"priority": 1, "is_preferred": True},
            "Certificaciones": {"priority": 1, "is_preferred": True},
            # Hidden
            "Veterinaria": {"priority": 3, "is_preferred": False},
            "Entretenimiento familiar": {"priority": 3, "is_preferred": False},
        },
        LifestyleProfile.RETIRED: {
            **base_categories,
            "Salud": {"priority": 1, "is_preferred": True},
            "Medicinas": {"priority": 1, "is_preferred": True},
            "Doctor": {"priority": 1, "is_preferred": True},
            "Seguro médico": {"priority": 1, "is_preferred": True},
            "Supermercado": {"priority": 1, "is_preferred": True},
            "Servicios": {"priority": 1, "is_preferred": True},
            "Transporte": {"priority": 2, "is_preferred": True},
            "Entretenimiento": {"priority": 1, "is_preferred": True},
            "Cine": {"priority": 1, "is_preferred": True},
            "Restaurantes": {"priority": 1, "is_preferred": True},
            "Viajes": {"priority": 1, "is_preferred": True},
            "Servicios hogar": {"priority": 2, "is_preferred": True},
            "Limpieza": {"priority": 2, "is_preferred": True},
            "Mantenimiento": {"priority": 2, "is_preferred": True},
            # Hidden
            "Educación": {"priority": 3, "is_preferred": False},
            "Tecnología": {"priority": 3, "is_preferred": False},
            "Gaming": {"priority": 3, "is_preferred": False},
        },
        LifestyleProfile.BASIC: {
            **base_categories,
            # All categories with priority 2 (medium visibility)
            "Entretenimiento": {"priority": 2, "is_preferred": False},
            "Educación": {"priority": 2, "is_preferred": False},
            "Tecnología": {"priority": 2, "is_preferred": False},
            "Veterinaria": {"priority": 2, "is_preferred": False},
        },
    }

    return profile_mappings.get(lifestyle_profile, profile_mappings[LifestyleProfile.BASIC])

