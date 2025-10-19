# 📱 API para App Móvil - Luppa

API especializada para consumo desde aplicaciones móviles (Flutter/React Native).

---

## 🎯 **Base URL**

```
https://api.luppa.app/api/v1/mobile/expenses
```

**Autenticación:** Todas las rutas requieren token JWT en el header:
```
Authorization: Bearer {token}
```

---

## 📋 **Endpoints Disponibles**

### **1. Listar Gastos (con paginación y filtros)**

```http
GET /api/v1/mobile/expenses
```

#### **Query Parameters:**

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `page` | int | 1 | Número de página (≥1) |
| `page_size` | int | 20 | Items por página (1-100) |
| `start_date` | date | null | Filtro fecha inicio (YYYY-MM-DD) |
| `end_date` | date | null | Filtro fecha fin (YYYY-MM-DD) |
| `merchant_id` | UUID | null | Filtrar por merchant |
| `category_id` | UUID | null | Filtrar por categoría |
| `currency` | string | null | Filtrar por moneda (PEN, USD, etc) |
| `min_amount` | decimal | null | Monto mínimo (valor absoluto) |
| `max_amount` | decimal | null | Monto máximo (valor absoluto) |
| `needs_review` | bool | null | Filtrar por estado de revisión |
| `search` | string | null | Buscar en título/notas (máx 100 chars) |
| `sort_by` | string | spent_at | Campo de ordenamiento (spent_at, amount, created_at) |
| `sort_order` | string | desc | Orden (asc o desc) |

#### **Response:**

```json
{
  "expenses": [
    {
      "id": "expense-uuid",
      "amount": -50.00,
      "currency": "PEN",
      "spent_at": "2025-10-18T19:30:00",
      "title": "Cena en Pardo's",
      "merchant_name": "Pardo's Chicken",
      "merchant_id": "merchant-uuid",
      "category_name": "Pollo a la Brasa",
      "category_icon": "🍗",
      "category_id": "category-uuid",
      "needs_review": false,
      "has_photo": false
    }
  ],
  "total": 156,
  "page": 1,
  "page_size": 20,
  "total_pages": 8,
  "total_amount": -1250.50,
  "currency_breakdown": {
    "PEN": -1150.00,
    "USD": -100.50
  }
}
```

#### **Ejemplo de Uso:**

```bash
# Obtener últimos 20 gastos
curl -X GET "http://localhost:8000/api/v1/mobile/expenses" \
  -H "Authorization: Bearer {token}"

# Filtrar por fecha
curl -X GET "http://localhost:8000/api/v1/mobile/expenses?start_date=2025-10-01&end_date=2025-10-31" \
  -H "Authorization: Bearer {token}"

# Buscar por texto
curl -X GET "http://localhost:8000/api/v1/mobile/expenses?search=pardo" \
  -H "Authorization: Bearer {token}"

# Filtrar por merchant y ordenar por monto
curl -X GET "http://localhost:8000/api/v1/mobile/expenses?merchant_id={uuid}&sort_by=amount&sort_order=desc" \
  -H "Authorization: Bearer {token}"
```

---

### **2. Detalle de Gasto**

```http
GET /api/v1/mobile/expenses/{expense_id}
```

#### **Response:**

```json
{
  "id": "expense-uuid",
  "amount": -50.00,
  "currency": "PEN",
  "spent_at": "2025-10-18T19:30:00",
  "title": "Cena en Pardo's",
  "notes": "Pollo a la brasa con papas",
  "photo_url": "https://cdn.luppa.app/photos/xyz.jpg",
  "merchant": {
    "id": "merchant-uuid",
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  },
  "category": {
    "id": "category-uuid",
    "name": "Pollo a la Brasa",
    "parent_name": "Restaurantes",
    "full_path": "Comida/Restaurantes/Pollo a la Brasa",
    "icon": "🍗"
  },
  "payment_method": {
    "id": "payment-uuid",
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

#### **Ejemplo de Uso:**

```bash
curl -X GET "http://localhost:8000/api/v1/mobile/expenses/{expense_id}" \
  -H "Authorization: Bearer {token}"
