# Expenses API - Creación Inteligente con ChatGPT

## 🚀 **Endpoint Principal:**

### **POST /api/v1/expenses/from-text**

Crea un expense automáticamente desde texto natural usando ChatGPT.

**Requiere:** Autenticación (JWT token)

---

## 📝 **Request:**

```json
{
  "text": "Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles"
}
```

---

## ✨ **¿Qué hace la API automáticamente?**

### **1. Invoca a ChatGPT**
Envía el texto a ChatGPT con un prompt estructurado que extrae:
- Descripción del gasto
- Monto
- Moneda (detecta "soles" → "PEN")
- Merchant (nombre del comercio)
- Categoría (usando aliases inteligentes)
- Fecha (si se menciona)
- Método de pago (si se menciona)
- Nivel de confianza

### **2. Busca o Crea el Merchant**
```python
# ChatGPT extrae: "Pardo's Chicken"
normalized = "pardos chicken"  # Sin tildes, minúsculas

# Busca en DB
SELECT * FROM merchants 
WHERE user_id = ? 
AND normalized_name = 'pardos chicken'

# Si no existe → CREA automáticamente
INSERT INTO merchants (display_name, normalized_name)
VALUES ("Pardo's Chicken", "pardos chicken")
```

### **3. Busca o Crea la Categoría (INTELIGENTE)**
```python
# Estrategia multinivel:

# Nivel 1: Buscar por alias
"pollo a la brasa" → category_aliases → "Comida/Restaurantes" ✅

# Nivel 2: Usar sugerencia de ChatGPT
ChatGPT sugiere: "Comida/Restaurantes"
→ Busca esa categoría
→ Si no existe: CREA automáticamente

# Nivel 3: Crear categoría nueva
Si es algo único: crea la categoría custom
```

### **4. Crea el Expense**
Con todos los datos extraídos y vinculados.

---

## 📊 **Response:**

```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "amount": -50.00,
  "currency": "PEN",
  "spent_at": "2025-10-17T22:30:00Z",
  "title": "Cena en Pardo's Chicken",
  "notes": "Pollo a la brasa",
  
  "merchant": {
    "id": "merchant-uuid",
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  },
  
  "category": {
    "id": "category-uuid",
    "name": "Restaurantes",
    "parent_name": "Comida",
    "full_path": "Comida/Restaurantes",
    "icon": "🍴"
  },
  
  "raw_text": "Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles",
  "nlp_confidence": 0.95,
  "needs_review": false,
  "source": "text_api",
  "created_at": "2025-10-17T22:30:00Z"
}
```

---

## 🧪 **Ejemplos de Uso:**

### **Ejemplo 1: Restaurante**

```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hoy cené pollo a la brasa en Pardo'"'"'s Chicken y me costó 50 soles"
  }'
```

**ChatGPT extrae:**
```json
{
  "description": "Cena en Pardo's Chicken",
  "amount": 50.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  },
  "category": "Comida/Restaurantes",
  "notes": "Pollo a la brasa",
  "confidence": 0.95
}
```

**API crea:**
- ✅ Merchant "Pardo's Chicken" (si no existe)
- ✅ Categoría "Comida > Restaurantes" (encuentra por alias "pollo a la brasa")
- ✅ Expense con amount=-50.00 PEN

---

### **Ejemplo 2: Uber**

```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Tomé un Uber al aeropuerto y pagué 35 soles"
  }'
```

**ChatGPT extrae:**
```json
{
  "description": "Viaje en Uber al aeropuerto",
  "amount": 35.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Uber",
    "normalized_name": "uber"
  },
  "category": "Transporte/Taxi-Uber",
  "confidence": 0.92
}
```

**API crea:**
- ✅ Merchant "Uber"
- ✅ Categoría "Transporte > Taxi/Uber" (encuentra por alias "uber")
- ✅ Expense -35.00 PEN

---

### **Ejemplo 3: Supermercado**

```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Compré víveres en Plaza Vea por 120 soles"
  }'
```

**ChatGPT extrae:**
```json
{
  "description": "Compra de víveres en Plaza Vea",
  "amount": 120.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Plaza Vea",
    "normalized_name": "plaza vea"
  },
  "category": "Comida/Supermercado",
  "confidence": 0.97
}
```

---

### **Ejemplo 4: Con Fecha Específica**

```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "El lunes pasado fui al doctor y pagué 80 soles en la consulta"
  }'
```

**ChatGPT extrae:**
```json
{
  "description": "Consulta médica",
  "amount": 80.00,
  "currency": "PEN",
  "merchant": null,
  "category": "Salud/Doctor",
  "date": "2025-10-14",  // Calcula "lunes pasado"
  "confidence": 0.88
}
```

---

## 🔍 **Endpoint de Preview (Sin Crear):**

