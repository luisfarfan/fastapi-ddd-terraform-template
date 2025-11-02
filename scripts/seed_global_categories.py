"""Seed global categories and aliases (shared by all users)."""

import asyncio

from myproject.db.models import Category, CategoryAlias
from myproject.db.session import async_session_maker


# Global categories structure (user_id = NULL)
GLOBAL_CATEGORIES = {
    "Comida": {
        "kind": "expense",
        "color": "#FF6B6B",
        "icon": "🍽️",
        "children": {
            "Restaurantes": {
                "color": "#FF5252",
                "icon": "🍴",
                "children": {
                    "Restaurantes de Lujo": {"icon": "✨", "aliases": ["fine dining", "alta cocina", "astrid y gaston", "central", "maido"]},
                    "Pollo a la Brasa": {"icon": "🍗", "aliases": ["pollo a la brasa", "polleria", "pardos", "pardo's", "norky's", "roky's"]},
                    "Comida Rápida": {
                        "icon": "🍔",
                        "children": {
                            "Hamburguesas": {"icon": "🍔", "aliases": ["hamburguesa", "burger", "bembos", "burger king", "mcdonald's"]},
                            "Pizza": {"icon": "🍕", "aliases": ["pizza", "pizza hut", "dominos", "papa john's"]},
                            "Pollo Frito": {"icon": "🍗", "aliases": ["kfc", "popeyes", "pollo frito"]},
                        },
                    },
                    "Chifa": {"icon": "🥡", "aliases": ["chifa", "comida china", "arroz chaufa", "wantan"]},
                    "Cevichería": {"icon": "🐟", "aliases": ["ceviche", "cevicheria", "pescado", "mariscos"]},
                    "Comida Criolla": {"icon": "🇵🇪", "aliases": ["comida criolla", "aji de gallina", "lomo saltado", "anticuchos"]},
                },
            },
            "Supermercado": {
                "color": "#FF7043",
                "icon": "🛒",
                "aliases": ["supermercado", "mercado", "bodega", "viveres", "plaza vea", "wong", "metro", "tottus"],
            },
            "Delivery": {
                "color": "#FF8A65",
                "icon": "🚚",
                "aliases": ["delivery", "rappi", "pedidosya", "uber eats", "domicilio"],
            },
            "Cafetería": {
                "color": "#FFAB91",
                "icon": "☕",
                "aliases": ["cafe", "cafeteria", "starbucks", "juan valdez", "desayuno"],
            },
            "Bar": {
                "color": "#FFCCBC",
                "icon": "🍺",
                "aliases": ["bar", "cerveza", "tragos", "copas", "drinks"],
            },
            "Snacks": {
                "color": "#FFE0B2",
                "icon": "🍿",
                "children": {
                    "Galletas": {"icon": "🍪", "aliases": ["galletas", "oreo", "field", "soda", "galleta"]},
                    "Chocolates": {"icon": "🍫", "aliases": ["chocolate", "sublime", "snickers", "kit kat", "hershey"]},
                    "Dulces": {"icon": "🍬", "aliases": ["dulces", "caramelos", "chupete", "gomitas"]},
                    "Papas/Piqueos": {"icon": "🥔", "aliases": ["papas lays", "doritos", "pringles", "piqueo"]},
                },
            },
            "Bebidas": {
                "color": "#FFF9C4",
                "icon": "🥤",
                "children": {
                    "Gaseosas": {"icon": "🥤", "aliases": ["coca cola", "inka cola", "gaseosa", "pepsi", "sprite", "fanta"]},
                    "Jugos": {"icon": "🧃", "aliases": ["jugo", "frugos", "pulp", "zumo"]},
                    "Agua": {"icon": "💧", "aliases": ["agua", "san luis", "cielo", "san mateo"]},
                },
            },
        },
    },
    "Transporte": {
        "kind": "expense",
        "color": "#4ECDC4",
        "icon": "🚗",
        "children": {
            "Taxi/Uber": {
                "color": "#26C6DA",
                "icon": "🚕",
                "aliases": ["uber", "taxi", "cabify", "didi", "beat", "viaje", "transporte"],
            },
            "Gasolina": {
                "color": "#00ACC1",
                "icon": "⛽",
                "aliases": ["gasolina", "combustible", "grifo", "gas", "tanquear", "primax", "repsol", "petroperu"],
            },
            "Estacionamiento": {
                "color": "#0097A7",
                "icon": "🅿️",
                "aliases": ["estacionamiento", "parking", "parqueo", "cochera"],
            },
            "Pasajes": {
                "color": "#00838F",
                "icon": "🚌",
                "aliases": ["pasaje", "pasajes", "bus", "metro", "combi", "colectivo", "tren", "metropolitano"],
            },
            "Mantenimiento Vehículo": {
                "color": "#006064",
                "icon": "🔧",
                "aliases": ["mantenimiento", "mecanico", "taller", "cambio de aceite", "revision tecnica", "lavado"],
            },
        },
    },
    "Entretenimiento": {
        "kind": "expense",
        "color": "#95E1D3",
        "icon": "🎮",
        "children": {
            "Streaming": {
                "color": "#80DEEA",
                "icon": "📺",
                "aliases": ["netflix", "spotify", "amazon prime", "disney", "disney+", "hbo", "youtube premium", "streaming"],
            },
            "Cine": {
                "color": "#4DD0E1",
                "icon": "🎬",
                "aliases": ["cine", "pelicula", "cinemark", "cineplanet", "movie"],
            },
            "Eventos": {
                "color": "#26C6DA",
                "icon": "🎫",
                "aliases": ["evento", "concierto", "show", "teatro", "entrada", "ticket"],
            },
            "Videojuegos": {
                "color": "#00BCD4",
                "icon": "🎮",
                "aliases": ["videojuego", "playstation", "xbox", "nintendo", "steam", "juego"],
            },
            "Hobbies": {
                "color": "#00ACC1",
                "icon": "🎨",
                "aliases": ["hobby", "pasatiempo", "arte", "manualidades"],
            },
        },
    },
    "Servicios": {
        "kind": "expense",
        "color": "#FFD93D",
        "icon": "💡",
        "children": {
            "Luz": {"color": "#FFEB3B", "icon": "💡", "aliases": ["luz", "electricidad", "enel", "recibo de luz"]},
            "Agua": {"color": "#FFF59D", "icon": "💧", "aliases": ["agua", "sedapal", "recibo de agua"]},
            "Internet": {"color": "#FFF176", "icon": "🌐", "aliases": ["internet", "wifi", "movistar", "claro", "entel"]},
            "Teléfono": {"color": "#FFEE58", "icon": "📱", "aliases": ["telefono", "celular", "movil", "recargas", "plan"]},
            "Gas": {"color": "#FFF59D", "icon": "🔥", "aliases": ["gas", "balon de gas", "caloresa", "solgas"]},
            "Cable TV": {"icon": "📺", "aliases": ["cable", "movistar tv", "claro tv", "directv"]},
        },
    },
    "Salud": {
        "kind": "expense",
        "color": "#6BCF7F",
        "icon": "🏥",
        "children": {
            "Medicinas": {
                "color": "#81C784",
                "icon": "💊",
                "aliases": ["medicina", "medicinas", "farmacia", "pastillas", "remedios", "inkafarma", "mifarma", "boticas"],
            },
            "Doctor": {
                "color": "#66BB6A",
                "icon": "👨‍⚕️",
                "aliases": ["doctor", "medico", "consulta", "cita medica", "clinica", "hospital"],
            },
            "Dentista": {
                "color": "#4CAF50",
                "icon": "🦷",
                "aliases": ["dentista", "odontologo", "dientes", "odontologia"],
            },
            "Gym": {
                "color": "#43A047",
                "icon": "💪",
                "aliases": ["gym", "gimnasio", "fitness", "entrenamiento", "bodytech", "sportlife"],
            },
            "Seguro": {
                "color": "#388E3C",
                "icon": "🛡️",
                "aliases": ["seguro", "eps", "pacifico", "rimac"],
            },
        },
    },
    "Compras": {
        "kind": "expense",
        "color": "#C77DFF",
        "icon": "🛍️",
        "children": {
            "Ropa": {
                "color": "#E0AAFF",
                "icon": "👕",
                "aliases": ["ropa", "zapatillas", "zapatos", "polo", "pantalon", "camisa", "vestido"],
            },
            "Electrónica": {
                "color": "#C77DFF",
                "icon": "📱",
                "aliases": ["electronica", "celular", "laptop", "tablet", "auriculares", "computadora"],
            },
            "Casa": {
                "color": "#BDB2FF",
                "icon": "🏠",
                "aliases": ["casa", "hogar", "muebles", "decoracion", "utilidades"],
            },
            "Cuidado Personal": {
                "color": "#A0C4FF",
                "icon": "🧴",
                "aliases": ["personal", "shampoo", "jabon", "perfume", "cosmeticos", "peluqueria", "salon"],
            },
        },
    },
    "Educación": {
        "kind": "expense",
        "color": "#F4A261",
        "icon": "📚",
        "children": {
            "Cursos": {
                "color": "#E76F51",
                "icon": "🎓",
                "aliases": ["curso", "cursos", "platzi", "udemy", "coursera", "capacitacion"],
            },
            "Libros": {
                "color": "#F4A261",
                "icon": "📖",
                "aliases": ["libro", "libros", "libreria"],
            },
            "Útiles": {
                "color": "#E9C46A",
                "icon": "✏️",
                "aliases": ["utiles", "materiales", "cuaderno", "lapicero", "papel"],
            },
        },
    },
    "Ingresos": {
        "kind": "income",
        "color": "#38A169",
        "icon": "💰",
        "children": {
            "Salario": {"color": "#48BB78", "icon": "💵", "aliases": ["salario", "sueldo", "pago", "nomina"]},
            "Freelance": {"color": "#4FD1C5", "icon": "💻", "aliases": ["freelance", "proyecto", "trabajo independiente"]},
            "Inversiones": {"color": "#38B2AC", "icon": "📈", "aliases": ["inversion", "dividendos", "acciones", "crypto"]},
            "Bonos": {"icon": "🎁", "aliases": ["bono", "gratificacion", "comision"]},
            "Otros Ingresos": {"icon": "💸", "aliases": ["ingreso extra", "venta", "reembolso"]},
        },
    },
    "Vivienda": {
        "kind": "expense",
        "color": "#F8B500",
        "icon": "🏠",
        "children": {
            "Alquiler": {"icon": "🏠", "aliases": ["alquiler", "renta", "arriendo"]},
            "Mantenimiento": {"icon": "🔨", "aliases": ["mantenimiento", "reparacion", "arreglo"]},
        },
    },
    "Suscripciones Digitales": {
        "kind": "expense",
        "color": "#6366F1",
        "icon": "💻",
        "children": {
            "Streaming Video": {
                "color": "#8B5CF6",
                "icon": "📺",
                "children": {
                    "Netflix": {
                        "icon": "🎬",
                        "aliases": ["netflix", "nf", "red"],
                    },
                    "Disney+": {
                        "icon": "🪐",
                        "aliases": ["disney+", "disney plus", "disney", "disneyplus"],
                    },
                    "HBO Max": {
                        "icon": "🎭",
                        "aliases": ["hbo max", "hbomax", "hbo", "max"],
                    },
                    "Amazon Prime Video": {
                        "icon": "📦",
                        "aliases": ["prime video", "amazon prime", "prime", "amazon prime video"],
                    },
                    "Apple TV+": {
                        "icon": "🍎",
                        "aliases": ["apple tv+", "apple tv plus", "appletv"],
                    },
                    "Paramount+": {
                        "icon": "🎪",
                        "aliases": ["paramount+", "paramount plus", "paramount"],
                    },
                    "Star+": {
                        "icon": "⭐",
                        "aliases": ["star+", "star plus", "star"],
                    },
                    "Crunchyroll": {
                        "icon": "🍥",
                        "aliases": ["crunchyroll", "anime streaming"],
                    },
                    "Hulu": {
                        "icon": "🎥",
                        "aliases": ["hulu"],
                    },
                    "YouTube Premium": {
                        "icon": "▶️",
                        "aliases": ["youtube premium", "youtube red", "yt premium", "ytp"],
                    },
                },
            },
            "Música": {
                "color": "#EC4899",
                "icon": "🎵",
                "children": {
                    "Spotify": {
                        "icon": "🎵",
                        "aliases": ["spotify", "spot"],
                    },
                    "Apple Music": {
                        "icon": "🍎",
                        "aliases": ["apple music", "itunes", "itunes music"],
                    },
                    "YouTube Music": {
                        "icon": "🎶",
                        "aliases": ["youtube music", "yt music", "ytm"],
                    },
                    "Amazon Music": {
                        "icon": "🎼",
                        "aliases": ["amazon music", "amazon music unlimited"],
                    },
                    "Tidal": {
                        "icon": "🌊",
                        "aliases": ["tidal", "tidal hifi"],
                    },
                    "Deezer": {
                        "icon": "🎧",
                        "aliases": ["deezer"],
                    },
                    "Pandora": {
                        "icon": "📻",
                        "aliases": ["pandora"],
                    },
                },
            },
            "Software y Productividad": {
                "color": "#10B981",
                "icon": "💼",
                "children": {
                    "Adobe Creative Cloud": {
                        "icon": "🎨",
                        "aliases": ["adobe", "adobe creative cloud", "adobe cc", "creative cloud", "cc"],
                    },
                    "Adobe Photoshop": {
                        "icon": "🖼️",
                        "aliases": ["photoshop", "ps", "adobe photoshop"],
                    },
                    "Adobe Premiere": {
                        "icon": "🎬",
                        "aliases": ["premiere", "premiere pro", "adobe premiere"],
                    },
                    "Adobe Illustrator": {
                        "icon": "✏️",
                        "aliases": ["illustrator", "ai", "adobe illustrator"],
                    },
                    "Microsoft 365": {
                        "icon": "📊",
                        "aliases": ["microsoft 365", "office 365", "office", "ms365", "o365"],
                    },
                    "Google Workspace": {
                        "icon": "📧",
                        "aliases": ["google workspace", "g suite", "google apps", "gsuite"],
                    },
                    "Notion": {
                        "icon": "📝",
                        "aliases": ["notion", "notion.so"],
                    },
                    "Figma": {
                        "icon": "🎨",
                        "aliases": ["figma"],
                    },
                    "Sketch": {
                        "icon": "✏️",
                        "aliases": ["sketch"],
                    },
                    "Canva Pro": {
                        "icon": "🖌️",
                        "aliases": ["canva", "canva pro"],
                    },
                    "Linear": {
                        "icon": "📋",
                        "aliases": ["linear", "linear.app"],
                    },
                    "Raycast": {
                        "icon": "⌨️",
                        "aliases": ["raycast"],
                    },
                    "Obsidian": {
                        "icon": "📚",
                        "aliases": ["obsidian"],
                    },
                    "Roam Research": {
                        "icon": "🔗",
                        "aliases": ["roam", "roam research"],
                    },
                    "Bear": {
                        "icon": "🐻",
                        "aliases": ["bear"],
                    },
                    "Evernote": {
                        "icon": "🐘",
                        "aliases": ["evernote"],
                    },
                    "Todoist": {
                        "icon": "✅",
                        "aliases": ["todoist"],
                    },
                    "Any.do": {
                        "icon": "📅",
                        "aliases": ["anydo", "any.do"],
                    },
                    "TickTick": {
                        "icon": "⏰",
                        "aliases": ["ticktick"],
                    },
                    "Zoom": {
                        "icon": "💻",
                        "aliases": ["zoom", "zoom.us"],
                    },
                    "Slack": {
                        "icon": "💬",
                        "aliases": ["slack"],
                    },
                    "Asana": {
                        "icon": "📊",
                        "aliases": ["asana"],
                    },
                    "Monday.com": {
                        "icon": "📅",
                        "aliases": ["monday", "monday.com"],
                    },
                    "Trello": {
                        "icon": "📋",
                        "aliases": ["trello"],
                    },
                    "Airtable": {
                        "icon": "📊",
                        "aliases": ["airtable"],
                    },
                },
            },
            "Cloud Storage": {
                "color": "#3B82F6",
                "icon": "☁️",
                "children": {
                    "iCloud": {
                        "icon": "☁️",
                        "aliases": ["icloud", "apple cloud", "icloud storage"],
                    },
                    "Google One": {
                        "icon": "📦",
                        "aliases": ["google one", "google drive", "gdrive", "google cloud storage"],
                    },
                    "Dropbox": {
                        "icon": "📁",
                        "aliases": ["dropbox"],
                    },
                    "OneDrive": {
                        "icon": "💾",
                        "aliases": ["onedrive", "microsoft onedrive"],
                    },
                    "Box": {
                        "icon": "📦",
                        "aliases": ["box", "box.com"],
                    },
                    "Mega": {
                        "icon": "🔐",
                        "aliases": ["mega", "mega.nz"],
                    },
                },
            },
            "Gaming": {
                "color": "#F59E0B",
                "icon": "🎮",
                "children": {
                    "PlayStation Plus": {
                        "icon": "🎮",
                        "aliases": ["playstation plus", "ps plus", "ps+", "psn", "playstation network"],
                    },
                    "Xbox Game Pass": {
                        "icon": "🎯",
                        "aliases": ["xbox game pass", "game pass", "xgp", "xbox"],
                    },
                    "Nintendo Switch Online": {
                        "icon": "🎲",
                        "aliases": ["nintendo switch online", "nso", "switch online"],
                    },
                    "Steam": {
                        "icon": "🎮",
                        "aliases": ["steam"],
                    },
                    "Epic Games": {
                        "icon": "🎪",
                        "aliases": ["epic games", "epic store"],
                    },
                    "GOG": {
                        "icon": "🎮",
                        "aliases": ["gog", "gog.com"],
                    },
                    "EA Play": {
                        "icon": "⚽",
                        "aliases": ["ea play", "ea access"],
                    },
                    "Ubisoft+": {
                        "icon": "🗡️",
                        "aliases": ["ubisoft+", "ubisoft plus", "uplay"],
                    },
                    "Twitch": {
                        "icon": "📺",
                        "aliases": ["twitch", "twitch prime", "twitch subscription"],
                    },
                },
            },
            "Desarrollo y DevOps": {
                "color": "#6366F1",
                "icon": "💻",
                "children": {
                    "GitHub Copilot": {
                        "icon": "🤖",
                        "aliases": ["github copilot", "copilot", "gh copilot"],
                    },
                    "AWS": {
                        "icon": "☁️",
                        "aliases": ["aws", "amazon web services", "amazon aws"],
                    },
                    "DigitalOcean": {
                        "icon": "🌊",
                        "aliases": ["digitalocean", "digital ocean", "do"],
                    },
                    "Vercel": {
                        "icon": "▲",
                        "aliases": ["vercel"],
                    },
                    "Netlify": {
                        "icon": "🌐",
                        "aliases": ["netlify"],
                    },
                    "Railway": {
                        "icon": "🚂",
                        "aliases": ["railway", "railway.app"],
                    },
                    "Heroku": {
                        "icon": "💜",
                        "aliases": ["heroku"],
                    },
                    "Replit": {
                        "icon": "💻",
                        "aliases": ["replit"],
                    },
                },
            },
            "IA y Herramientas": {
                "color": "#8B5CF6",
                "icon": "🤖",
                "children": {
                    "ChatGPT Plus": {
                        "icon": "💬",
                        "aliases": ["chatgpt plus", "chatgpt", "openai", "gpt plus", "chat gpt"],
                    },
                    "Claude Pro": {
                        "icon": "🧠",
                        "aliases": ["claude", "claude pro", "anthropic"],
                    },
                    "Midjourney": {
                        "icon": "🎨",
                        "aliases": ["midjourney", "mj"],
                    },
                    "RunwayML": {
                        "icon": "🎬",
                        "aliases": ["runway", "runwayml"],
                    },
                    "Perplexity": {
                        "icon": "🔍",
                        "aliases": ["perplexity", "perplexity ai"],
                    },
                },
            },
            "Finanzas y Productividad Financiera": {
                "color": "#10B981",
                "icon": "💰",
                "children": {
                    "YNAB": {
                        "icon": "📊",
                        "aliases": ["ynab", "you need a budget"],
                    },
                    "Mint": {
                        "icon": "💚",
                        "aliases": ["mint"],
                    },
                    "PocketGuard": {
                        "icon": "🛡️",
                        "aliases": ["pocketguard"],
                    },
                    "Simplifi": {
                        "icon": "📈",
                        "aliases": ["simplifi", "quicken simplifi"],
                    },
                    "Copilot Money": {
                        "icon": "💰",
                        "aliases": ["copilot", "copilot money"],
                    },
                },
            },
        },
    },
    "Otros Gastos": {
        "kind": "expense",
        "color": "#A0AEC0",
        "icon": "📦",
        "aliases": ["otros", "varios", "miscelaneos"],
    },
}


