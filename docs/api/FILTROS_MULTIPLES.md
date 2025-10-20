# 🎯 Filtros Múltiples - API de Expenses

**Sistema de filtrado avanzado con múltiples categorías y merchants.**

---

## 🚀 **Nueva Funcionalidad**

### **Antes (Filtro Simple):**
```bash
GET /mobile/expenses?category_id=uuid1&merchant_id=uuid2

Limitación: Solo 1 categoría y 1 merchant
```

### **Ahora (Filtros Múltiples):**
```bash
GET /mobile/expenses?category_ids=uuid1&category_ids=uuid2&merchant_ids=uuid3&merchant_ids=uuid4

Ventaja: Múltiples categorías Y múltiples merchants ✅
```

---

## 📡 **API Endpoint**

### **GET /api/v1/mobile/expenses**

**Query Parameters:**

| Parámetro | Tipo | Múltiple | Descripción |
|-----------|------|----------|-------------|
| `category_ids` | UUID | **✅ SÍ** | Filtrar por varias categorías |
| `merchant_ids` | UUID | **✅ SÍ** | Filtrar por varios merchants |
| `start_date` | date | No | Fecha inicio |
| `end_date` | date | No | Fecha fin |
| `currency` | string | No | Moneda (PEN, USD) |
| `min_amount` | decimal | No | Monto mínimo |
| `max_amount` | decimal | No | Monto máximo |
| `needs_review` | boolean | No | Requiere revisión |
| `search` | string | No | Búsqueda en título/notas |
| `sort_by` | string | No | Campo de ordenamiento |
| `sort_order` | string | No | Orden (asc/desc) |
| `page` | int | No | Número de página |
| `page_size` | int | No | Items por página |

---

## 📝 **Ejemplos de Uso**

### **Ejemplo 1: Filtrar por Múltiples Categorías**

```bash
# Ver gastos de "Comida" Y "Transporte" Y "Salud"
curl -X GET "http://localhost:8000/api/v1/mobile/expenses?\
category_ids=uuid-comida&\
category_ids=uuid-transporte&\
category_ids=uuid-salud" \
  -H "Authorization: Bearer $TOKEN" | jq .

# Response: Gastos que están en CUALQUIERA de esas 3 categorías (OR)
```

### **Ejemplo 2: Filtrar por Múltiples Merchants**

```bash
# Ver gastos en "Wong" O "Metro" O "Plaza Vea"
curl -X GET "http://localhost:8000/api/v1/mobile/expenses?\
merchant_ids=uuid-wong&\
merchant_ids=uuid-metro&\
merchant_ids=uuid-plaza-vea" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

### **Ejemplo 3: Combinar Múltiples Filtros**

```bash
# Ver gastos de:
# - Categorías: "Comida" O "Entretenimiento"
# - Merchants: "Pardo's" O "KFC"
# - Fecha: Octubre 2025
# - Monto: Entre 20 y 100 soles

curl -X GET "http://localhost:8000/api/v1/mobile/expenses?\
category_ids=uuid-comida&\
category_ids=uuid-entretenimiento&\
merchant_ids=uuid-pardos&\
merchant_ids=uuid-kfc&\
start_date=2025-10-01&\
end_date=2025-10-31&\
min_amount=20&\
max_amount=100" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

### **Ejemplo 4: Filtro Complejo (Dashboard)**

```bash
# Gastos del último mes en supermercados
# (Wong, Metro, Plaza Vea, Tottus)

curl -X GET "http://localhost:8000/api/v1/mobile/expenses?\
merchant_ids=uuid-wong&\
merchant_ids=uuid-metro&\
merchant_ids=uuid-plaza-vea&\
merchant_ids=uuid-tottus&\
start_date=2025-09-20&\
end_date=2025-10-20" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

---

## 📱 **Implementación en Flutter**

### **Ejemplo 1: Multi-Select de Categorías**

```dart
class ExpenseFilterScreen extends StatefulWidget {
  @override
  _ExpenseFilterScreenState createState() => _ExpenseFilterScreenState();
}

class _ExpenseFilterScreenState extends State<ExpenseFilterScreen> {
  List<String> selectedCategoryIds = [];
  List<String> selectedMerchantIds = [];

