"""Initialize database with sample data."""

import asyncio
from datetime import datetime, timedelta
from decimal import Decimal

from passlib.context import CryptContext

from myproject.db.models import (
    Expense,
    Merchant,
    PaymentMethod,
    Tag,
    User,
)
from myproject.db.session import async_session_maker
from scripts.seed_categories import seed_categories_for_user

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def init_sample_data() -> None:
    """Initialize database with sample data."""
    async with async_session_maker() as session:
        print("Creating sample user...")
        
        # Create user
        user = User(
            email="demo@myproject.local",
            password_hash=pwd_context.hash("demo123"),
            full_name="Demo User",
            is_active=True,
        )
        session.add(user)
        await session.flush()  # Flush to get the user ID
        
        print(f"Created user: {user.email}")
        
        # Commit user first so we can use the ID
        await session.commit()
        await session.refresh(user)
    
    # Seed categories using the dedicated script
    print("\nSeeding categories and aliases...")
    await seed_categories_for_user(str(user.id))
    
    # Continue with rest of sample data
    async with async_session_maker() as session:
        # Get the created categories
        from sqlalchemy import select
        from myproject.db.models import Category
        
        stmt = select(Category).where(
            Category.user_id == user.id,
            Category.name == "Comida",
        )
        result = await session.execute(stmt)
        food_category = result.scalar_one()
        
        stmt = select(Category).where(
            Category.user_id == user.id,
            Category.parent_id == food_category.id,
            Category.name == "Restaurantes",
        )
        result = await session.execute(stmt)
        restaurant = result.scalar_one_or_none()
        
        stmt = select(Category).where(
            Category.user_id == user.id,
            Category.parent_id == food_category.id,
            Category.name == "Supermercado",
        )
        result = await session.execute(stmt)
        groceries = result.scalar_one_or_none()
        
        stmt = select(Category).where(
            Category.user_id == user.id,
            Category.name.in_(["Ingresos", "Salario"]),
        )
        result = await session.execute(stmt)
        income_category = result.scalar_one_or_none()
        
        # Create tags
        print("Creating tags...")
        work_tag = Tag(user_id=user.id, name="Trabajo", color="#3182CE")
        personal_tag = Tag(user_id=user.id, name="Personal", color="#805AD5")
        urgent_tag = Tag(user_id=user.id, name="Urgente", color="#E53E3E")
        
        session.add_all([work_tag, personal_tag, urgent_tag])
        await session.flush()
        
        print(f"Created {3} tags")
        
        # Create payment methods
        print("Creating payment methods...")
        card = PaymentMethod(user_id=user.id, name="Tarjeta Débito", type="card")
        cash = PaymentMethod(user_id=user.id, name="Efectivo", type="cash")
        credit = PaymentMethod(user_id=user.id, name="Tarjeta Crédito", type="card")
        
        session.add_all([card, cash, credit])
        await session.flush()
        
        print(f"Created {3} payment methods")
        
        # Create merchants
        print("Creating merchants...")
        starbucks = Merchant(
            user_id=user.id,
            display_name="Starbucks",
            normalized_name="starbucks",
        )
        uber = Merchant(
            user_id=user.id,
            display_name="Uber",
            normalized_name="uber",
        )
        walmart = Merchant(
            user_id=user.id,
            display_name="Walmart",
            normalized_name="walmart",
        )
        
        session.add_all([starbucks, uber, walmart])
        await session.flush()
        
        print(f"Created {3} merchants")
        
        # Create expenses
        print("Creating sample expenses...")
        
        # Coffee expense
        coffee = Expense(
            user_id=user.id,
            category_id=food_category.id,
            payment_method_id=card.id,
            merchant_id=starbucks.id,
            amount=Decimal("-5.50"),
            currency="USD",
            spent_at=datetime.utcnow() - timedelta(days=1),
            title="Café matutino",
            source="manual",
        )
        
        # Uber expense
        ride = Expense(
            user_id=user.id,
            category_id=transport_category.id,
            payment_method_id=card.id,
            merchant_id=uber.id,
            amount=Decimal("-15.75"),
            currency="USD",
            spent_at=datetime.utcnow() - timedelta(days=2),
            title="Viaje al trabajo",
            source="manual",
        )
        
        # Groceries expense
        grocery = Expense(
            user_id=user.id,
            category_id=groceries.id,
            payment_method_id=cash.id,
            merchant_id=walmart.id,
            amount=Decimal("-87.32"),
            currency="USD",
            spent_at=datetime.utcnow() - timedelta(days=3),
            title="Compras del mes",
            notes="Frutas, verduras y productos básicos",
            source="manual",
        )
        
        # Income
        salary = Expense(
            user_id=user.id,
            category_id=income_category.id,
            amount=Decimal("3000.00"),  # Positive for income
            currency="USD",
            spent_at=datetime.utcnow() - timedelta(days=5),
            title="Salario mensual",
            source="manual",
        )
        
        session.add_all([coffee, ride, grocery, salary])
        await session.flush()
        
        # Add tags to expenses
        coffee.tags.append(work_tag)
        ride.tags.append(work_tag)
        grocery.tags.append(personal_tag)
        
        print(f"Created {4} expenses")
        
        await session.commit()
        
        print("\n✅ Sample data initialized successfully!")
        print(f"\nDemo user credentials:")
        print(f"  Email: {user.email}")
        print(f"  Password: demo123")


async def main() -> None:
    """Main function."""
    try:
        await init_sample_data()
    except Exception as e:
        print(f"\n❌ Error initializing sample data: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())

