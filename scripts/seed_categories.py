"""Seed database with default categories and aliases in Spanish."""

import asyncio
from datetime import datetime

from myproject.db.models import Category, CategoryAlias
from myproject.db.session import async_session_maker


# Default categories structure
DEFAULT_CATEGORIES = {
    "Comida": {
        "kind": "expense",
        "color": "#FF6B6B",
        "icon": "🍽️",
        "children": {
            "Restaurantes": {"color": "#FF5252", "icon": "🍴"},
            "Supermercado": {"color": "#FF7043", "icon": "🛒"},
            "Delivery": {"color": "#FF8A65", "icon": "🚚"},
            "Cafetería": {"color": "#FFAB91", "icon": "☕"},
            "Bar": {"color": "#FFCCBC", "icon": "🍺"},
        },
    },
    "Transporte": {
        "kind": "expense",
        "color": "#4ECDC4",
        "icon": "🚗",
        "children": {
            "Taxi/Uber": {"color": "#26C6DA", "icon": "🚕"},
            "Gasolina": {"color": "#00ACC1", "icon": "⛽"},
            "Estacionamiento": {"color": "#0097A7", "icon": "🅿️"},
            "Pasajes": {"color": "#00838F", "icon": "🚌"},
            "Mantenimiento": {"color": "#006064", "icon": "🔧"},
        },
    },
    "Entretenimiento": {
        "kind": "expense",
        "color": "#95E1D3",
        "icon": "🎮",
        "children": {
            "Streaming": {"color": "#80DEEA", "icon": "📺"},
            "Cine": {"color": "#4DD0E1", "icon": "🎬"},
            "Eventos": {"color": "#26C6DA", "icon": "🎫"},
            "Hobbies": {"color": "#00BCD4", "icon": "🎨"},
        },
    },
    "Servicios": {
        "kind": "expense",
        "color": "#FFD93D",
        "icon": "💡",
        "children": {
            "Luz": {"color": "#FFEB3B", "icon": "💡"},
            "Agua": {"color": "#FFF59D", "icon": "💧"},
            "Internet": {"color": "#FFF176", "icon": "🌐"},
            "Teléfono": {"color": "#FFEE58", "icon": "📱"},
            "Gas": {"color": "#FFEB3B", "icon": "🔥"},
        },
    },
    "Salud": {
        "kind": "expense",
        "color": "#6BCF7F",
        "icon": "🏥",
        "children": {
            "Medicinas": {"color": "#81C784", "icon": "💊"},
            "Doctor": {"color": "#66BB6A", "icon": "👨‍⚕️"},
            "Gym": {"color": "#4CAF50", "icon": "💪"},
            "Seguro": {"color": "#43A047", "icon": "🛡️"},
        },
    },
    "Compras": {
        "kind": "expense",
        "color": "#C77DFF",
        "icon": "🛍️",
        "children": {
            "Ropa": {"color": "#E0AAFF", "icon": "👕"},
            "Electrónica": {"color": "#C77DFF", "icon": "📱"},
            "Casa": {"color": "#BDB2FF", "icon": "🏠"},
            "Personal": {"color": "#A0C4FF", "icon": "🧴"},
        },
    },
    "Educación": {
        "kind": "expense",
        "color": "#F4A261",
        "icon": "📚",
        "children": {
            "Cursos": {"color": "#E76F51", "icon": "🎓"},
            "Libros": {"color": "#F4A261", "icon": "📖"},
            "Materiales": {"color": "#E9C46A", "icon": "✏️"},
        },
    },
    "Ingresos": {
        "kind": "income",
        "color": "#38A169",
        "icon": "💰",
        "children": {
            "Salario": {"color": "#48BB78", "icon": "💵"},
            "Freelance": {"color": "#4FD1C5", "icon": "💻"},
            "Inversiones": {"color": "#38B2AC", "icon": "📈"},
            "Otros": {"color": "#319795", "icon": "💸"},
        },
    },
    "Otros Gastos": {
        "kind": "expense",
        "color": "#A0AEC0",
        "icon": "📦",
        "children": {},
    },
}

