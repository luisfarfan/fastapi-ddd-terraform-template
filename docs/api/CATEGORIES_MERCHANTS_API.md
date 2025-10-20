# 📂 API de Categorías y Merchants

**APIs para que la app mobile conozca las categorías y merchants del usuario.**

---

## 🎯 **Propósito**

Estas APIs permiten a la app mobile:
1. **Listar categorías disponibles** (globales + personales del usuario)
2. **Listar merchants del usuario** (con estadísticas)
3. **Filtrar expenses** usando estas categorías y merchants

---

## 📡 **Endpoints**

### **1. Categorías**

#### **GET /api/v1/categories**
Lista todas las categorías disponibles para el usuario.

**Query Parameters:**
- `include_empty` (bool, default: false) - Incluir categorías sin gastos

**Response:**
```json
{
  "categories": [
    {
      "id": "uuid",
      "name": "Comida",
      "icon": "🍽️",
      "color": "#FF6B6B",
      "kind": "expense",
      "parent_id": null,
      "parent_name": null,
      "full_path": "Comida",
      "is_global": true,
      "expense_count": 15,
      "total_amount": 750.50,
      "children": [],
      "created_at": "2025-10-01T00:00:00Z"
    },
    {
      "id": "uuid",
      "name": "Veterinaria",
      "icon": "🐾",
      "color": "#A0AEC0",
      "kind": "expense",
      "parent_id": "health-uuid",
      "parent_name": "Salud",
      "full_path": "Salud > Veterinaria",
      "is_global": false,
      "expense_count": 3,
      "total_amount": 450.00,
      "children": [],
      "created_at": "2025-10-15T10:30:00Z"
    }
  ],
  "total": 12,
  "has_personal_categories": true
}
```

**Casos de Uso:**
- Mostrar lista de categorías en un filtro
- Mostrar categorías con sus contadores
- Identificar categorías personales vs globales

---

#### **GET /api/v1/categories/tree**
Obtener categorías en estructura jerárquica (árbol).

**Response:**
```json
{
  "tree": [
    {
      "id": "uuid",
      "name": "Salud",
      "icon": "🏥",
      "color": "#48BB78",
      "kind": "expense",
      "is_global": true,
      "expense_count": 8,
      "total_amount": 1200.00,
      "children": [
        {
          "id": "uuid",
          "name": "Veterinaria",
          "icon": "🐾",
          "color": "#A0AEC0",
          "kind": "expense",
          "is_global": false,
          "expense_count": 3,
          "total_amount": 450.00,
          "children": []
        },
        {
          "id": "uuid",
          "name": "Gimnasio",
          "icon": "💪",
          "color": "#A0AEC0",
          "kind": "expense",
          "is_global": false,
          "expense_count": 5,
          "total_amount": 750.00,
          "children": []
        }
      ]
    }
  ],
  "total_categories": 12,
  "total_levels": 2
}
```

**Casos de Uso:**
- Mostrar categorías en un TreeView
- Navegación jerárquica
- Dashboard con categorías agrupadas

---

#### **GET /api/v1/categories/{category_id}**
Obtener detalles de una categoría específica.

**Response:**
```json
{
  "id": "uuid",
  "name": "Veterinaria",
  "icon": "🐾",
  "color": "#A0AEC0",
  "kind": "expense",
  "parent_id": "health-uuid",
  "parent_name": "Salud",
  "full_path": "Salud > Veterinaria",
  "is_global": false,
  "expense_count": 3,
  "total_amount": 450.00,
  "children": [],
  "created_at": "2025-10-15T10:30:00Z"
}
```

---

### **2. Merchants**

#### **GET /api/v1/merchants**
Lista todos los merchants del usuario con estadísticas.

**Query Parameters:**
- `search` (string) - Buscar por nombre
- `sort_by` (string) - Campo de ordenamiento: `expense_count`, `total_amount`, `display_name` (default: `expense_count`)
- `sort_order` (string) - Orden: `asc`, `desc` (default: `desc`)
- `limit` (int) - Límite de resultados (default: 100, max: 500)

**Response:**
```json
{
  "merchants": [
    {
      "id": "uuid",
      "display_name": "Pardo's Chicken",
      "normalized_name": "pardos chicken",
      "expense_count": 12,
      "total_amount": 600.00,
      "avg_amount": 50.00,
      "last_expense_date": "2025-10-18T19:30:00Z",
      "top_category": "Comida",
      "created_at": "2025-09-01T00:00:00Z"
    },
    {
      "id": "uuid",
      "display_name": "Wong",
      "normalized_name": "wong",
      "expense_count": 25,
      "total_amount": 2500.00,
      "avg_amount": 100.00,
      "last_expense_date": "2025-10-19T15:00:00Z",
      "top_category": "Supermercado",
      "created_at": "2025-08-15T00:00:00Z"
    }
  ],
  "total": 35,
  "top_merchants": [
    {
      "id": "uuid",
      "display_name": "Wong",
      "normalized_name": "wong",
      "expense_count": 25,
      "total_amount": 2500.00,
      "avg_amount": 100.00,
      "last_expense_date": "2025-10-19T15:00:00Z",
      "top_category": "Supermercado",
      "created_at": "2025-08-15T00:00:00Z"
    }
  ]
}
```

