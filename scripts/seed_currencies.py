"""Seed currencies into the database."""

import asyncio
import json

from sqlalchemy import select

from myproject.db.models import Currency
from myproject.db.session import async_session_maker


async def seed_currencies() -> None:
    """Seed currencies with Peruvian slang keywords."""

    currencies_data = [
        {
            "code": "PEN",
            "name": "Sol Peruano",
            "symbol": "S/",
            "decimal_places": 2,
            "keywords": json.dumps([
                # Standard
                "soles", "sol", "S/", "PEN",
                # Peruvian slang
                "lucas", "luca", "palos", "palo",
                "fierros", "fierro",
                "gambas", "gamba",
                "cocos", "coco",
                # Regional variations
                "solcitos", "solcito",
            ]),
        },
        {
            "code": "USD",
            "name": "Dólar Estadounidense",
            "symbol": "$",
            "decimal_places": 2,
            "keywords": json.dumps([
                # Standard
                "dolares", "dolar", "dólares", "dólar",
                "$", "USD", "dollars", "dollar",
                # Slang
                "verdes", "verde",
                "morlacos", "morlaco",
                "trumps", "trump",
            ]),
        },
        {
            "code": "EUR",
            "name": "Euro",
            "symbol": "€",
            "decimal_places": 2,
            "keywords": json.dumps([
                "euros", "euro", "€", "EUR",
            ]),
        },
        {
            "code": "CLP",
            "name": "Peso Chileno",
            "symbol": "$",
            "decimal_places": 0,
            "keywords": json.dumps([
                "pesos chilenos", "peso chileno", "CLP",
                "lukas chilenas", "luka chilena",
            ]),
        },
        {
            "code": "ARS",
            "name": "Peso Argentino",
            "symbol": "$",
            "decimal_places": 2,
            "keywords": json.dumps([
                "pesos argentinos", "peso argentino", "ARS",
                "mangos", "mango",
            ]),
        },
        {
            "code": "BRL",
            "name": "Real Brasileño",
            "symbol": "R$",
            "decimal_places": 2,
            "keywords": json.dumps([
                "reales", "real", "BRL", "R$",
            ]),
        },
    ]

    async with async_session_maker() as session:
        for currency_data in currencies_data:
            # Check if currency already exists
            stmt = select(Currency).where(Currency.code == currency_data["code"])
            result = await session.execute(stmt)
            existing = result.scalar_one_or_none()

            if existing:
                print(f"✅ Currency {currency_data['code']} already exists, skipping...")
                continue

            # Create new currency
            currency = Currency(**currency_data)
            session.add(currency)
            print(f"✅ Created currency: {currency_data['code']} - {currency_data['name']}")

        await session.commit()
        print(f"\n🎉 Successfully seeded {len(currencies_data)} currencies!")


if __name__ == "__main__":
    asyncio.run(seed_currencies())