### **POST /api/v1/expenses/from-text/extract**

Extrae los datos con ChatGPT pero **NO crea el expense**. Útil para:
- Ver qué extrajo ChatGPT antes de confirmar
- Testing
- UI con preview

```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text/extract \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Pagué 50 soles en Pardo'"'"'s"
  }'
```

**Response:**
```json
{
  "description": "Gasto en Pardo's",
  "amount": 50.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Pardo's",
    "normalized_name": "pardos"
  },
  "category": "Comida/Restaurantes",
  "confidence": 0.85,
  "raw_text": "Pagué 50 soles en Pardo's",
  "gpt_model": "gpt-4o-mini",
  "gpt_response": "..."
}
```

---

## 🎯 **Casos Especiales:**

### **Baja Confianza (needs_review = true)**

```bash
# Input confuso
"mmm... creo que gasté como... no sé... 30? o 40? en algo de comida"
```

**Response:**
```json
{
  "amount": -35.00,  // ChatGPT estima promedio
  "nlp_confidence": 0.45,
  "needs_review": true,  // ⚠️ Flag para revisión
  "title": "Gasto en comida (requiere revisión)"
}
```

### **Sin Merchant**

```bash
"Pagué 15 soles de pasaje en bus"
```

**Response:**
```json
{
  "merchant": null,  // No hay comercio específico
  "category": "Transporte/Pasajes",
  "amount": -15.00
}
```

### **Ingresos (amount positivo)**

```bash
"Recibí mi salario de 3000 soles"
```

**Response:**
```json
{
  "amount": 3000.00,  // ⚠️ POSITIVO (la API no lo convierte a negativo si detecta ingreso)
  "category": "Ingresos/Salario",
  "description": "Salario mensual"
}
```

---

## ⚙️ **Configuración:**

### **1. Obtén tu API Key de OpenAI:**
https://platform.openai.com/api-keys

### **2. Configura en `.env`:**
```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o-mini  # Más barato
# OPENAI_MODEL=gpt-4o     # Más preciso (más caro)
```

### **3. Modelos Disponibles:**

| Modelo | Costo | Precisión | Velocidad |
|--------|-------|-----------|-----------|
| `gpt-4o-mini` | 💰 Barato | ⭐⭐⭐ Buena | ⚡⚡⚡ Rápido |
| `gpt-4o` | 💰💰 Medio | ⭐⭐⭐⭐⭐ Excelente | ⚡⚡ Medio |
| `gpt-4-turbo` | 💰💰💰 Caro | ⭐⭐⭐⭐ Muy buena | ⚡⚡⚡ Rápido |

**Recomendación:** Empieza con `gpt-4o-mini` para desarrollo.

---

## 📊 **Estructura del Prompt a ChatGPT:**

```
Sistema: "Eres un experto en extraer datos de gastos en español"

Usuario: "
Texto del usuario: 'Hoy cené pollo a la brasa...'

Extrae estos datos y responde en JSON:
{
  "description": "Descripción clara",
  "amount": número,
  "currency": "PEN" | "USD" | "EUR",
  "merchant": {
    "display_name": "Nombre Original",
    "normalized_name": "nombre normalizado"
  },
  "category": "Padre/Hijo",
  "payment_method": "efectivo" | "tarjeta" | null,
  "date": "YYYY-MM-DD" | null,
  "notes": "Extra info" | null,
  "confidence": 0.0 a 1.0,
  "tags": []
}

Categorías disponibles: [lista de 30+ categorías]
"
```

---

## 🧪 **Testing:**

### **1. Sin OpenAI (Mock para testing):**

```python
# tests/test_expenses.py
@pytest.mark.asyncio
async def test_create_expense_from_text_mock(monkeypatch):
    # Mock ChatGPT response
    async def mock_extract(text, email):
        return {
            "description": "Test expense",
            "amount": 50.0,
            "currency": "PEN",
            "category": "Comida/Restaurantes",
            "confidence": 0.95
        }
    
    monkeypatch.setattr(
        "myproject.services.openai_service.extract_expense_data_from_text",
        mock_extract
    )
    
    # Test endpoint
    response = client.post("/api/v1/expenses/from-text", ...)
    assert response.status_code == 201
```

---

## 🎯 **Flujo Completo:**

```
1. Usuario autenticado hace POST
   ↓
2. API recibe texto
   ↓
3. Llama a ChatGPT con prompt estructurado
   ↓
4. ChatGPT retorna JSON con datos extraídos
   ↓
5. API busca merchant por normalized_name
   → Si no existe: CREA automáticamente
   ↓
6. API busca categoría:
   a) Primero por aliases en el texto
   b) Si no: usa sugerencia de ChatGPT
   c) Si no existe: CREA automáticamente
   ↓
7. API crea Expense con:
   - amount (negativo para gastos)
   - merchant_id
   - category_id
   - raw_text (texto original)
   - nlp_confidence
   - needs_review (true si confidence < 0.8)
   ↓
8. Retorna expense creado con todos los datos
```