  @override
  Widget build(BuildContext context) {
    final setup = SetupProvider.of(context);

    return Scaffold(
      appBar: AppBar(title: Text('Filtros')),
      body: Column(
        children: [
          // Multi-select Categories
          Text('Categorías (selecciona varias):'),
          Wrap(
            children: setup.categories.map((cat) {
              final isSelected = selectedCategoryIds.contains(cat.id);

              return FilterChip(
                label: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(cat.icon ?? '📦'),
                    SizedBox(width: 4),
                    Text(cat.name),
                  ],
                ),
                selected: isSelected,
                onSelected: (selected) {
                  setState(() {
                    if (selected) {
                      selectedCategoryIds.add(cat.id);
                    } else {
                      selectedCategoryIds.remove(cat.id);
                    }
                  });
                },
              );
            }).toList(),
          ),

          SizedBox(height: 16),

          // Multi-select Merchants
          Text('Merchants (selecciona varios):'),
          Wrap(
            children: setup.merchants.take(10).map((mer) {
              final isSelected = selectedMerchantIds.contains(mer.id);

              return FilterChip(
                label: Text(mer.displayName),
                selected: isSelected,
                onSelected: (selected) {
                  setState(() {
                    if (selected) {
                      selectedMerchantIds.add(mer.id);
                    } else {
                      selectedMerchantIds.remove(mer.id);
                    }
                  });
                },
              );
            }).toList(),
          ),

          Spacer(),

          // Apply Filters Button
          ElevatedButton(
            onPressed: _applyFilters,
            child: Text('Aplicar Filtros (${_getSelectedCount()})'),
          ),
        ],
      ),
    );
  }

  int _getSelectedCount() {
    return selectedCategoryIds.length + selectedMerchantIds.length;
  }

  void _applyFilters() {
    Navigator.pop(context, {
      'category_ids': selectedCategoryIds,
      'merchant_ids': selectedMerchantIds,
    });
  }
}
```

### **Ejemplo 2: Llamar API con Filtros Múltiples**

```dart
class ExpenseService {
  Future<ExpenseListResponse> getExpenses({
    int page = 1,
    int pageSize = 20,
    List<String>? categoryIds,
    List<String>? merchantIds,
    DateTime? startDate,
    DateTime? endDate,
  }) async {
    // Build query parameters
    final queryParams = <String, dynamic>{
      'page': page.toString(),
      'page_size': pageSize.toString(),
    };

    // Add multiple category_ids
    if (categoryIds != null && categoryIds.isNotEmpty) {
      // FastAPI expects: ?category_ids=uuid1&category_ids=uuid2
      // So we need to build the URL manually
      queryParams['category_ids'] = categoryIds;
    }

    // Add multiple merchant_ids
    if (merchantIds != null && merchantIds.isNotEmpty) {
      queryParams['merchant_ids'] = merchantIds;
    }

    if (startDate != null) {
      queryParams['start_date'] = startDate.toIso8601String().split('T')[0];
    }

    if (endDate != null) {
      queryParams['end_date'] = endDate.toIso8601String().split('T')[0];
    }

    // Build URI with array parameters
    final uri = Uri.parse('$baseUrl/mobile/expenses');
    final uriWithParams = uri.replace(
      queryParameters: queryParams.map(
        (key, value) => MapEntry(
          key,
          value is List ? value : value.toString(),
        ),
      ),
    );

    final response = await http.get(
      uriWithParams,
      headers: {'Authorization': 'Bearer $token'},
    );

    if (response.statusCode == 200) {
      return ExpenseListResponse.fromJson(jsonDecode(response.body));
    }

    throw Exception('Failed to load expenses');
  }
}
```

### **Ejemplo 3: UI de Búsqueda Avanzada**

```dart
class AdvancedFilterScreen extends StatefulWidget {
  @override
  _AdvancedFilterScreenState createState() => _AdvancedFilterScreenState();
}

