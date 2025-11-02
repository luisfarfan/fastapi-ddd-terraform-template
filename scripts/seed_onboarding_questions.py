"""Seed database with onboarding questions organized in pages."""

import asyncio

from myproject.db.models import OnboardingQuestion
from myproject.db.session import async_session_maker


# Onboarding questions organized in 4 pages
ONBOARDING_QUESTIONS = [
    # Page 1: Objetivos y metas básicas (4 questions)
    {
        "question_number": 1,
        "page_number": 1,
        "order_in_page": 1,
        "question_text": "¿Cómo te gustaría que te ayude Luppa?",
        "question_type": "single",
        "field_name": "question_1_financial_goal",
        "options": {
            "controlar_gastos": "Quiero saber exactamente en qué gasto",
            "ahorrar_mas": "Quiero ahorrar más dinero",
            "saber_en_que_gasto": "Solo quiero entender mis gastos",
            "todo_eso": "Quiero control total (controlar, ahorrar y entender)",
        },
        "is_required": True,
        "help_text": "Esta pregunta ayuda a definir tu perfil financiero inicial",
    },
    {
        "question_number": 2,
        "page_number": 1,
        "order_in_page": 2,
        "question_text": "¿Tienes metas financieras este mes?",
        "question_type": "single",
        "field_name": "question_2_monthly_goal",
        "options": {
            "ahorro": "Quiero ahorrar X cantidad",
            "pagar_deuda": "Tengo deudas que quiero pagar",
            "solo_controlar": "Solo quiero llevar registro",
            "aun_no_se": "Aún no tengo metas definidas",
        },
        "is_required": True,
        "help_text": None,
    },
    {
        "question_number": 3,
        "page_number": 1,
        "order_in_page": 3,
        "question_text": "¿Con qué frecuencia revisas tus gastos?",
        "question_type": "single",
        "field_name": "question_3_review_frequency",
        "options": {
            "diario": "Todos los días",
            "semanal": "Una vez por semana",
            "casi_nunca": "Casi nunca, pero quiero empezar",
            "mensual": "Una vez al mes",
        },
        "is_required": True,
        "help_text": None,
    },
    {
        "question_number": 4,
        "page_number": 1,
        "order_in_page": 4,
        "question_text": "¿Qué método de pago usas más?",
        "question_type": "multiple",
        "field_name": "question_4_payment_methods",
        "options": {
            "debito": "Tarjeta de débito",
            "credito": "Tarjeta de crédito",
            "efectivo": "Efectivo",
            "transferencias": "Transferencias/Pago QR",
            "digital_wallets": "Billeteras digitales (Yape, Plin, etc.)",
        },
        "is_required": True,
        "help_text": "Puedes seleccionar múltiples opciones",
    },
    # Page 2: Situación personal y laboral (4 questions)
    {
        "question_number": 5,
        "page_number": 2,
        "order_in_page": 1,
        "question_text": "¿Tienes hijos?",
        "question_type": "single",
        "field_name": "question_5_children",
        "options": {
            "si": "Sí, tengo hijos",
            "no": "No tengo hijos",
            "planeando": "Estamos planeando tener",
        },
        "is_required": True,
        "help_text": None,
    },
    {
        "question_number": 6,
        "page_number": 2,
        "order_in_page": 2,
        "question_text": "¿Cuál es tu situación laboral?",
        "question_type": "single",
        "field_name": "question_6_work_situation",
        "options": {
            "empleado_oficina": "Empleado (oficina/presencial)",
            "trabajo_remoto": "Trabajo remoto/desde casa",
            "freelancer": "Freelancer/Independiente",
            "estudiante": "Estudiante",
            "jubilado": "Jubilado/Retirado",
            "desempleado": "Actualmente sin empleo",
        },
        "is_required": True,
        "help_text": None,
    },
    {
        "question_number": 9,
        "page_number": 2,
        "order_in_page": 3,
        "question_text": "¿Tienes mascotas?",
        "question_type": "single",
        "field_name": "question_9_pets",
        "options": {
            "si": "Sí, tengo mascotas",
            "no": "No tengo mascotas",
            "planeando": "Estoy pensando en adoptar",
        },
        "is_required": True,
        "help_text": None,
    },
    {
        "question_number": 13,
        "page_number": 2,
        "order_in_page": 4,
        "question_text": "¿Cuántas personas viven en tu hogar?",
        "question_type": "single",
        "field_name": "question_13_household_size",
        "options": {
            "solo": "Solo yo",
            "pareja": "Pareja (2 personas)",
            "familia_pequena": "Familia pequeña (3-4 personas)",
            "familia_grande": "Familia grande (5+ personas)",
        },
        "is_required": True,
        "help_text": None,
    },
    # Page 3: Servicios y tecnología (3 questions)
    {
        "question_number": 7,
        "page_number": 3,
        "order_in_page": 1,
        "question_text": "¿Qué tipo de servicios digitales usas?",
        "question_type": "multiple",
        "field_name": "question_7_digital_services",
        "options": {
            "streaming": "Streaming (Netflix, Disney+, etc.)",
            "musica": "Música (Spotify, YouTube Music)",
            "software": "Software/Suscripciones (Adobe, Office 365)",
            "cloud": "Almacenamiento en la nube (iCloud, Google Drive)",
            "gaming": "Videojuegos (Steam, PlayStation Plus)",
            "ninguno": "No uso servicios digitales de pago",
        },
        "is_required": False,
        "help_text": "Puedes seleccionar múltiples opciones",
    },
    {
        "question_number": 8,
        "page_number": 3,
        "order_in_page": 2,
        "question_text": "¿Usas servicios de delivery/comida rápida?",
        "question_type": "multiple",
        "field_name": "question_8_delivery_services",
        "options": {
            "rappi": "Rappi",
            "uber_eats": "Uber Eats",
            "glovo": "Glovo",
            "pedidosya": "PedidosYa",
            "comida_rapida": "Comida rápida presencial",
            "no_uso": "Casi nunca uso delivery",
        },
        "is_required": False,
        "help_text": "Puedes seleccionar múltiples opciones",
    },
    {
        "question_number": 10,
        "page_number": 3,
        "order_in_page": 3,
        "question_text": "¿Practicas algún deporte o actividad física?",
        "question_type": "multiple",
        "field_name": "question_10_physical_activity",
        "options": {
            "gimnasio": "Gimnasio",
            "deporte": "Deporte (fútbol, natación, etc.)",
            "yoga_pilates": "Yoga/Pilates",
            "running": "Running/Caminatas",
            "ninguno": "No hago actividad física regular",
        },
        "is_required": False,
        "help_text": "Puedes seleccionar múltiples opciones",
    },
    # Page 4: Vivienda, transporte y entretenimiento (3 questions)
    {
        "question_number": 11,
        "page_number": 4,
        "order_in_page": 1,
        "question_text": "¿Eres propietario o alquilas?",
        "question_type": "single",
        "field_name": "question_11_housing",
        "options": {
            "propietario": "Soy propietario",
            "alquilo": "Alquilo",
            "vivo_con_familia": "Vivo con mi familia",
        },
        "is_required": True,
        "help_text": None,
    },
    {
        "question_number": 12,
        "page_number": 4,
        "order_in_page": 2,
        "question_text": "¿Tienes vehículo propio?",
        "question_type": "single",
        "field_name": "question_12_vehicle",
        "options": {
            "auto": "Sí, tengo auto",
            "moto": "Sí, tengo moto",
            "ambos": "Tengo auto y moto",
            "no": "No tengo vehículo",
        },
        "is_required": True,
        "help_text": None,
    },
    {
        "question_number": 14,
        "page_number": 4,
        "order_in_page": 3,
        "question_text": "¿Qué tipo de entretenimiento prefieres?",
        "question_type": "multiple",
        "field_name": "question_14_entertainment",
        "options": {
            "cine": "Cine",
            "conciertos": "Conciertos/Eventos",
            "restaurantes": "Restaurantes/Salir a comer",
            "viajes": "Viajes/Turismo",
            "hobbies": "Hobbies/Actividades creativas",
            "hogar": "Prefiero quedarme en casa",
        },
        "is_required": False,
        "help_text": "Puedes seleccionar múltiples opciones",
    },
]


async def seed_onboarding_questions() -> None:
    """Seed onboarding questions into database."""
    async with async_session_maker() as session:
        # Check if questions already exist
        from sqlalchemy import select

        stmt = select(OnboardingQuestion).limit(1)
        result = await session.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing:
            print("⚠️  Onboarding questions already exist. Skipping seed.")
            return

        # Create all questions
        for question_data in ONBOARDING_QUESTIONS:
            question = OnboardingQuestion(**question_data)
            session.add(question)

        await session.commit()
        print(f"✅ Successfully seeded {len(ONBOARDING_QUESTIONS)} onboarding questions")
        print(f"   - Page 1: {sum(1 for q in ONBOARDING_QUESTIONS if q['page_number'] == 1)} questions")
        print(f"   - Page 2: {sum(1 for q in ONBOARDING_QUESTIONS if q['page_number'] == 2)} questions")
        print(f"   - Page 3: {sum(1 for q in ONBOARDING_QUESTIONS if q['page_number'] == 3)} questions")
        print(f"   - Page 4: {sum(1 for q in ONBOARDING_QUESTIONS if q['page_number'] == 4)} questions")


if __name__ == "__main__":
    asyncio.run(seed_onboarding_questions())

