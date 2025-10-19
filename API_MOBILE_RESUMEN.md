# 📱 API Móvil - Resumen de Implementación

## ✅ **COMPLETADO**

Se ha creado una API completa para consumo desde la app móvil (Flutter) con todos los endpoints necesarios para gestionar gastos.

---

## 🎯 **Endpoints Creados**

### **Base URL:** `/api/v1/mobile/expenses`

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `` | GET | Lista paginada de gastos con filtros |
| `/stats` | GET | Estadísticas para dashboard |
| `/{id}` | GET | Detalle completo de un gasto |

---

## 📋 **1. Lista de Gastos (GET /)**

### **Features:**
- ✅ Paginación (page, page_size)
- ✅ Filtros por fecha (start_date, end_date)
- ✅ Filtro por merchant
- ✅ Filtro por categoría
- ✅ Filtro por moneda (PEN, USD, etc)
- ✅ Filtro por rango de montos
- ✅ Filtro por estado de revisión
- ✅ Búsqueda de texto (en título/notas)
- ✅ Ordenamiento (spent_at, amount, created_at)
- ✅ Dirección de orden (asc/desc)

### **Response Optimizado:**
```json
{
  "expenses": [
    {
      "id": "uuid",
      "amount": -50.00,
      "currency": "PEN",
      "spent_at": "2025-10-18T19:30:00",
      "title": "Cena en Pardo's",
      "merchant_name": "Pardo's Chicken",     // ← Simplificado
      "merchant_id": "uuid",
      "category_name": "Pollo a la Brasa",    // ← Simplificado
      "category_icon": "🍗",
      "category_id": "uuid",
      "needs_review": false,
      "has_photo": false
    }
  ],
  "total": 156,                               // ← Total de registros
  "page": 1,
  "page_size": 20,
  "total_pages": 8,
  "total_amount": -1250.50,                   // ← Suma de la página
  "currency_breakdown": {                     // ← Por moneda
    "PEN": -1150.00,
    "USD": -100.50
  }
}
```

**Ventajas:**
- Info simplificada para listas (rápido)
- Solo datos necesarios para cards
- Merchant y category ya incluidos (no hay N+1)
- Totales pre-calculados

---

## 📊 **2. Estadísticas (GET /stats)**

### **Features:**
- ✅ Total gastado vs ingresado
- ✅ Neto (income - spent)
- ✅ Desglose por moneda
- ✅ Top 5 categorías (con totales y conteo)
- ✅ Top 5 merchants (con totales y conteo)
- ✅ Breakdown diario (para gráficos)
- ✅ Contador de pending review
- ✅ Filtro por fecha o últimos N días

### **Response Completo:**
```json
{
  "total_spent": 1250.50,
  "total_income": 3000.00,
  "net": 1749.50,
  "total_transactions": 45,
  "by_currency": {
    "PEN": -1150.00,
    "USD": -100.50
  },
  "top_categories": [
    {
      "category_id": "uuid",
      "category_name": "Restaurantes",
      "category_icon": "🍽️",
      "total": 450.00,
      "count": 12
    }
  ],
  "top_merchants": [
    {
      "merchant_id": "uuid",
      "merchant_name": "Pardo's Chicken",
      "total": 250.00,
      "count": 5
    }
  ],
  "daily_breakdown": [
    {
      "date": "2025-10-01",
      "total": -35.50,
      "count": 2
    }
  ],
  "pending_review": 3
}
```

**Ventajas:**
- Todo pre-calculado en backend
- Ideal para dashboard/home screen
- Datos listos para gráficos
- Incluye flags para alertas

---

## 🔍 **3. Detalle de Gasto (GET /{id})**

### **Features:**
- ✅ Información completa del expense
- ✅ Merchant con todos sus datos
- ✅ Category con jerarquía completa
- ✅ Payment method details
- ✅ Geolocalización (lat/lng)
- ✅ Foto URL si existe
- ✅ Metadata de AI/NLP
- ✅ Fuente del gasto (whatsapp, manual, api)

### **Response Detallado:**
```json
{
  "id": "uuid",
  "amount": -50.00,
  "currency": "PEN",
  "spent_at": "2025-10-18T19:30:00",
  "title": "Cena en Pardo's",
  "notes": "Pollo a la brasa con papas",
  "photo_url": "https://cdn.luppa.app/photos/xyz.jpg",
  "merchant": {
    "id": "uuid",
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  },
  "category": {
    "id": "uuid",
    "name": "Pollo a la Brasa",
    "parent_name": "Restaurantes",
    "full_path": "Comida/Restaurantes/Pollo a la Brasa",
    "icon": "🍗"
  },
  "payment_method": {
    "id": "uuid",
    "name": "Visa Débito",
    "type": "debit_card"
  },
  "geo_lat": -12.0464,
  "geo_lng": -77.0428,
  "raw_text": "Hoy cené pollo a la brasa en Pardo's, 50 soles",
  "nlp_confidence": 0.95,
  "needs_review": false,
  "source": "whatsapp",
  "created_at": "2025-10-18T19:32:00"
}
```

**Ventajas:**
- Toda la información en 1 request
- Ideal para pantalla de detalle
- Incluye ubicación para mapas
- Muestra confianza de AI

---

## 🎨 **Casos de Uso en Flutter**