```

---

### **3. Estadísticas para Dashboard**

```http
GET /api/v1/mobile/expenses/stats
```

#### **Query Parameters:**

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `start_date` | date | null | Fecha inicio (si no se provee, usa `days`) |
| `end_date` | date | today | Fecha fin |
| `days` | int | 30 | Últimos N días (si no hay fechas, 1-365) |

#### **Response:**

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
    },
    {
      "category_id": "uuid",
      "category_name": "Transporte",
      "category_icon": "🚗",
      "total": 320.00,
      "count": 18
    }
  ],
  "top_merchants": [
    {
      "merchant_id": "uuid",
      "merchant_name": "Pardo's Chicken",
      "total": 250.00,
      "count": 5
    },
    {
      "merchant_id": "uuid",
      "merchant_name": "Uber",
      "total": 180.00,
      "count": 12
    }
  ],
  "daily_breakdown": [
    {
      "date": "2025-10-01",
      "total": -35.50,
      "count": 2
    },
    {
      "date": "2025-10-02",
      "total": -48.00,
      "count": 3
    }
  ],
  "pending_review": 3
}
```

#### **Ejemplo de Uso:**

```bash
# Estadísticas de últimos 30 días
curl -X GET "http://localhost:8000/api/v1/mobile/expenses/stats" \
  -H "Authorization: Bearer {token}"

# Estadísticas de últimos 7 días
curl -X GET "http://localhost:8000/api/v1/mobile/expenses/stats?days=7" \
  -H "Authorization: Bearer {token}"

# Estadísticas de un mes específico
curl -X GET "http://localhost:8000/api/v1/mobile/expenses/stats?start_date=2025-10-01&end_date=2025-10-31" \
  -H "Authorization: Bearer {token}"
```

---

## 🎨 **Casos de Uso para UI Móvil**

### **Pantalla Principal (Home/Dashboard):**

```dart
// 1. Obtener estadísticas del mes actual
GET /api/v1/mobile/expenses/stats?days=30

// Mostrar:
// - Total gastado: S/1,250.50
// - Gráfico de categorías (top 5)
// - Gráfico de línea (últimos 30 días)
// - Alerta si pending_review > 0
```

### **Lista de Gastos:**

```dart
// 2. Obtener lista paginada
GET /api/v1/mobile/expenses?page=1&page_size=20&sort_by=spent_at&sort_order=desc

// Mostrar:
// - Cards con: merchant_name, amount, category_icon
// - Pull to refresh
// - Infinite scroll (aumentar page)
```

### **Filtros:**

```dart
// 3. Filtrar por rango de fechas
GET /api/v1/mobile/expenses?start_date=2025-10-01&end_date=2025-10-31

// 4. Filtrar por categoría
GET /api/v1/mobile/expenses?category_id={uuid}

// 5. Buscar por texto
GET /api/v1/mobile/expenses?search=pardo
```

### **Detalle de Gasto:**

```dart
// 6. Ver detalle completo
GET /api/v1/mobile/expenses/{expense_id}

// Mostrar:
// - Toda la info completa
// - Merchant con ubicación (geo_lat, geo_lng)
// - Foto si existe (photo_url)
// - Opción de editar/eliminar
```

### **Dashboard por Merchant:**

```dart
// 7. Ver todos los gastos en un merchant
GET /api/v1/mobile/expenses?merchant_id={uuid}&sort_by=spent_at&sort_order=desc

// Mostrar:
// - Historial de visitas
// - Total gastado
// - Promedio por visita
```

---

## 📊 **Esquemas de Datos**

### **ExpenseListItem (Lista Simplificada):**

```typescript
interface ExpenseListItem {
  id: string;              // UUID
  amount: number;          // Negativo = gasto, Positivo = ingreso
  currency: string;        // "PEN", "USD", etc
  spent_at: string;        // ISO datetime
  title: string | null;

  // Merchant (simplified)
  merchant_name: string | null;
  merchant_id: string | null;

  // Category (simplified)
  category_name: string | null;
  category_icon: string | null;  // Emoji
  category_id: string | null;

  // Flags
  needs_review: boolean;
  has_photo: boolean;
}
```

### **ExpenseDetailResponse (Detalle Completo):**

```typescript
interface ExpenseDetailResponse {
  id: string;
  amount: number;
  currency: string;
  spent_at: string;
  title: string | null;
  notes: string | null;
  photo_url: string | null;

  // Full objects
  merchant: {
    id: string;
    display_name: string;
    normalized_name: string;
  } | null;

  category: {
    id: string;
    name: string;
    parent_name: string | null;
    full_path: string;
    icon: string | null;
  } | null;

  payment_method: {
    id: string;
    name: string;
    type: string;
  } | null;

  // Location
  geo_lat: number | null;
  geo_lng: number | null;

  // AI/NLP
  raw_text: string | null;
  nlp_confidence: number | null;
  needs_review: boolean;

  // Metadata
  source: string | null;  // "whatsapp", "manual", "api"
  created_at: string;
}
```

### **ExpenseStats (Estadísticas):**

