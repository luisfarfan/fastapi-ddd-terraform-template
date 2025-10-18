# Merchants API Documentation

## 📍 **Endpoints Disponibles:**

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/merchants` | Listar todos los merchants con estadísticas |
| GET | `/api/v1/merchants/{id}` | Ver detalle de un merchant |
| POST | `/api/v1/merchants` | Crear merchant manualmente |
| PUT | `/api/v1/merchants/{id}` | Actualizar merchant |
| DELETE | `/api/v1/merchants/{id}` | Eliminar merchant |

---

## 📊 **GET /api/v1/merchants**

Lista todos los merchants del usuario con estadísticas detalladas.

### **Query Parameters:**

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `page` | int | 1 | Número de página |
| `page_size` | int | 50 | Items por página (max 100) |
| `search` | string | null | Buscar en nombres |
| `order_by` | string | "name" | Ordenar por: name, total_spent, last_visit |

### **Request:**

```bash
curl -X GET "http://localhost:8000/api/v1/merchants?page=1&page_size=10&order_by=total_spent" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### **Response:**

```json
{
  "merchants": [
    {
      "id": "uuid-1",
      "user_id": "user-uuid",
      "display_name": "Pardo's Chicken",
      "normalized_name": "pardos chicken",
      "created_at": "2025-10-17T22:30:00Z",
      "stats": {
        "total_expenses": 8,
        "total_spent": -450.00,
        "avg_expense": -56.25,
        "last_expense_date": "2025-10-17T22:30:00Z",
        "first_expense_date": "2025-09-15T18:00:00Z"
      }
    },
    {
      "id": "uuid-2",
      "display_name": "Uber",
      "normalized_name": "uber",
      "created_at": "2025-10-17T22:35:00Z",
      "stats": {
        "total_expenses": 15,
        "total_spent": -425.50,
        "avg_expense": -28.37,
        "last_expense_date": "2025-10-17T20:00:00Z",
        "first_expense_date": "2025-08-01T10:00:00Z"
      }
    }
  ],
  "total": 12,
  "page": 1,
  "page_size": 10,
  "has_more": true
}
```

### **Estadísticas Incluidas:**

- `total_expenses` - Cantidad total de gastos en ese merchant
- `total_spent` - Total gastado (suma de amounts, negativo)
- `avg_expense` - Promedio por gasto
- `last_expense_date` - Fecha del último gasto
- `first_expense_date` - Fecha del primer gasto

---

## 🔍 **GET /api/v1/merchants/{id}**

Obtener detalle de un merchant específico.

### **Request:**

```bash
curl -X GET "http://localhost:8000/api/v1/merchants/uuid-merchant-123" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### **Response:**

```json
{
  "id": "uuid-merchant-123",
  "user_id": "user-uuid",
  "display_name": "Pardo's Chicken",
  "normalized_name": "pardos chicken",
  "created_at": "2025-10-17T22:30:00Z",
  "stats": {
    "total_expenses": 8,
    "total_spent": -450.00,
    "avg_expense": -56.25,
    "last_expense_date": "2025-10-17T22:30:00Z",
    "first_expense_date": "2025-09-15T18:00:00Z"
  }
}
```

---

## ➕ **POST /api/v1/merchants**

Crear un merchant manualmente.

### **Request:**

```bash
curl -X POST "http://localhost:8000/api/v1/merchants" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "Restaurante El Buen Sabor",
    "normalized_name": "restaurante el buen sabor"
  }'
```

### **Response:**

```json
{
  "id": "new-merchant-uuid",
  "user_id": "user-uuid",
  "display_name": "Restaurante El Buen Sabor",
  "normalized_name": "restaurante el buen sabor",
  "created_at": "2025-10-17T23:00:00Z"
}
```

---

## ✏️ **PUT /api/v1/merchants/{id}**

Actualizar un merchant.

### **Request:**

```bash
curl -X PUT "http://localhost:8000/api/v1/merchants/uuid-123" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "Pardo'\''s Chicken - San Isidro"
  }'