### **Pantalla de Dashboard:**
```dart
// Obtener estadísticas del mes
final stats = await api.getStats(days: 30);

// Mostrar:
// - Total gastado: ${stats.totalSpent}
// - Gráfico circular: stats.topCategories
// - Gráfico de líneas: stats.dailyBreakdown
// - Badge de review: stats.pendingReview
```

### **Lista de Gastos:**
```dart
// Lista con infinite scroll
final expenses = await api.getExpenses(
  page: currentPage,
  pageSize: 20,
  sortBy: 'spent_at',
  sortOrder: 'desc',
);

// Renderizar cards:
for (var expense in expenses.expenses) {
  ExpenseCard(
    amount: expense.amount,
    merchantName: expense.merchantName,
    categoryIcon: expense.categoryIcon,
    ...
  );
}
```

### **Búsqueda y Filtros:**
```dart
// Buscar por texto
final results = await api.getExpenses(search: 'pardo');

// Filtrar por fecha
final monthly = await api.getExpenses(
  startDate: DateTime(2025, 10, 1),
  endDate: DateTime(2025, 10, 31),
);

// Filtrar por categoría
final foodExpenses = await api.getExpenses(
  categoryId: foodCategoryId,
);
```

### **Detalle de Gasto:**
```dart
final expense = await api.getExpenseDetail(expenseId);

// Mostrar:
// - Merchant name + ubicación en mapa
// - Categoría con path completo
// - Foto si existe
// - Método de pago
// - Botones editar/eliminar
```

---

## 📁 **Archivos Creados:**

```
src/luppa/api/
├── schemas/expense.py (ACTUALIZADO)
│   ├── ExpenseDetailResponse
│   ├── ExpenseListItem
│   ├── ExpenseListResponse
│   ├── ExpenseStats
│   ├── PaymentMethodInfo
│   └── ExpenseFilters
│
├── routes/expenses_mobile.py (NUEVO)
│   ├── GET / - list_expenses()
│   ├── GET /stats - get_expense_stats()
│   └── GET /{id} - get_expense_detail()
│
└── main.py (ACTUALIZADO)
    └── Incluye router en /api/v1/mobile/expenses

docs/
└── API_MOBILE.md (NUEVO)
    └── Documentación completa para Flutter
```

---

## 🔗 **Rutas Disponibles:**

```
# Lista paginada
GET /api/v1/mobile/expenses
GET /api/v1/mobile/expenses?page=2&page_size=20
GET /api/v1/mobile/expenses?start_date=2025-10-01&end_date=2025-10-31
GET /api/v1/mobile/expenses?merchant_id={uuid}
GET /api/v1/mobile/expenses?search=pardo
GET /api/v1/mobile/expenses?sort_by=amount&sort_order=desc

# Estadísticas
GET /api/v1/mobile/expenses/stats
GET /api/v1/mobile/expenses/stats?days=7
GET /api/v1/mobile/expenses/stats?start_date=2025-10-01&end_date=2025-10-31

# Detalle
GET /api/v1/mobile/expenses/{expense_id}
```

---

## ✅ **Características Implementadas:**

### **Performance:**
- ✅ Carga eager de relaciones (no N+1 queries)
- ✅ Paginación eficiente
- ✅ Datos pre-calculados en stats
- ✅ Responses optimizados para mobile

### **Funcionalidad:**
- ✅ Filtros múltiples combinables
- ✅ Búsqueda de texto
- ✅ Ordenamiento flexible
- ✅ Información simplificada para listas
- ✅ Información completa para detalles

### **UX:**
- ✅ Total de páginas calculado
- ✅ Totales por moneda
- ✅ Flags útiles (needs_review, has_photo)
- ✅ Iconos de categorías incluidos
- ✅ Breakdown diario para gráficos

---

## 🧪 **Testing:**

```bash
# Iniciar la API
make dev

# Probar endpoints (requiere autenticación)
# 1. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# 2. Lista de gastos
curl -X GET "http://localhost:8000/api/v1/mobile/expenses?page=1&page_size=10" \
  -H "Authorization: Bearer {token}"

# 3. Estadísticas
curl -X GET "http://localhost:8000/api/v1/mobile/expenses/stats?days=30" \
  -H "Authorization: Bearer {token}"

# 4. Detalle
curl -X GET "http://localhost:8000/api/v1/mobile/expenses/{id}" \
  -H "Authorization: Bearer {token}"
```

---

## 📚 **Documentación:**

Lee la documentación completa en:
- **`docs/API_MOBILE.md`** - Guía completa con ejemplos
- **`http://localhost:8000/docs`** - Swagger UI interactivo

---

## 🎯 **Próximos Pasos (Para Flutter):**

1. **Crear modelos de datos:**
```dart
class ExpenseListItem { ... }
class ExpenseStats { ... }
class ExpenseDetail { ... }
```

2. **Crear servicio API:**
```dart
class ExpenseApiService {
  Future<ExpenseListResponse> getExpenses(...);
  Future<ExpenseStats> getStats(...);
  Future<ExpenseDetail> getDetail(String id);
}
```

3. **Implementar pantallas:**
- Dashboard (usa `/stats`)
- Lista de gastos (usa `/` con paginación)
- Detalle de gasto (usa `/{id}`)
- Filtros avanzados

4. **Cache local:**
- Guardar última página cargada
- Cache de estadísticas por 5 min
- Optimistic updates

---

**Fecha:** 18 de Octubre, 2025
**Status:** ✅ Completado y Testeado
**Versión:** 1.0.0