**Casos de Uso:**
- Mostrar lista de merchants en un filtro
- Top 10 merchants más frecuentes
- Buscar merchant específico
- Ordenar por gasto total o frecuencia

---

#### **GET /api/v1/merchants/{merchant_id}**
Obtener detalles completos de un merchant.

**Response:**
```json
{
  "id": "uuid",
  "display_name": "Pardo's Chicken",
  "normalized_name": "pardos chicken",
  "expense_count": 12,
  "total_amount": 600.00,
  "avg_amount": 50.00,
  "last_expense_date": "2025-10-18T19:30:00Z",
  "first_expense_date": "2025-09-01T12:00:00Z",
  "top_categories": [
    {
      "category": "Comida",
      "count": 10,
      "total": 500.00
    },
    {
      "category": "Delivery",
      "count": 2,
      "total": 100.00
    }
  ],
  "monthly_spending": [
    {
      "month": "2025-10",
      "count": 5,
      "total": 250.00
    },
    {
      "month": "2025-09",
      "count": 7,
      "total": 350.00
    }
  ],
  "created_at": "2025-09-01T00:00:00Z"
}
```

**Casos de Uso:**
- Vista detallada de un merchant
- Análisis de gastos por merchant
- Gráfico de tendencia mensual

---

## 📱 **Integración en Flutter**

### **Ejemplo 1: Cargar Categorías para Filtro**

```dart
class CategoryService {
  Future<List<CategoryWithStats>> getCategories({bool includeEmpty = false}) async {
    final response = await http.get(
      Uri.parse('$baseUrl/categories?include_empty=$includeEmpty'),
      headers: {'Authorization': 'Bearer $token'},
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return (data['categories'] as List)
          .map((c) => CategoryWithStats.fromJson(c))
          .toList();
    }

    throw Exception('Failed to load categories');
  }

  Future<CategoryTree> getCategoryTree() async {
    final response = await http.get(
      Uri.parse('$baseUrl/categories/tree'),
      headers: {'Authorization': 'Bearer $token'},
    );

    if (response.statusCode == 200) {
      return CategoryTree.fromJson(jsonDecode(response.body));
    }

    throw Exception('Failed to load category tree');
  }
}
```

---

### **Ejemplo 2: Cargar Merchants para Filtro**

```dart
class MerchantService {
  Future<List<MerchantWithStats>> getMerchants({
    String? search,
    String sortBy = 'expense_count',
    String sortOrder = 'desc',
    int limit = 100,
  }) async {
    final queryParams = {
      if (search != null) 'search': search,
      'sort_by': sortBy,
      'sort_order': sortOrder,
      'limit': limit.toString(),
    };

    final uri = Uri.parse('$baseUrl/merchants')
        .replace(queryParameters: queryParams);

    final response = await http.get(
      uri,
      headers: {'Authorization': 'Bearer $token'},
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return (data['merchants'] as List)
          .map((m) => MerchantWithStats.fromJson(m))
          .toList();
    }

    throw Exception('Failed to load merchants');
  }
}
```

---

### **Ejemplo 3: UI de Filtros**

```dart
class ExpenseFilterScreen extends StatefulWidget {
  @override
  _ExpenseFilterScreenState createState() => _ExpenseFilterScreenState();
}

class _ExpenseFilterScreenState extends State<ExpenseFilterScreen> {
  List<CategoryWithStats> categories = [];
  List<MerchantWithStats> merchants = [];

  String? selectedCategoryId;
  String? selectedMerchantId;

  @override
  void initState() {
    super.initState();
    _loadFilters();
  }

  Future<void> _loadFilters() async {
    final catService = CategoryService();
    final merService = MerchantService();

    final [cats, mers] = await Future.wait([
      catService.getCategories(),
      merService.getMerchants(limit: 50),
    ]);

    setState(() {
      categories = cats;
      merchants = mers;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Filtros')),
      body: Column(
        children: [
          // Category Filter
          DropdownButton<String>(
            hint: Text('Seleccionar categoría'),
            value: selectedCategoryId,
            items: categories.map((cat) {
              return DropdownMenuItem(
                value: cat.id,
                child: Row(
                  children: [
                    Text(cat.icon ?? '📦'),
                    SizedBox(width: 8),
                    Text(cat.full_path),
                    SizedBox(width: 8),
                    Text('(${cat.expense_count})',
                         style: TextStyle(color: Colors.grey)),
                  ],
                ),
              );
            }).toList(),
            onChanged: (value) {
              setState(() => selectedCategoryId = value);
            },
          ),

          // Merchant Filter
          DropdownButton<String>(
            hint: Text('Seleccionar merchant'),
            value: selectedMerchantId,
            items: merchants.map((mer) {
              return DropdownMenuItem(
                value: mer.id,
                child: Row(
                  children: [
                    Text(mer.display_name),
                    SizedBox(width: 8),
                    Text('(${mer.expense_count})',
                         style: TextStyle(color: Colors.grey)),
                  ],
                ),
              );
            }).toList(),
            onChanged: (value) {
              setState(() => selectedMerchantId = value);
            },
          ),

          // Apply Filter Button
          ElevatedButton(
            onPressed: () {
              Navigator.pop(context, {
                'category_id': selectedCategoryId,
                'merchant_id': selectedMerchantId,
              });
            },
            child: Text('Aplicar Filtros'),
          ),
        ],
      ),
    );
  }
}
```