# Category aliases for intelligent matching
CATEGORY_ALIASES = {
    # Comida - Restaurantes
    "Comida > Restaurantes": [
        "restaurante",
        "cena",
        "almuerzo",
        "desayuno",
        "comida",
        "comer",
        "pollo a la brasa",
        "ceviche",
        "pizza",
        "hamburguesa",
        "sushi",
        "chifa",
        "menu",
        "menú",
        "pardo's",
        "pardos",
        "kfc",
        "burger king",
        "mcdonald's",
        "bembos",
    ],
    # Comida - Delivery
    "Comida > Delivery": [
        "delivery",
        "rappi",
        "pedidosya",
        "uber eats",
        "domicilio",
    ],
    # Comida - Supermercado
    "Comida > Supermercado": [
        "supermercado",
        "mercado",
        "bodega",
        "compras",
        "viveres",
        "víveres",
        "plaza vea",
        "wong",
        "metro",
        "tottus",
    ],
    # Comida - Cafetería
    "Comida > Cafetería": [
        "cafe",
        "café",
        "cafeteria",
        "cafetería",
        "starbucks",
        "juan valdez",
        "desayuno",
    ],
    # Comida - Bar
    "Comida > Bar": [
        "bar",
        "cerveza",
        "tragos",
        "copas",
        "drinks",
    ],
    # Transporte - Taxi/Uber
    "Transporte > Taxi/Uber": [
        "uber",
        "taxi",
        "cabify",
        "didi",
        "beat",
        "viaje",
        "transporte",
    ],
    # Transporte - Gasolina
    "Transporte > Gasolina": [
        "gasolina",
        "combustible",
        "grifo",
        "gas",
        "tanquear",
        "primax",
        "repsol",
        "petroperú",
    ],
    # Transporte - Estacionamiento
    "Transporte > Estacionamiento": [
        "estacionamiento",
        "parking",
        "parqueo",
    ],
    # Transporte - Pasajes
    "Transporte > Pasajes": [
        "pasaje",
        "pasajes",
        "bus",
        "metro",
        "combi",
        "colectivo",
        "tren",
    ],
    # Entretenimiento - Streaming
    "Entretenimiento > Streaming": [
        "netflix",
        "spotify",
        "amazon prime",
        "disney",
        "disney+",
        "hbo",
        "youtube premium",
        "streaming",
    ],
    # Entretenimiento - Cine
    "Entretenimiento > Cine": [
        "cine",
        "pelicula",
        "película",
        "cinemark",
        "cineplanet",
    ],
    # Servicios - Luz
    "Servicios > Luz": [
        "luz",
        "electricidad",
        "enel",
    ],
    # Servicios - Agua
    "Servicios > Agua": [
        "agua",
        "sedapal",
    ],
    # Servicios - Internet
    "Servicios > Internet": [
        "internet",
        "wifi",
        "movistar",
        "claro",
    ],
    # Servicios - Teléfono
    "Servicios > Teléfono": [
        "telefono",
        "teléfono",
        "celular",
        "movil",
        "móvil",
        "recargas",
        "plan",
    ],
    # Salud - Medicinas
    "Salud > Medicinas": [
        "medicina",
        "medicinas",
        "farmacia",
        "pastillas",
        "remedios",
        "inkafarma",
        "mifarma",
    ],
    # Salud - Doctor
    "Salud > Doctor": [
        "doctor",
        "médico",
        "consulta",
        "cita medica",
        "clinica",
        "clínica",
        "hospital",
    ],
    # Salud - Gym
    "Salud > Gym": [
        "gym",
        "gimnasio",
        "fitness",
        "entrenamiento",
    ],
    # Compras - Ropa
    "Compras > Ropa": [
        "ropa",
        "zapatillas",
        "zapatos",
        "polo",
        "pantalon",
        "pantalón",
        "camisa",
    ],
    # Compras - Electrónica
    "Compras > Electrónica": [
        "electronica",
        "electrónica",
        "celular",
        "laptop",
        "tablet",
        "auriculares",
    ],
    # Educación - Cursos
    "Educación > Cursos": [
        "curso",
        "cursos",
        "platzi",
        "udemy",
        "coursera",
        "capacitacion",
        "capacitación",
    ],
    # Ingresos - Salario
    "Ingresos > Salario": [
        "salario",
        "sueldo",
        "pago",
        "nomina",
        "nómina",
    ],
    # Ingresos - Freelance
    "Ingresos > Freelance": [
        "freelance",
        "proyecto",
        "trabajo independiente",
    ],
}


async def seed_categories_for_user(user_id: str) -> None:
    """Seed categories and aliases for a specific user.
    
    Args:
        user_id: User UUID as string.
    """
    async with async_session_maker() as session:
        print(f"Creating categories for user {user_id}...")
        
        category_map = {}  # To store created categories for parent-child relationships
        
        # Create parent categories
        for cat_name, cat_data in DEFAULT_CATEGORIES.items():
            category = Category(
                user_id=user_id,
                name=cat_name,
                kind=cat_data["kind"],
                color=cat_data.get("color"),
                icon=cat_data.get("icon"),
            )
            session.add(category)
            await session.flush()
            category_map[cat_name] = category
            print(f"  ✅ Created category: {cat_name}")
            
            # Create children categories
            for child_name, child_data in cat_data.get("children", {}).items():
                child_category = Category(
                    user_id=user_id,
                    parent_id=category.id,
                    name=child_name,
                    kind=cat_data["kind"],
                    color=child_data.get("color"),
                    icon=child_data.get("icon"),
                )
                session.add(child_category)
                await session.flush()
                category_map[f"{cat_name} > {child_name}"] = child_category
                print(f"    ✅ Created subcategory: {cat_name} > {child_name}")
        
        # Create category aliases
        print("\nCreating category aliases...")
        alias_count = 0
        
        for category_path, aliases in CATEGORY_ALIASES.items():
            if category_path in category_map:
                category = category_map[category_path]
                
                for alias in aliases:
                    category_alias = CategoryAlias(
                        user_id=user_id,
                        alias=alias,
                        category_id=category.id,
                    )
                    session.add(category_alias)
                    alias_count += 1
        
        await session.commit()
        print(f"  ✅ Created {alias_count} category aliases")
        print(f"\n✅ Seeded {len(category_map)} categories successfully!")


async def seed_global_aliases() -> None:
    """Seed global category aliases (user_id = NULL).
    
    These are available for all users for initial matching.
    """
    async with async_session_maker() as session:
        print("Creating global category aliases...")
        
        # Note: These require categories to exist first
        # This is mainly for future use or common patterns
        
        print("  ℹ️  Global aliases require existing categories")
        print("  ℹ️  Run seed_categories_for_user first")


async def main() -> None:
    """Main function."""
    print("=" * 60)
    print("SEED CATEGORIES AND ALIASES")
    print("=" * 60)
    print()
    print("⚠️  This script requires a user_id")
    print("⚠️  Run this after creating a user via API or init_db.py")
    print()
    print("Usage:")
    print('  poetry run python -c "')
    print("    import asyncio")
    print("    from scripts.seed_categories import seed_categories_for_user")
    print('    asyncio.run(seed_categories_for_user(\'YOUR_USER_ID\'))"')
    print()
    print("Or import and use in your code:")
    print("  from scripts.seed_categories import seed_categories_for_user")
    print("  await seed_categories_for_user(user.id)")
    print()
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