---

## 💡 **Ejemplos Reales:**

### **Input 1:**
```
"Hoy en la mañana compré medicinas en InkaFarma por 35 soles"
```

**ChatGPT retorna:**
```json
{
  "description": "Compra de medicinas en InkaFarma",
  "amount": 35.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "InkaFarma",
    "normalized_name": "inkafarma"
  },
  "category": "Salud/Medicinas",
  "confidence": 0.92
}
```

**Sistema:**
- Busca alias "inkafarma" → ✅ Match "Salud > Medicinas"
- Busca merchant "inkafarma" → Crea si no existe
- Crea expense: -35.00 PEN

---

### **Input 2:**
```
"Netflix me cobró 14.99 dólares"
```

**ChatGPT retorna:**
```json
{
  "description": "Suscripción Netflix",
  "amount": 14.99,
  "currency": "USD",
  "merchant": {
    "display_name": "Netflix",
    "normalized_name": "netflix"
  },
  "category": "Entretenimiento/Streaming",
  "payment_method": "tarjeta",
  "confidence": 0.98
}
```

**Sistema:**
- Alias "netflix" → ✅ "Entretenimiento > Streaming"
- Merchant "netflix" → Encuentra o crea
- Expense: -14.99 USD

---

### **Input 3:**
```
"Ayer puse 100 soles de gasolina en Primax"
```

**ChatGPT retorna:**
```json
{
  "description": "Carga de gasolina en Primax",
  "amount": 100.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Primax",
    "normalized_name": "primax"
  },
  "category": "Transporte/Gasolina",
  "date": "2025-10-16",
  "confidence": 0.96
}
```

**Sistema:**
- Alias "gasolina" → ✅ "Transporte > Gasolina"
- Alias "primax" → ✅ "Transporte > Gasolina"
- Merchant "primax" → Crea
- Expense: -100.00 PEN con fecha de ayer

---

## ⚠️ **Manejo de Errores:**

### **Error 1: ChatGPT falla**
```json
{
  "detail": "Error processing text: OpenAI API error"
}
```

### **Error 2: Texto muy ambiguo**
```json
{
  "amount": 0.00,
  "nlp_confidence": 0.15,
  "needs_review": true,
  "notes": "Texto muy ambiguo, requiere revisión manual"
}
```

### **Error 3: Sin autenticación**
```json
{
  "detail": "Could not validate credentials"
}
```

---

## 🎨 **Ventajas:**

| Característica | Beneficio |
|----------------|-----------|
| **Auto-creación** | Merchants y categorías se crean automáticamente |
| **Aliases inteligentes** | ~90 términos comunes pre-configurados |
| **Multi-moneda** | Detecta soles, dólares, euros |
| **Fechas inteligentes** | "ayer", "lunes pasado" → fechas reales |
| **Confidence tracking** | Sabe cuándo necesita revisión |
| **No duplicados** | Merchants normalizados (evita "Pardos" vs "Pardo's") |
| **Auditable** | Guarda texto original y response de GPT |

---

## 📚 **Próximo Paso: Audio**

Este mismo flujo se usará para audio:
```
Audio → Whisper transcribe → MISMO PROCESO → Expense creado
```

La única diferencia será agregar campos de audio en `audio_messages`.

---

## 🚀 **Cómo Probar:**

### **1. Configura tu API Key:**
```bash
cp env.example .env
# Edita .env y agrega tu OPENAI_API_KEY
```

### **2. Instala dependencias:**
```bash
poetry install
```

### **3. Inicia el servidor:**
```bash
make dev
```

### **4. Registra un usuario:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "full_name": "Test User",
    "password": "password123"
  }'
```

### **5. Login y obtén token:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

### **6. Seed categorías (IMPORTANTE):**
```bash
# Desde Python
poetry run python -c "
import asyncio
from scripts.seed_categories import seed_categories_for_user
asyncio.run(seed_categories_for_user('TU-USER-UUID-AQUI'))
"
```

### **7. Crear expense desde texto:**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer TU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hoy cené pollo a la brasa en Pardo'"'"'s Chicken y me costó 50 soles"
  }'
```

---

## ✅ **Resumen:**

**Endpoint creado:** `POST /api/v1/expenses/from-text`

**Hace automáticamente:**
1. ✅ Extrae datos con ChatGPT
2. ✅ Busca/crea merchant
3. ✅ Busca/crea categoría (con aliases)
4. ✅ Crea expense
5. ✅ Retorna todo vinculado

**EXACTAMENTE lo que necesitabas!** 🎯

