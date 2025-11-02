"""Mapper: Domain Category Entity <-> SQLAlchemy Category Model."""

from myproject.db.models import Category as CategoryModel
from myproject.domain.entities.category import CategoryEntity


class CategoryMapper:
    """Maps between CategoryEntity (domain) and CategoryModel (SQLAlchemy)."""

    @staticmethod
    def to_domain(model: CategoryModel) -> CategoryEntity:
        """Convert SQLAlchemy model to domain entity."""
        return CategoryEntity(
            id=model.id,
            user_id=model.user_id,
            parent_id=model.parent_id,
            name=model.name,
            kind=model.kind,
            color=model.color,
            icon=model.icon,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: CategoryEntity) -> CategoryModel:
        """Convert domain entity to SQLAlchemy model."""
        return CategoryModel(
            id=entity.id,
            user_id=entity.user_id,
            parent_id=entity.parent_id,
            name=entity.name,
            kind=entity.kind,
            color=entity.color,
            icon=entity.icon,
            created_at=entity.created_at,
        )