async def seed_global_categories() -> None:
    """Seed global categories and aliases (user_id = NULL)."""
    async with async_session_maker() as session:
        print("=" * 60)
        print("SEEDING GLOBAL CATEGORIES (shared by all users)")
        print("=" * 60)
        print()

        # Check if already seeded
        from sqlalchemy import select, func

        stmt = select(func.count()).select_from(Category).where(Category.user_id.is_(None))
        result = await session.execute(stmt)
        existing_count = result.scalar_one()

        if existing_count > 0:
            print(f"⚠️  Global categories already exist ({existing_count} categories)")
            print("   Skipping seed to avoid duplicates.")
            print()
            print("   To re-seed, first delete existing:")
            print("   DELETE FROM category_aliases WHERE user_id IS NULL;")
            print("   DELETE FROM categories WHERE user_id IS NULL;")
            return

        category_map = {}
        alias_count = 0

        async def create_category_tree(data, parent_id=None, level=0):
            """Recursively create category tree."""
            nonlocal alias_count

            for cat_name, cat_data in data.items():
                indent = "  " * level

                # Create category
                category = Category(
                    user_id=None,  # NULL = global
                    parent_id=parent_id,
                    name=cat_name,
                    kind=cat_data.get("kind", "expense"),
                    color=cat_data.get("color"),
                    icon=cat_data.get("icon"),
                )
                session.add(category)

                # Flush to get ID
                await session.flush()

                print(f"{indent}📁 {cat_name}")

                # Store for alias mapping
                category_map[cat_name] = category

                # Add aliases for this category (AFTER flush, so category.id exists)
                if "aliases" in cat_data:
                    for alias in cat_data["aliases"]:
                        category_alias = CategoryAlias(
                            user_id=None,  # NULL = global
                            category_id=category.id,
                            alias=alias,
                        )
                        session.add(category_alias)
                        alias_count += 1

                    print(f"{indent}   └─ {len(cat_data['aliases'])} aliases")

                # Process children recursively
                if "children" in cat_data:
                    await create_category_tree(
                        cat_data["children"],
                        parent_id=category.id,
                        level=level + 1,
                    )

        # Create all categories
        await create_category_tree(GLOBAL_CATEGORIES)

        # Commit
        await session.commit()

        print()
        print("=" * 60)
        print(f"✅ SUCCESS!")
        print(f"   Created {len(category_map)} global categories")
        print(f"   Created {alias_count} global aliases")
        print()
        print("   These categories are now available for ALL users!")
        print("=" * 60)


async def main() -> None:
    """Main function."""
    try:
        await seed_global_categories()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    asyncio.run(main())

