# 🧠 Categorías Dinámicas - ChatGPT Auto-Learning

**Sistema inteligente que aprende y crea categorías automáticamente.**

---

## 🎯 **Problema Resuelto**

### **Antes:**
```
Usuario: "Llevé a mi perro al veterinario, 150 soles"
Sistema: Categoría → "Otros Gastos" ❌
Problema: Toda la información se pierde en "Otros Gastos"
```

### **Ahora:**
```
Usuario: "Llevé a mi perro al veterinario, 150 soles"
ChatGPT: Detecta que no existe categoría "Veterinaria"
ChatGPT: Sugiere crear "Veterinaria" bajo "Salud"
Sistema: Crea la categoría automáticamente ✅
Expense: Categoría → "Salud > Veterinaria" 🎉
```

---

## 🤖 **Cómo Funciona**

### **Flujo de Decisión:**

```
1. Usuario escribe texto
   ↓
2. ChatGPT analiza el gasto
   ↓
3. ¿Existe categoría apropiada en la BD?
   ├─ SÍ → Usa esa categoría (category)
   └─ NO → Sugiere nueva categoría (category_suggestion + parent_category)
   ↓
4. API recibe la respuesta
   ↓
5. ¿Hay category_suggestion?
   ├─ SÍ → Crea la nueva categoría en BD
   └─ NO → Usa la categoría existente
   ↓
6. Crea el expense con la categoría correcta
```

---

## 📝 **Ejemplos de Respuestas de ChatGPT**

### **Caso 1: Categoría Existe (Usa Existente)**

**Input:** `"Hoy comí pollo a la brasa, 50 soles"`

**ChatGPT Response:**
```json
{
  "is_valid_expense": true,
  "description": "Almuerzo de pollo a la brasa",
  "amount": 50.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Pollería",
    "normalized_name": "polleria"
  },
  "category": "Comida",
  "category_suggestion": null,
  "parent_category": null,
  "confidence": 0.95
}
```

**Resultado:** Usa categoría existente "Comida" ✅

---

### **Caso 2: Categoría NO Existe (Crea Nueva)**

**Input:** `"Llevé a mi perro al veterinario, 150 soles"`

**ChatGPT Response:**
```json
{
  "is_valid_expense": true,
  "description": "Consulta veterinaria",
  "amount": 150.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Clínica Veterinaria",
    "normalized_name": "clinica veterinaria"
  },
  "category": null,
  "category_suggestion": "Veterinaria",
  "parent_category": "Salud",
  "confidence": 0.90,
  "tags": ["mascotas", "salud animal"]
}
```

**Resultado:**
1. Crea nueva categoría "Veterinaria" bajo "Salud"
2. Usa esa categoría para el expense ✅

---

### **Caso 3: Servicios Digitales (Nueva Categoría)**

**Input:** `"Pagué mi suscripción de Netflix, 50 soles"`

**ChatGPT Response:**
```json
{
  "is_valid_expense": true,
  "description": "Suscripción mensual Netflix",
  "amount": 50.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Netflix",
    "normalized_name": "netflix"
  },
  "category": null,
  "category_suggestion": "Streaming",
  "parent_category": "Entretenimiento",
  "confidence": 0.95,
  "tags": ["suscripción", "digital"]
}
```

**Resultado:** Crea "Entretenimiento > Streaming" ✅

---

## 🗂️ **Estructura de Categorías Creadas**

### **Ejemplos de Categorías Dinámicas:**

```
Salud
├── Veterinaria (nueva) ← Usuario: "veterinario"
├── Gimnasio (nueva) ← Usuario: "gym"
└── Terapia (nueva) ← Usuario: "psicólogo"

Entretenimiento
├── Streaming (nueva) ← Usuario: "Netflix"
├── Cine (nueva) ← Usuario: "películas"
└── Conciertos (nueva) ← Usuario: "concierto"

Educación
├── Cursos Online (nueva) ← Usuario: "Udemy"
├── Libros (nueva) ← Usuario: "compré un libro"
└── Certificaciones (nueva) ← Usuario: "examen AWS"

Hogar
├── Jardinería (nueva) ← Usuario: "plantas"
├── Decoración (nueva) ← Usuario: "cuadros"
└── Reparaciones (nueva) ← Usuario: "plomero"
```

---

## 🔍 **Lógica de Decisión de ChatGPT**

### **¿Cuándo Sugerir Nueva Categoría?**

```python
# ChatGPT evalúa:

1. ¿El gasto encaja en una categoría existente?
   ├─ SÍ, encaja bien → Usa categoría existente
   └─ NO, no encaja → Sugiere nueva

Ejemplos:
- "Compré comida" → Categoría: "Comida" (existe)
- "Llevé al perro al veterinario" → Sugerencia: "Veterinaria" (no existe)
- "Pagué Netflix" → Sugerencia: "Streaming" (no existe)
- "Compré en Wong" → Categoría: "Supermercado" (existe)
```

### **¿Qué Padre Asignar?**

```python
# ChatGPT elige el padre más lógico:

"Veterinaria" → Padre: "Salud" (cuidado de salud)
"Streaming" → Padre: "Entretenimiento" (diversión)
"Gimnasio" → Padre: "Salud" (fitness)
"Cursos Online" → Padre: "Educación" (aprendizaje)
"Jardinería" → Padre: "Hogar" (casa)
```

---

## 💾 **Almacenamiento en Base de Datos**

### **Categorías Creadas:**

