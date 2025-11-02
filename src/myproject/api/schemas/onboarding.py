"""Onboarding schemas for user profile setup."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


# Enums for onboarding responses
class FinancialGoal(str, Enum):
    """Financial goal type."""

    CONTROL_EXPENSES = "controlar_gastos"
    SAVE_MORE = "ahorrar_mas"
    UNDERSTAND_EXPENSES = "saber_en_que_gasto"
    ALL_OF_THE_ABOVE = "todo_eso"


class MonthlyGoal(str, Enum):
    """Monthly financial goal."""

    SAVINGS = "ahorro"
    PAY_DEBT = "pagar_deuda"
    JUST_TRACK = "solo_controlar"
    NOT_SURE = "aun_no_se"


class ReviewFrequency(str, Enum):
    """Frequency of expense review."""

    DAILY = "diario"
    WEEKLY = "semanal"
    RARELY = "casi_nunca"
    MONTHLY = "mensual"


class PaymentMethodType(str, Enum):
    """Payment method types."""

    DEBIT = "debito"
    CREDIT = "credito"
    CASH = "efectivo"
    TRANSFER = "transferencias"
    DIGITAL_WALLET = "digital_wallets"


class ChildrenStatus(str, Enum):
    """Children status."""

    YES = "si"
    NO = "no"
    PLANNING = "planeando"


class WorkSituation(str, Enum):
    """Work situation."""

    OFFICE_EMPLOYEE = "empleado_oficina"
    REMOTE_WORK = "trabajo_remoto"
    FREELANCER = "freelancer"
    STUDENT = "estudiante"
    RETIRED = "jubilado"
    UNEMPLOYED = "desempleado"


class DigitalService(str, Enum):
    """Digital services."""

    STREAMING = "streaming"
    MUSIC = "musica"
    SOFTWARE = "software"
    CLOUD = "cloud"
    GAMING = "gaming"
    NONE = "ninguno"


class DeliveryService(str, Enum):
    """Delivery services."""

    RAPPI = "rappi"
    UBER_EATS = "uber_eats"
    GLOVO = "glovo"
    PEDIDOSYA = "pedidosya"
    FAST_FOOD = "comida_rapida"
    NONE = "no_uso"


class PetStatus(str, Enum):
    """Pet ownership status."""

    YES = "si"
    NO = "no"
    PLANNING = "planeando"


class PhysicalActivity(str, Enum):
    """Physical activity types."""

    GYM = "gimnasio"
    SPORTS = "deporte"
    YOGA_PILATES = "yoga_pilates"
    RUNNING = "running"
    NONE = "ninguno"


class HousingStatus(str, Enum):
    """Housing situation."""

    OWNER = "propietario"
    RENT = "alquilo"
    WITH_FAMILY = "vivo_con_familia"


class VehicleType(str, Enum):
    """Vehicle ownership."""

    CAR = "auto"
    MOTORCYCLE = "moto"
    BOTH = "ambos"
    NONE = "no"


class HouseholdSize(str, Enum):
    """Household size."""

    ALONE = "solo"
    COUPLE = "pareja"
    SMALL_FAMILY = "familia_pequena"
    LARGE_FAMILY = "familia_grande"


class EntertainmentType(str, Enum):
    """Entertainment preferences."""

    CINEMA = "cine"
    CONCERTS = "conciertos"
    RESTAURANTS = "restaurantes"
    TRAVEL = "viajes"
    HOBBIES = "hobbies"
    HOME = "hogar"


# Profile types
class ProfileType(str, Enum):
    """Financial profile type."""

    CONTROLLER = "controlador"
    SAVER = "ahorrador"
    EXPLORER = "explorador"
    LAISSEZ_FAIRE = "laissez_faire"


class LifestyleProfile(str, Enum):
    """Lifestyle profile type."""

    DIGITAL_TECH = "digital_tech"
    PARENT_FAMILY = "padre_familia"
    STUDENT = "estudiante"
    OFFICE_EMPLOYEE = "empleado_presencial"
    FREELANCER = "freelancer"
    RETIRED = "jubilado"
    BASIC = "basico"


# Request/Response schemas
class OnboardingQuestionResponse(BaseModel):
    """Response to a single onboarding question."""

    question_id: int = Field(..., description="Question identifier (1-14)")
    answer: (
        str
        | list[str]
        | FinancialGoal
        | MonthlyGoal
        | ReviewFrequency
        | PaymentMethodType
        | ChildrenStatus
        | WorkSituation
        | DigitalService
        | DeliveryService
        | PetStatus
        | PhysicalActivity
        | HousingStatus
        | VehicleType
        | HouseholdSize
        | EntertainmentType
    ) = Field(..., description="Answer(s) to the question")


class OnboardingAnswersRequest(BaseModel):
    """Request with all onboarding answers."""

    question_1_financial_goal: FinancialGoal = Field(..., description="What is your main financial goal?")
    question_2_monthly_goal: MonthlyGoal = Field(..., description="Do you have financial goals this month?")
    question_3_review_frequency: ReviewFrequency = Field(..., description="How often do you review expenses?")
    question_4_payment_methods: list[PaymentMethodType] = Field(..., description="Payment methods you use")
    question_5_children: ChildrenStatus = Field(..., description="Do you have children?")
    question_6_work_situation: WorkSituation = Field(..., description="Work situation")
    question_7_digital_services: list[DigitalService] = Field(default=[], description="Digital services you use")
    question_8_delivery_services: list[DeliveryService] = Field(
        default=[], description="Delivery services you use"
    )
    question_9_pets: PetStatus = Field(..., description="Do you have pets?")
    question_10_physical_activity: list[PhysicalActivity] = Field(
        default=[], description="Physical activities you practice"
    )
    question_11_housing: HousingStatus = Field(..., description="Housing situation")
    question_12_vehicle: VehicleType = Field(..., description="Vehicle ownership")
    question_13_household_size: HouseholdSize = Field(..., description="Household size")
    question_14_entertainment: list[EntertainmentType] = Field(
        default=[], description="Entertainment preferences"
    )


class CategoryPreferenceResult(BaseModel):
    """Category preference assignment result."""

    category_id: UUID
    category_name: str
    is_preferred: bool
    priority: int


class OnboardingResultResponse(BaseModel):
    """Response after completing onboarding."""

    profile_type: ProfileType = Field(..., description="Financial profile assigned")
    lifestyle_profile: LifestyleProfile = Field(..., description="Lifestyle profile assigned")
    onboarding_completed_at: datetime
    preferred_currency: str | None = None
    category_preferences: list[CategoryPreferenceResult] = Field(
        ..., description="Category preferences assigned"
    )
    message: str | None = Field(None, description="Motivational message from the app")


class OnboardingQuestionResponse(BaseModel):
    """Response for a single onboarding question."""

    id: UUID
    question_number: int
    page_number: int
    order_in_page: int
    question_text: str
    question_type: str  # "single" or "multiple"
    field_name: str
    options: dict | None = None
    is_required: bool
    help_text: str | None = None
    answer_value: dict | None = None  # User's answer if already answered


class OnboardingPageResponse(BaseModel):
    """Response for a page of onboarding questions."""

    page_number: int
    total_pages: int
    questions: list[OnboardingQuestionResponse]
    is_completed: bool = Field(False, description="Whether all required questions on this page are answered")


class OnboardingStatusResponse(BaseModel):
    """Response for onboarding status check."""

    is_completed: bool
    onboarding_completed_at: datetime | None = None
    profile_type: ProfileType | None = None
    lifestyle_profile: LifestyleProfile | None = None
    current_page: int = Field(1, description="Current page number (1-4)")
    total_pages: int = Field(4, description="Total number of pages")
    questions_answered: int = Field(0, description="Number of questions answered so far")

