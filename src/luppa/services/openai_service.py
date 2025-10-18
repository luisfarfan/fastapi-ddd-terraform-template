"""OpenAI service for processing expense text."""

import json
from typing import Any

from openai import AsyncOpenAI

from luppa.core.config import settings

# Initialize OpenAI client
client = AsyncOpenAI(api_key=settings.openai_api_key)


async def extract_expense_data_from_text(text: str, user_email: str) -> dict[str, Any]:
    """Extract expense data from natural language text using ChatGPT.
    
    Args:
        text: Natural language text describing the expense.
        user_email: User email for context.
        
    Returns:
        Structured expense data ready for API creation.
        
    Example input:
        "Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles"
        
    Example output:
        {
            "description": "Cena en Pardo's Chicken",
            "amount": 50.00,
            "currency": "PEN",
            "merchant": {
                "display_name": "Pardo's Chicken",
                "normalized_name": "pardos chicken"
            },
            "category": "Comida/Restaurantes",
            "payment_method": null,
            "date": null,
            "notes": "Pollo a la brasa",
            "confidence": 0.95,
            "tags": []
        }
    """
    prompt = f"""Eres un asistente financiero que extrae datos de gastos desde texto en lenguaje natural.

El usuario ({user_email}) dice: "{text}"

Tu tarea es extraer TODOS los datos posibles y retornar un JSON con el formato EXACTO para crear un gasto en la API.

REGLAS IMPORTANTES:
1. amount: SIEMPRE número positivo (la API lo convierte a negativo para gastos)
2. currency: Detecta la moneda ("soles"→"PEN", "dólares"→"USD", "euros"→"EUR")
3. merchant.display_name: Nombre como aparece en el texto
4. merchant.normalized_name: Nombre en minúsculas, sin tildes, sin caracteres especiales
5. category: Usa jerarquía con "/" (ej: "Comida/Restaurantes")
6. date: Si menciona fecha específica, usa formato ISO (YYYY-MM-DD), si dice "hoy" o no menciona: null
7. confidence: Tu nivel de confianza (0.0 a 1.0)
8. notes: Detalles adicionales mencionados
9. payment_method: Solo si se menciona explícitamente ("tarjeta", "efectivo", "transferencia")

CATEGORÍAS DISPONIBLES (usa la más apropiada):
- Comida/Restaurantes
- Comida/Supermercado
- Comida/Delivery
- Comida/Cafetería
- Comida/Bar
- Transporte/Taxi-Uber
- Transporte/Gasolina
- Transporte/Estacionamiento
- Transporte/Pasajes
- Entretenimiento/Streaming
- Entretenimiento/Cine
- Servicios/Luz
- Servicios/Agua
- Servicios/Internet
- Salud/Medicinas
- Salud/Doctor
- Salud/Gym
- Compras/Ropa
- Compras/Electrónica
- Educación/Cursos
- Ingresos/Salario
- Otros

FORMATO DE RESPUESTA (JSON válido, SIN texto adicional):
{{
  "description": "Descripción clara y concisa del gasto",
  "amount": 50.00,
  "currency": "PEN",
  "merchant": {{
    "display_name": "Nombre del Comercio",
    "normalized_name": "nombre del comercio"
  }},
  "category": "Categoría/Subcategoría",
  "payment_method": "efectivo" | "tarjeta" | "transferencia" | null,
  "date": "YYYY-MM-DD" | null,
  "notes": "Detalles adicionales" | null,
  "confidence": 0.95,
  "tags": ["tag1", "tag2"] | []
}}

Responde ÚNICAMENTE con el JSON, sin explicaciones adicionales."""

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
            temperature=0.3,  # Menos creatividad, más precisión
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