```sql
-- Ejemplo: Usuario crea "Veterinaria"

INSERT INTO categories (
  id,
  user_id,  -- ID del usuario (categoría personal)
  parent_id,  -- ID de la categoría "Salud"
  name,
  kind,
  color,
  icon,
  created_at
) VALUES (
  uuid_generate_v4(),
  'user-uuid',
  'health-category-uuid',
  'Veterinaria',
  'expense',
  '#A0AEC0',
  '📦',
  NOW()
);
```

### **¿Categorías Globales o Por Usuario?**

- **Primero se busca global** (user_id = NULL)
- **Si no existe, se crea para el usuario** (user_id = user-id)
- **Otros usuarios pueden crear la misma categoría** si también la necesitan
- **Futuro:** Sistema de "promoción" de categorías populares a globales

---

## 📊 **Ventajas del Sistema**

### **1. Auto-Learning:**
```
Mes 1: Usuario usa 10 categorías base
Mes 6: Sistema aprendió 25 categorías específicas del usuario
Resultado: Clasificación más precisa sin intervención manual
```

### **2. Personalización:**
```
Usuario A: Crea "Veterinaria", "Juguetes para Mascotas", "Comida para Perros"
Usuario B: Crea "Streaming", "Gaming", "Suscripciones"
Cada usuario tiene categorías adaptadas a su estilo de vida
```

### **3. Reducción de "Otros Gastos":**
```
Antes: 40% de gastos en "Otros Gastos"
Ahora: 5% de gastos en "Otros Gastos" (solo casos realmente ambiguos)
```

---

## 🎯 **Casos de Uso**

### **Usuario con Mascotas:**
```
"Veterinario, 150 soles" → Salud > Veterinaria
"Comida para perro, 80 soles" → Comida > Mascotas
"Juguetes para gato, 30 soles" → Entretenimiento > Mascotas
```

### **Usuario Suscriptor:**
```
"Netflix, 50 soles" → Entretenimiento > Streaming
"Spotify, 20 soles" → Entretenimiento > Streaming
"Amazon Prime, 30 soles" → Entretenimiento > Streaming
```

### **Usuario Fitness:**
```
"Gym, 150 soles" → Salud > Gimnasio
"Nutricionista, 200 soles" → Salud > Nutrición
"Suplementos, 100 soles" → Salud > Suplementos
```

---

## 🔧 **API Implementation**

### **1. ChatGPT Prompt:**
```python
# En openai_service.py

IMPORTANTE SOBRE CATEGORÍAS:
- Si encuentras una categoría apropiada en la lista → usa "category"
- Si NO existe categoría apropiada → usa "category_suggestion" + "parent_category"
- NUNCA uses "Otros Gastos" a menos que realmente no sepas clasificarlo
```

### **2. Expense Service:**
```python
# En expense_service.py

async def create_category_from_suggestion(
    db: AsyncSession,
    user_id: uuid.UUID,
    category_suggestion: str,
    parent_category_name: str | None,
) -> uuid.UUID:
    """Create a new category from ChatGPT suggestion."""

    # 1. Find parent category
    # 2. Check if category already exists
    # 3. Create new category for user
    # 4. Return category ID
```

### **3. Priority Logic:**
```python
# Priority 1: Use suggested category (if ChatGPT suggests new one)
if gpt_data.get("category_suggestion"):
    category_id = await create_category_from_suggestion(...)

# Priority 2: Use existing category
elif gpt_data.get("category"):
    category_id = await find_or_create_category(...)
```

---

## 🧪 **Testing**

### **Test 1: Nueva Categoría**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text": "Llevé a mi perro al veterinario, 150 soles"}' | jq .

# Esperado:
# - Crea categoría "Veterinaria" bajo "Salud"
# - Expense con category_id de "Veterinaria"
```

### **Test 2: Categoría Existente**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text": "Comí pollo a la brasa, 50 soles"}' | jq .

# Esperado:
# - Usa categoría "Comida" existente
# - NO crea nueva categoría
```

### **Test 3: Mismo Usuario, Segunda Vez**
```bash
# Primera vez: Crea "Veterinaria"
curl ... -d '{"text": "Veterinario, 150 soles"}'

# Segunda vez: Reutiliza "Veterinaria"
curl ... -d '{"text": "Otra visita al veterinario, 100 soles"}'

# Esperado:
# - Segunda vez NO crea duplicado
# - Usa la misma categoría "Veterinaria"
```

---

## 📱 **Flutter Integration**

### **Response Handling:**
```dart
class ExpenseResponse {
  final String id;
  final double amount;
  final String currency;
  final CategoryInfo category;
  final bool categoryWasCreated;  // Nuevo flag

  // ...
}

// UI
if (expense.categoryWasCreated) {
  showSnackbar('✨ Nueva categoría creada: ${expense.category.name}');
}
```

---

## 🚀 **Futuras Mejoras**

### **1. Promoción de Categorías:**
```
Si 100+ usuarios crean "Veterinaria" → Promover a categoría global
Si 50+ usuarios crean "Streaming" → Promover a categoría global
```

### **2. Sugerencias de Iconos:**
```
ChatGPT sugiere:
- "Veterinaria" → 🐾
- "Streaming" → 📺
- "Gimnasio" → 💪
```

### **3. Categorías Relacionadas:**
```
Usuario crea "Veterinaria" → Sugerir:
- "Comida para Mascotas"
- "Juguetes"
- "Grooming"
```

---

## 📖 **Documentación Relacionada**

- [Validación de Texto](./VALIDACION_TEXTO.md)
- [OpenAI Service](../guides/OPENAI_INTEGRATION.md)
- [Database Models](../database/MODELS.md)

---

**¡El sistema ahora aprende y evoluciona con cada usuario!** 🧠✨