class _AdvancedFilterScreenState extends State<AdvancedFilterScreen> {
  List<String> selectedCategoryIds = [];
  List<String> selectedMerchantIds = [];
  DateTimeRange? dateRange;
  double? minAmount;
  double? maxAmount;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Búsqueda Avanzada')),
      body: ListView(
        padding: EdgeInsets.all(16),
        children: [
          // Categories Multi-Select
          _buildCategorySection(),

          Divider(),

          // Merchants Multi-Select
          _buildMerchantSection(),

          Divider(),

          // Date Range Picker
          ListTile(
            title: Text('Rango de fechas'),
            subtitle: Text(
              dateRange != null
                  ? '${_formatDate(dateRange!.start)} - ${_formatDate(dateRange!.end)}'
                  : 'Seleccionar...',
            ),
            trailing: Icon(Icons.calendar_today),
            onTap: _pickDateRange,
          ),

          Divider(),

          // Amount Range
          Text('Rango de monto:'),
          RangeSlider(
            values: RangeValues(minAmount ?? 0, maxAmount ?? 1000),
            min: 0,
            max: 1000,
            divisions: 20,
            labels: RangeLabels(
              'S/ ${minAmount?.toStringAsFixed(0) ?? "0"}',
              'S/ ${maxAmount?.toStringAsFixed(0) ?? "1000"}',
            ),
            onChanged: (values) {
              setState(() {
                minAmount = values.start;
                maxAmount = values.end;
              });
            },
          ),

          SizedBox(height: 24),

          // Apply Button
          ElevatedButton.icon(
            icon: Icon(Icons.search),
            label: Text('Buscar (${_getResultCount()})'),
            onPressed: _applyFilters,
            style: ElevatedButton.styleFrom(
              padding: EdgeInsets.all(16),
            ),
          ),

          // Clear Filters
          TextButton(
            onPressed: _clearFilters,
            child: Text('Limpiar filtros'),
          ),
        ],
      ),
    );
  }

  Widget _buildCategorySection() {
    final setup = SetupProvider.of(context);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Categorías:', style: Theme.of(context).textTheme.titleMedium),
        SizedBox(height: 8),
        Wrap(
          spacing: 8,
          children: setup.categories.map((cat) {
            final isSelected = selectedCategoryIds.contains(cat.id);

            return FilterChip(
              label: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(cat.icon ?? '📦'),
                  SizedBox(width: 4),
                  Text(cat.name),
                ],
              ),
              selected: isSelected,
              selectedColor: Colors.blue.shade100,
              onSelected: (selected) {
                setState(() {
                  if (selected) {
                    selectedCategoryIds.add(cat.id);
                  } else {
                    selectedCategoryIds.remove(cat.id);
                  }
                });
              },
            );
          }).toList(),
        ),
        if (selectedCategoryIds.isNotEmpty)
          Padding(
            padding: EdgeInsets.only(top: 8),
            child: Text(
              '${selectedCategoryIds.length} categorías seleccionadas',
              style: TextStyle(color: Colors.blue),
            ),
          ),
      ],
    );
  }

  Future<void> _pickDateRange() async {
    final picked = await showDateRangePicker(
      context: context,
      firstDate: DateTime(2020),
      lastDate: DateTime.now(),
      initialDateRange: dateRange,
    );

    if (picked != null) {
      setState(() => dateRange = picked);
    }
  }

  void _applyFilters() async {
    // Load expenses with filters
    final expenses = await ExpenseService().getExpenses(
      categoryIds: selectedCategoryIds,
      merchantIds: selectedMerchantIds,
      startDate: dateRange?.start,
      endDate: dateRange?.end,
      minAmount: minAmount,
      maxAmount: maxAmount,
    );

    Navigator.pop(context, expenses);
  }

  void _clearFilters() {
    setState(() {
      selectedCategoryIds.clear();
      selectedMerchantIds.clear();
      dateRange = null;
      minAmount = null;
      maxAmount = null;
    });
  }
}
```

---

## 🔍 **Casos de Uso**

### **Caso 1: Ver Gastos de Comida + Entretenimiento**

```bash
GET /mobile/expenses?\
category_ids=uuid-comida&\
category_ids=uuid-entretenimiento

# Retorna TODOS los gastos que sean de:
# - Comida O
# - Entretenimiento
```

### **Caso 2: Ver Gastos en Supermercados**

```bash
GET /mobile/expenses?\
merchant_ids=uuid-wong&\
merchant_ids=uuid-metro&\
merchant_ids=uuid-plaza-vea&\
merchant_ids=uuid-tottus

# Retorna gastos en CUALQUIERA de esos supermercados
```

### **Caso 3: Análisis de Gastos Esenciales**

```bash
# Categorías esenciales: Comida + Transporte + Salud
# Último mes

GET /mobile/expenses?\
category_ids=uuid-comida&\
category_ids=uuid-transporte&\
category_ids=uuid-salud&\
start_date=2025-09-20&\
end_date=2025-10-20

# Dashboard: "Gastos esenciales del último mes"
```

### **Caso 4: Gastos de Ocio**

```bash
# Categorías de ocio: Entretenimiento + Restaurantes + Delivery

GET /mobile/expenses?\
category_ids=uuid-entretenimiento&\
category_ids=uuid-restaurantes&\
category_ids=uuid-delivery&\
min_amount=50&\
max_amount=500

# Dashboard: "Gastos de ocio entre S/50 y S/500"
```

---

## 💡 **Lógica de Filtrado**

### **SQL Generado:**

```sql
SELECT * FROM expenses
WHERE user_id = 'user-uuid'
  AND (
    category_id IN ('uuid1', 'uuid2', 'uuid3')  -- OR entre categorías
  )
  AND (
    merchant_id IN ('uuid4', 'uuid5')           -- OR entre merchants
  )
  AND spent_at >= '2025-10-01'
  AND spent_at <= '2025-10-31'