---

### **Ejemplo 4: Usar Filtros en Expense List**

```dart
class ExpenseListScreen extends StatefulWidget {
  @override
  _ExpenseListScreenState createState() => _ExpenseListScreenState();
}

class _ExpenseListScreenState extends State<ExpenseListScreen> {
  String? categoryFilter;
  String? merchantFilter;

  Future<void> _showFilters() async {
    final filters = await Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => ExpenseFilterScreen()),
    );

    if (filters != null) {
      setState(() {
        categoryFilter = filters['category_id'];
        merchantFilter = filters['merchant_id'];
      });
      _loadExpenses();
    }
  }

  Future<void> _loadExpenses() async {
    final queryParams = {
      if (categoryFilter != null) 'category_id': categoryFilter!,
      if (merchantFilter != null) 'merchant_id': merchantFilter!,
      'page': '1',
      'page_size': '20',
    };

    // Call mobile expenses API with filters
    final response = await http.get(
      Uri.parse('$baseUrl/mobile/expenses')
          .replace(queryParameters: queryParams),
      headers: {'Authorization': 'Bearer $token'},
    );

    // Process response...
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Gastos'),
        actions: [
          IconButton(
            icon: Icon(Icons.filter_list),
            onPressed: _showFilters,
          ),
        ],
      ),
      body: ExpenseListView(),
    );
  }
}
```

---

## 🔍 **Campos Importantes**

### **CategoryWithStats:**
- `full_path` - Ruta completa (ej: "Salud > Veterinaria") para mostrar
- `is_global` - Si es categoría global o personal del usuario
- `expense_count` - Para mostrar contador de gastos
- `total_amount` - Total gastado en esa categoría
- `children` - Subcategorías (para TreeView)

### **MerchantWithStats:**
- `expense_count` - Frecuencia de visitas
- `total_amount` - Total gastado
- `avg_amount` - Promedio por visita
- `last_expense_date` - Última vez que fue
- `top_category` - Categoría más común

---

## 📊 **Casos de Uso en la App**

### **1. Filtros de Expenses:**
```
Usuario abre "Gastos"
  → Presiona botón "Filtros"
  → App carga categorías: GET /categories
  → App carga merchants: GET /merchants
  → Usuario selecciona "Comida" y "Pardo's"
  → App filtra expenses con esos parámetros
```

### **2. Dashboard de Categorías:**
```
Usuario abre "Estadísticas"
  → App carga: GET /categories/tree
  → Muestra árbol de categorías con gasto total
  → Usuario hace tap en "Salud"
  → Expande para ver "Veterinaria", "Gimnasio"
```

### **3. Top Merchants:**
```
Usuario abre "Merchants"
  → App carga: GET /merchants?sort_by=expense_count&limit=10
  → Muestra top 10 merchants más frecuentes
  → Usuario hace tap en "Wong"
  → GET /merchants/{id} para ver detalles
  → Muestra gráfico de gasto mensual
```

### **4. Búsqueda de Merchant:**
```
Usuario escribe "pardo" en búsqueda
  → App llama: GET /merchants?search=pardo
  → Muestra resultados filtrados
  → Usuario selecciona "Pardo's Chicken"
  → Ve todos los gastos en ese merchant
```

---

## 🎨 **UI/UX Sugerencias**

### **Categorías:**
```
[ ] Mostrar icono + nombre + contador
[ ] Colores para identificar categorías
[ ] Badge "Personal" para categorías creadas por el usuario
[ ] TreeView expandible para jerarquías
[ ] Ordenar por gasto total o por nombre
```

### **Merchants:**
```
[ ] Lista con foto (si está disponible)
[ ] Mostrar última visita
[ ] Badge con frecuencia (ej: "12 visitas")
[ ] Top 5 merchants destacados
[ ] Búsqueda con autocompletado
```

---

## 🧪 **Testing**

### **Categorías:**
```bash
# Listar todas
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/categories | jq .

# Árbol de categorías
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/categories/tree | jq .

# Categoría específica
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/categories/{id} | jq .
```

### **Merchants:**
```bash
# Listar todos
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/merchants | jq .

# Buscar
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/merchants?search=pardo" | jq .

# Ordenar por gasto total
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/merchants?sort_by=total_amount&sort_order=desc" | jq .

# Merchant específico
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/merchants/{id} | jq .
```

---

## 🚀 **Próximos Pasos**

1. ✅ APIs de categorías creadas
2. ✅ APIs de merchants creadas
3. ⏳ Integrar en app Flutter
4. ⏳ Crear filtros en UI
5. ⏳ Testing de filtros combinados

---

**¡Las APIs están listas para que Flutter las consuma!** 📱✨

