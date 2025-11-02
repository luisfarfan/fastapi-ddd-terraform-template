"""OpenAI service for processing expense text."""

import json
from typing import Any

from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from myproject.core.config import settings
from myproject.services.category_cache import (
    get_currencies_cached,
    get_top_level_categories_cached,
)

# Initialize OpenAI client
client = AsyncOpenAI(api_key=settings.openai_api_key)


async def extract_expense_data_from_text(
    text: str,
    user_email: str,
    db: AsyncSession | None = None,
) -> dict[str, Any]:
    """Extract expense data from natural language text using ChatGPT.

    Args:
        text: Natural language text describing the expense.
        user_email: User email for context.
        db: Database session (optional, for loading dynamic data from cache).

    Returns:
        Structured expense data ready for API creation.
    """
    # Default fallback data
    categories_section = """CATEGORÍAS PRINCIPALES:
- Comida (restaurantes, supermercado, delivery, snacks)
- Transporte (taxi/uber, gasolina, pasajes, estacionamiento)
- Entretenimiento (streaming, cine, deportes, salidas)
- Servicios (luz, agua, internet, teléfono, limpieza)
- Salud (medicinas, doctor, gym, farmacias)
- Compras (ropa, electrónica, casa, mascotas)
- Educación (cursos, libros, universidades)
- Vivienda (alquiler, mantenimiento)
- Ingresos (salario, freelance, inversiones)
- Otros

Usa SOLO el nombre de la categoría principal."""

    currencies_section = """MONEDAS (detecta jerga peruana):
- Soles/PEN: "soles", "sol", "S/", "lucas", "luca", "palos", "palo", "fierros", "gambas", "cocos"
- Dólares/USD: "dólares", "dólar", "$", "verdes", "verde", "morlacos", "trumps"
- Euros/EUR: "euros", "euro", "€"
- Si NO se menciona moneda → asume PEN (soles)"""

    # Try to load dynamic data from cache if db session is provided
    if db:
        try:
            # Load categories from cache/DB
            top_categories = await get_top_level_categories_cached(db)
            if top_categories:
                cats_list = [
                    f"- {cat['name']}" + (f" ({cat['description']})" if cat['description'] else "")
                    for cat in top_categories
                ]
                categories_section = "CATEGORÍAS PRINCIPALES:\n" + "\n".join(cats_list)
                categories_section += "\n\nUsa SOLO el nombre de la categoría principal."

            # Load currencies from cache/DB
            currencies = await get_currencies_cached(db)
            if currencies:
                curr_lines = []
                for curr in currencies:
                    # Format keywords nicely
                    keywords_str = '", "'.join(curr['keywords'][:10])  # Max 10 keywords
                    curr_lines.append(
                        f"- {curr['name']}/{curr['code']}: \"{keywords_str}\""
                    )

                currencies_section = "MONEDAS (detecta palabras clave):\n" + "\n".join(curr_lines)
                # Find default currency (PEN or first one)
                default_code = next((c['code'] for c in currencies if c['code'] == 'PEN'), currencies[0]['code'])
                currencies_section += f"\n- Si NO se menciona moneda → asume {default_code}"

        except Exception:
            # If cache fails, use default fallback data
            pass

    prompt = f"""Eres un asistente financiero especializado en PERÚ (Lima).
Extraes datos de gastos desde texto en lenguaje natural.

Usuario ({user_email}): "{text}"

CONTEXTO PERUANO:

{currencies_section}

MERCHANTS COMUNES (Perú):
- Pollerías: Pardo's, Norky's, Roky's, La Leña
- Supermercados: Wong, Metro, Plaza Vea, Tottus, Vivanda
- Farmacias: InkaFarma, Mifarma, Boticas y Salud
- Comida rápida: Bembos, KFC, McDonald's, Burger King, China Wok
- Delivery: Rappi, PedidosYa, Uber Eats
- Transporte: Uber, Cabify, Taxi, Metro de Lima
- Bancos: BCP, Interbank, BBVA, Scotiabank

{categories_section}

VALIDACIÓN IMPORTANTE:
Si el texto NO es un gasto/ingreso (ej: "hola", "cómo estás", preguntas, saludos):
  → Retornar: {{"is_valid_expense": false, "reason": "texto no relacionado con gastos"}}

REGLAS DE EXTRACCIÓN (solo si ES un gasto válido):
1. is_valid_expense: true si es gasto/ingreso, false si no
2. amount: SIEMPRE número positivo (sin símbolos)
3. currency: Código ISO según las monedas listadas arriba
4. merchant.display_name: Como aparece en texto (con mayúsculas)
5. merchant.normalized_name: minúsculas, sin tildes/símbolos
6. category: Nombre de categoría de la lista arriba
7. category_suggestion: Si NO existe categoría apropiada, sugiere una nueva (ej: "Veterinaria", "Mascotas", "Streaming")
8. parent_category: Categoría padre sugerida si creas nueva (debe ser de la lista principal)
9. date: ISO format "YYYY-MM-DD" si menciona, sino null
10. confidence: 0.0 a 1.0 (qué tan seguro estás)
11. payment_method: Solo si menciona ("efectivo", "tarjeta", "transferencia")
12. notes: Detalles específicos (tipo de comida, descripción)

IMPORTANTE SOBRE CATEGORÍAS:
- Si encuentras una categoría apropiada en la lista → usa "category"
- Si NO existe categoría apropiada → usa "category_suggestion" + "parent_category"
- NUNCA uses "Otros Gastos" a menos que realmente no sepas clasificarlo
- Ejemplos de nuevas categorías: "Veterinaria" (padre: Salud), "Netflix" (padre: Entretenimiento), "Gym" (padre: Salud)

FORMATOS DE RESPUESTA:

A) Si NO es un gasto válido:
{{
  "is_valid_expense": false,
  "reason": "El texto no describe un gasto o ingreso"
}}

B) Si SÍ es un gasto válido Y la categoría existe:
{{
  "is_valid_expense": true,
  "description": "Descripción corta y clara",
  "amount": 50.00,
  "currency": "PEN",
  "merchant": {{
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  }},
  "category": "Comida",
  "category_suggestion": null,
  "parent_category": null,
  "payment_method": null,
  "date": null,
  "notes": "Pollo a la brasa",
  "confidence": 0.95,
  "tags": []
}}

C) Si SÍ es un gasto válido PERO la categoría NO existe:
{{
  "is_valid_expense": true,
  "description": "Consulta veterinaria",
  "amount": 150.00,
  "currency": "PEN",
  "merchant": {{
    "display_name": "Clínica Veterinaria San Francisco",
    "normalized_name": "clinica veterinaria san francisco"
  }},
  "category": null,
  "category_suggestion": "Veterinaria",
  "parent_category": "Salud",
  "payment_method": null,
  "date": null,
  "notes": "Consulta para mascota",
  "confidence": 0.90,
  "tags": ["mascotas", "salud animal"]
}}

Responde SOLO con JSON válido (formato A, B o C según corresponda)."""

    try:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": "Eres un experto en extraer datos estructurados de gastos en español. Respondes SOLO con JSON válido.",
                },
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.1,  # Muy determinístico para precisión
        )

        # Parse the JSON response
        result = json.loads(response.choices[0].message.content)

        # Add metadata
        result["raw_text"] = text
        result["gpt_model"] = settings.openai_model
        result["gpt_prompt"] = prompt
        result["gpt_response"] = response.choices[0].message.content

        return result

    except Exception as e:
        # If ChatGPT fails, return a structured error
        return {
            "error": str(e),
            "raw_text": text,
            "confidence": 0.0,
            "description": text[:100],  # Use first 100 chars as fallback
            "amount": 0.0,
            "currency": "PEN",
            "category": "Otros",
            "merchant": None,
            "payment_method": None,
            "date": None,
            "notes": f"Error al procesar: {str(e)}",
            "tags": [],
        }

