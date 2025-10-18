# 🚀 Ejemplo de Uso - API de Gastos Inteligente

## ✅ **API Creada:** POST /api/v1/expenses/from-text

---

## 📝 **¿Qué hace esta API?**

**Tú envías texto:**
```
"Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles"
```

**ChatGPT extrae automáticamente:**
```json
{
  "merchant": "Pardo's Chicken",
  "category": "Comida/Restaurantes",
  "amount": 50,
  "currency": "PEN"
}
```

**La API crea automáticamente:**
- ✅ Merchant (si no existe)
- ✅ Categoría (si no existe, usando aliases inteligentes)
- ✅ Expense con todos los datos vinculados

---

## 🎯 **Paso a Paso para Probar:**

### **1. Configura OpenAI API Key**

```bash
# Copia el template
cp env.example .env

# Edita .env y agrega tu API key
nano .env
```

Agrega:
```env
OPENAI_API_KEY=sk-proj-tu-api-key-aqui
OPENAI_MODEL=gpt-4o-mini
```

### **2. Instala dependencias**

```bash
poetry install
```

### **3. Inicia PostgreSQL y API**

```bash
# PostgreSQL
docker compose up -d postgres

# Espera 5 segundos
sleep 5

# API
make dev
```

### **4. Registra un usuario**

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "full_name": "Demo User",
    "password": "password123"
  }'
```

**Guarda el `id` del usuario que retorna!**

### **5. Login**

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "password": "password123"
  }'
```

**Guarda el `access_token` que retorna!**

### **6. Seed categorías (MUY IMPORTANTE)**

```bash
# Reemplaza USER_ID con el UUID de tu usuario
poetry run python -c "
import asyncio
from scripts.seed_categories import seed_categories_for_user
asyncio.run(seed_categories_for_user('TU-USER-UUID-AQUI'))
"
```

Esto crea:
- ✅ 30+ categorías predefinidas
- ✅ ~90 aliases en español
- ✅ Jerarquía completa

### **7. ¡Prueba la magia! 🎉**

```bash
# Reemplaza YOUR_TOKEN con tu access_token
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hoy cené pollo a la brasa en Pardo'"'"'s Chicken y me costó 50 soles"
  }'
```

**Respuesta esperada:**
```json
{
  "id": "uuid-del-expense",
  "amount": -50.00,
  "currency": "PEN",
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
  "created_at": "2025-10-17T..."
}
```

---

## 🧪 **Más Ejemplos para Probar:**

### **Ejemplo 1: Uber**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Tomé un Uber al aeropuerto, me costó 45 soles"
  }'
```

### **Ejemplo 2: Supermercado**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Compré víveres en Wong por 150 soles"
  }'
```

### **Ejemplo 3: Medicinas**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Fui a la farmacia InkaFarma y gasté 30 soles en medicinas"
  }'
```

### **Ejemplo 4: Netflix**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Me cobraron 14.99 dólares de Netflix"
  }'
```

---

## 🔍 **Preview Sin Crear (Opcional):**

```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text/extract \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Gasté 50 soles en Pardo'"'"'s"
  }'
```

Esto te muestra qué extrajo ChatGPT **SIN crear el expense**. Útil para testing.

---

## 🎯 **Lo que hace ChatGPT Automáticamente:**

| Detecta | Ejemplo | Resultado |
|---------|---------|-----------|
| Moneda | "soles" | PEN |
| Moneda | "dólares" | USD |
| Moneda | "euros" | EUR |
| Fecha | "ayer" | 2025-10-16 |
| Fecha | "lunes pasado" | Calcula fecha |
| Método pago | "en efectivo" | "efectivo" |
| Método pago | "con tarjeta" | "tarjeta" |
| Comercio | "Pardo's Chicken" | Normaliza a "pardos chicken" |
| Categoría | "pollo a la brasa" | Busca alias → "Comida/Restaurantes" |

---

## 📊 **Swagger UI:**

Abre http://localhost:8000/docs y verás:

- 🔓 **Authorize** - Click aquí y pega tu token
- 📁 **expenses** - Sección de expenses
  - POST `/api/v1/expenses/from-text` - Crear desde texto
  - POST `/api/v1/expenses/from-text/extract` - Solo extraer (preview)

Puedes probar directamente desde el navegador!

---

## ⚡ **Workflow Completo:**

```bash
# 1. Setup
poetry install
docker compose up -d postgres
cp env.example .env
# (edita .env con tu OPENAI_API_KEY)

# 2. Migraciones
make db-upgrade

# 3. Crear usuario
curl -X POST http://localhost:8000/api/v1/auth/register ...
# Guarda USER_ID

# 4. Login
curl -X POST http://localhost:8000/api/v1/auth/login ...
# Guarda ACCESS_TOKEN

# 5. Seed categorías
poetry run python -c "import asyncio; from scripts.seed_categories import seed_categories_for_user; asyncio.run(seed_categories_for_user('USER_ID'))"

# 6. ¡Crear gastos con texto!
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -d '{"text": "Hoy cené pollo a la brasa en Pardos y me costó 50 soles"}'
```

---

## 🎉 **¡Eso es TODO!**

**Envías texto → ChatGPT lo procesa → Expense creado automáticamente**

Merchants y categorías se crean solos. No necesitas hacer nada más! 🚀