ORDER BY spent_at DESC;
```

**Nota:** Dentro de cada filtro es **OR**, pero **entre filtros** es **AND**.

---

## 📊 **Comparación**

### **Filtro Simple (Antes):**
```
Categoría: "Comida"
→ 50 gastos

Limitación: No puedo ver "Comida + Entretenimiento" juntos
```

### **Filtro Múltiple (Ahora):**
```
Categorías: ["Comida", "Entretenimiento", "Delivery"]
→ 125 gastos

Ventaja: Veo gastos relacionados agrupados ✅
```

---

## 🎨 **UI/UX Sugerencias**

### **1. Filter Chips:**
```dart
// Mostrar filtros activos como chips removibles
Row(
  children: [
    FilterChip(
      label: Text('🍽️ Comida'),
      onDeleted: () => removeCategory('comida'),
    ),
    FilterChip(
      label: Text('🎬 Entretenimiento'),
      onDeleted: () => removeCategory('entretenimiento'),
    ),
    FilterChip(
      label: Text('Wong'),
      onDeleted: () => removeMerchant('wong'),
    ),
  ],
)
```

### **2. Quick Filters:**
```dart
// Botones de filtros rápidos
Row(
  children: [
    OutlinedButton(
      onPressed: () => applyPreset(['comida', 'transporte', 'salud']),
      child: Text('Esenciales'),
    ),
    OutlinedButton(
      onPressed: () => applyPreset(['entretenimiento', 'restaurantes']),
      child: Text('Ocio'),
    ),
    OutlinedButton(
      onPressed: () => applyPreset(['supermercado']),
      child: Text('Supermercados'),
    ),
  ],
)
```

### **3. Badge con Contador:**
```dart
IconButton(
  icon: Badge(
    label: Text('${activeFiltersCount}'),
    child: Icon(Icons.filter_list),
  ),
  onPressed: () => showFilterScreen(),
)
```

---

## 🧪 **Testing**

### **Test 1: Múltiples Categorías**
```bash
# Login
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}' \
  | jq -r '.access_token')

# Get category IDs
COMIDA_ID=$(curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/categories | jq -r '.categories[] | select(.name=="Comida") | .id')

TRANSPORTE_ID=$(curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/categories | jq -r '.categories[] | select(.name=="Transporte") | .id')

# Filter by multiple categories
curl -X GET "http://localhost:8000/api/v1/mobile/expenses?\
category_ids=$COMIDA_ID&\
category_ids=$TRANSPORTE_ID" \
  -H "Authorization: Bearer $TOKEN" | jq '.total'

# Should return count of expenses in Comida OR Transporte
```

---

## ✅ **Ventajas**

### **1. Flexibilidad:**
```
Usuario puede crear filtros personalizados:
- "Mis gastos fijos" = [Servicios, Subscripciones]
- "Gastos variables" = [Comida, Entretenimiento, Shopping]
- "Supermercados" = [Wong, Metro, Plaza Vea, Tottus]
```

### **2. Analytics:**
```
Comparar gastos entre grupos:
- Semana 1: Comida + Delivery = S/500
- Semana 2: Comida + Delivery = S/650
→ Incremento de 30%
```

### **3. Budgets:**
```
Definir presupuesto por grupo:
- Ocio (Entretenimiento + Restaurantes) = S/800/mes
- Esenciales (Comida + Transporte + Salud) = S/2000/mes
```

---

## 🚀 **Implementación en Clean Architecture**

### **Domain (ExpenseFilters):**
```python
merchant_ids: list[UUID]  # Multiple merchants
category_ids: list[UUID]  # Multiple categories
```

### **Infrastructure (Repository):**
```python
if filters.merchant_ids:
    conditions.append(ExpenseModel.merchant_id.in_(filters.merchant_ids))

if filters.category_ids:
    conditions.append(ExpenseModel.category_id.in_(filters.category_ids))
```

### **Application (Use Case):**
```python
filters = ExpenseFilters(
    merchant_ids=merchant_ids,  # Pass list
    category_ids=category_ids,  # Pass list
)
```

### **Presentation (API):**
```python
merchant_ids: list[uuid.UUID] | None = Query(None)
category_ids: list[uuid.UUID] | None = Query(None)
```

---

**¡Filtros múltiples implementados con Clean Architecture!** 🎯✨

