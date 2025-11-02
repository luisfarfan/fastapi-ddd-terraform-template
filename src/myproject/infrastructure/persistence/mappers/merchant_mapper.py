"""Mapper: Domain Merchant Entity <-> SQLAlchemy Merchant Model."""

from myproject.db.models import Merchant as MerchantModel
from myproject.domain.entities.merchant import MerchantEntity


class MerchantMapper:
    """Maps between MerchantEntity (domain) and MerchantModel (SQLAlchemy)."""

    @staticmethod
    def to_domain(model: MerchantModel) -> MerchantEntity:
        """Convert SQLAlchemy model to domain entity."""
        return MerchantEntity(
            id=model.id,
            user_id=model.user_id,
            display_name=model.display_name,
            normalized_name=model.normalized_name,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: MerchantEntity) -> MerchantModel:
        """Convert domain entity to SQLAlchemy model."""
        return MerchantModel(
            id=entity.id,
            user_id=entity.user_id,
            display_name=entity.display_name,
            normalized_name=entity.normalized_name,
            created_at=entity.created_at,
        )