```

### **Response:**

```json
{
  "id": "uuid-123",
  "user_id": "user-uuid",
  "display_name": "Pardo's Chicken - San Isidro",
  "normalized_name": "pardos chicken",
  "created_at": "2025-10-17T22:30:00Z"
}
```

---

## 🗑️ **DELETE /api/v1/merchants/{id}**

Eliminar un merchant.

**⚠️ Nota:** Los expenses asociados NO se eliminan, solo se quita la referencia (merchant_id se pone en NULL).

### **Request:**

```bash
curl -X DELETE "http://localhost:8000/api/v1/merchants/uuid-123" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### **Response:**

```
204 No Content
```

---

## 🔎 **Búsqueda de Merchants:**

### **Por nombre:**

```bash
curl -X GET "http://localhost:8000/api/v1/merchants?search=pardo" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Busca en `normalized_name` (case-insensitive):
- "pardo" → Encuentra "Pardo's Chicken", "Pardos", etc.
- "uber" → Encuentra "Uber", "Uber Eats", etc.

---

## 📈 **Ordenamiento:**

### **Por nombre (alfabético):**
```bash
GET /api/v1/merchants?order_by=name
```

### **Por total gastado (mayor a menor):**
```bash
GET /api/v1/merchants?order_by=total_spent
```

### **Por última visita (más reciente primero):**
```bash
GET /api/v1/merchants?order_by=last_visit
```

---

## 💡 **Casos de Uso:**

### **1. Dashboard de "Dónde gasto más":**

```bash
# Top 10 merchants por gasto total
GET /api/v1/merchants?page_size=10&order_by=total_spent
```

### **2. Merchants visitados recientemente:**

```bash
# Últimos 5 visitados
GET /api/v1/merchants?page_size=5&order_by=last_visit
```

### **3. Buscar un merchant específico:**

```bash
# Buscar "Starbucks"
GET /api/v1/merchants?search=starbucks
```

### **4. Ver detalles y estadísticas:**

```bash
# Detalle completo de Pardo's
GET /api/v1/merchants/{pardo-uuid}
```

**Response incluye:**
- ¿Cuántas veces fuiste?
- ¿Cuánto gastaste en total?
- ¿Cuál es el gasto promedio?
- ¿Cuándo fue la última vez?
- ¿Cuándo fue la primera vez?

---

## 📊 **Ejemplo de Análisis:**

```json
{
  "display_name": "Pardo's Chicken",
  "stats": {
    "total_expenses": 8,          // Fuiste 8 veces
    "total_spent": -450.00,       // Gastaste S/450 en total
    "avg_expense": -56.25,        // Promedio S/56 por visita
    "last_expense_date": "2025-10-17",   // Última visita: hace 1 día
    "first_expense_date": "2025-09-15"   // Primera visita: hace 1 mes
  }
}
```

**Insights que puedes generar:**
- "Vas a Pardo's ~2 veces por semana"
- "Gastas en promedio S/56 por visita"
- "Llevas gastando S/450 en Pardo's el último mes"

---

## 🎯 **Paginación:**

### **Página 1 (primeros 10):**
```bash
GET /api/v1/merchants?page=1&page_size=10
```

### **Página 2 (siguiente 10):**
```bash
GET /api/v1/merchants?page=2&page_size=10
```

### **Verificar si hay más:**
```json
{
  "has_more": true,  // Hay más páginas
  "total": 25        // Total de merchants
}
```

---

## ✅ **Todas las funcionalidades:**

- ✅ Listar con paginación
- ✅ Búsqueda por nombre
- ✅ Ordenamiento (nombre, gasto, fecha)
- ✅ Estadísticas completas por merchant
- ✅ CRUD completo
- ✅ Protección por usuario (solo ve sus merchants)

---

## 🚀 **Pruébalo:**

```bash
# 1. Lista todos tus merchants
curl -X GET "http://localhost:8000/api/v1/merchants" \
  -H "Authorization: Bearer YOUR_TOKEN"

# 2. Los más visitados
curl -X GET "http://localhost:8000/api/v1/merchants?order_by=total_spent" \
  -H "Authorization: Bearer YOUR_TOKEN"

# 3. Buscar "Pardo"
curl -X GET "http://localhost:8000/api/v1/merchants?search=pardo" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

O mejor aún: **Ve a Swagger UI**: http://localhost:8000/docs 🎨

