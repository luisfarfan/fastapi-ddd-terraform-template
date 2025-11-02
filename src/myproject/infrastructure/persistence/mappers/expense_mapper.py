"""Mapper: Domain Expense Entity <-> SQLAlchemy Expense Model."""

from decimal import Decimal

from myproject.db.models import Expense as ExpenseModel
from myproject.domain.entities.expense import ExpenseEntity
from myproject.domain.value_objects.money import Money


class ExpenseMapper:
    """Maps between ExpenseEntity (domain) and ExpenseModel (SQLAlchemy).

    This is the bridge between domain and infrastructure.
    Domain knows nothing about SQLAlchemy.
    """

    @staticmethod
    def to_domain(model: ExpenseModel) -> ExpenseEntity:
        """Convert SQLAlchemy model to domain entity.

        Args:
            model: SQLAlchemy ExpenseModel.

        Returns:
            Domain ExpenseEntity.
        """
        money = Money(
            amount=Decimal(str(model.amount)),
            currency=model.currency,
        )

        return ExpenseEntity(
            id=model.id,
            user_id=model.user_id,
            money=money,
            title=model.title or "",
            notes=model.notes,
            spent_at=model.spent_at,
            category_id=model.category_id,
            merchant_id=model.merchant_id,
            payment_method_id=model.payment_method_id,
            raw_text=model.raw_text,
            nlp_confidence=model.nlp_confidence,
            needs_review=model.needs_review,
            source=model.source or "manual",
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: ExpenseEntity) -> ExpenseModel:
        """Convert domain entity to SQLAlchemy model.

        Args:
            entity: Domain ExpenseEntity.

        Returns:
            SQLAlchemy ExpenseModel.
        """
        return ExpenseModel(
            id=entity.id,
            user_id=entity.user_id,
            amount=entity.money.amount,
            currency=entity.money.currency,
            spent_at=entity.spent_at,
            title=entity.title,
            notes=entity.notes,
            category_id=entity.category_id,
            merchant_id=entity.merchant_id,
            payment_method_id=entity.payment_method_id,
            raw_text=entity.raw_text,
            nlp_confidence=entity.nlp_confidence,
            needs_review=entity.needs_review,
            source=entity.source,
            created_at=entity.created_at,
        )

    @staticmethod
    def update_model_from_entity(model: ExpenseModel, entity: ExpenseEntity) -> None:
        """Update existing SQLAlchemy model from domain entity.

        Args:
            model: Existing SQLAlchemy model to update.
            entity: Domain entity with new data.
        """
        model.amount = entity.money.amount
        model.currency = entity.money.currency
        model.spent_at = entity.spent_at
        model.title = entity.title
        model.notes = entity.notes
        model.category_id = entity.category_id
        model.merchant_id = entity.merchant_id
        model.payment_method_id = entity.payment_method_id
        model.raw_text = entity.raw_text
        model.nlp_confidence = entity.nlp_confidence
        model.needs_review = entity.needs_review
