"""Initialize database with sample data."""

import asyncio
from datetime import datetime, timedelta
from decimal import Decimal

from passlib.context import CryptContext

from luppa.db.models import (
    Category,
    Expense,
    Merchant,
    PaymentMethod,
    Tag,
    User,
)
from luppa.db.session import async_session_maker

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def init_sample_data() -> None:
    """Initialize database with sample data."""
    async with async_session_maker() as session:
        print("Creating sample user...")
        
        # Create user
        user = User(
            email="demo@luppa.local",
            password_hash=pwd_context.hash("demo123"),
            full_name="Demo User",
            is_active=True,
        )
        session.add(user)
        await session.flush()  # Flush to get the user ID
        
        print(f"Created user: {user.email}")
        
        # Create categories
        print("Creating categories...")
        food_category = Category(
            user_id=user.id,
            name="Comida",
            kind="expense",
            color="#FF6B6B",
            icon="🍽️",
        )
        transport_category = Category(
            user_id=user.id,
            name="Transporte",
            kind="expense",
            color="#4ECDC4",
            icon="🚗",
        )
        entertainment_category = Category(
            user_id=user.id,
            name="Entretenimiento",
            kind="expense",
            color="#95E1D3",
            icon="🎮",
        )
        income_category = Category(
            user_id=user.id,
            name="Salario",
            kind="income",
            color="#38A169",
            icon="💰",
        )
        
        session.add_all([food_category, transport_category, entertainment_category, income_category])
        await session.flush()
        
        # Create subcategories
        restaurant = Category(
            user_id=user.id,
            parent_id=food_category.id,
            name="Restaurantes",
            kind="expense",
            color="#FF6B6B",
            icon="🍴",
        )
        groceries = Category(
            user_id=user.id,
            parent_id=food_category.id,
            name="Supermercado",
            kind="expense",
            color="#FF6B6B",
            icon="🛒",
        )
        
        session.add_all([restaurant, groceries])
        await session.flush()
        
        print(f"Created {6} categories")
        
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