```typescript
interface ExpenseStats {
  total_spent: number;      // Total gastado (absoluto)
  total_income: number;     // Total ingresado
  net: number;              // Neto (income - spent)
  total_transactions: number;

  by_currency: {
    [currency: string]: number;
  };

  top_categories: Array<{
    category_id: string;
    category_name: string;
    category_icon: string;
    total: number;
    count: number;
  }>;

  top_merchants: Array<{
    merchant_id: string;
    merchant_name: string;
    total: number;
    count: number;
  }>;

  daily_breakdown: Array<{
    date: string;         // YYYY-MM-DD
    total: number;
    count: number;
  }>;

  pending_review: number;  // Cantidad que necesita revisión
}
```

---

## 🔒 **Errores Comunes**

### **401 Unauthorized:**
```json
{
  "detail": "Could not validate credentials"
}
```
**Solución:** Token expirado o inválido. Refrescar token con `/api/v1/auth/refresh`.

### **404 Not Found:**
```json
{
  "detail": "Expense not found"
}
```
**Solución:** El expense no existe o pertenece a otro usuario.

### **422 Validation Error:**
```json
{
  "detail": [
    {
      "loc": ["query", "page"],
      "msg": "ensure this value is greater than or equal to 1",
      "type": "value_error.number.not_ge"
    }
  ]
}
```
**Solución:** Parámetros inválidos. Revisar tipos y rangos.

---

## 🚀 **Optimizaciones para Móvil**

### **1. Paginación Eficiente:**
- Usar `page_size=20` para balance performance/UX
- Implementar infinite scroll
- Cache local de páginas ya cargadas

### **2. Reducir Requests:**
```dart
// ❌ MAL: 2 requests separados
stats = await getStats();
expenses = await getExpenses();

// ✅ BIEN: Combinar en pantalla inicial
Future.wait([
  getStats(days: 30),
  getExpenses(page: 1, pageSize: 10)
]);
```

### **3. Filtros Inteligentes:**
```dart
// Guardar filtros comunes del usuario
SharedPreferences prefs = await SharedPreferences.getInstance();
String? lastMerchant = prefs.getString('last_merchant_filter');
```

### **4. Cache de Categorías/Merchants:**
```dart
// Una vez autenticado, cachear para todo el día
GET /api/v1/categories  // Cachear 24h
GET /api/v1/merchants   // Cachear 1h
```

---

## 📱 **Ejemplo de Integración Flutter**

```dart
class ExpenseService {
  final String baseUrl = "http://localhost:8000/api/v1/mobile/expenses";

  Future<ExpenseListResponse> getExpenses({
    int page = 1,
    int pageSize = 20,
    String? search,
    DateTime? startDate,
    DateTime? endDate,
  }) async {
    final queryParams = {
      'page': page.toString(),
      'page_size': pageSize.toString(),
      if (search != null) 'search': search,
      if (startDate != null) 'start_date': DateFormat('yyyy-MM-dd').format(startDate),
      if (endDate != null) 'end_date': DateFormat('yyyy-MM-dd').format(endDate),
    };

    final uri = Uri.parse(baseUrl).replace(queryParameters: queryParams);
    final response = await http.get(
      uri,
      headers: {'Authorization': 'Bearer $token'},
    );

    if (response.statusCode == 200) {
      return ExpenseListResponse.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Failed to load expenses');
    }
  }

  Future<ExpenseStats> getStats({int days = 30}) async {
    final uri = Uri.parse('$baseUrl/stats').replace(
      queryParameters: {'days': days.toString()},
    );

    final response = await http.get(
      uri,
      headers: {'Authorization': 'Bearer $token'},
    );

    if (response.statusCode == 200) {
      return ExpenseStats.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Failed to load stats');
    }
  }
}
```

---

## 🎯 **Resumen**

| Endpoint | Método | Uso Principal |
|----------|--------|---------------|
| `/api/v1/mobile/expenses` | GET | Lista paginada con filtros |
| `/api/v1/mobile/expenses/{id}` | GET | Detalle completo de 1 gasto |
| `/api/v1/mobile/expenses/stats` | GET | Dashboard/Estadísticas |

**Características:**
- ✅ Paginación eficiente
- ✅ Filtros múltiples
- ✅ Búsqueda de texto
- ✅ Ordenamiento flexible
- ✅ Datos optimizados para mobile
- ✅ Estadísticas pre-calculadas
- ✅ Resumen de monedas

---

**Fecha:** 18 de Octubre, 2025
**Versión:** 1.0.0
**Autor:** Luppa Team

