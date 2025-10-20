# 🔄 CRUD Completo de Expenses

**API completa para gestión de gastos con Clean Architecture.**

---

## 📡 **Endpoints Disponibles:**

| Método | Endpoint | Use Case | Descripción |
|--------|----------|----------|-------------|
| **POST** | `/expenses/from-text` | CreateExpenseFromText | Crear desde texto con ChatGPT |
| **GET** | `/mobile/expenses` | GetExpensesWithFilters | Listar con filtros múltiples |
| **GET** | `/mobile/expenses/{id}` | GetExpenseById | Ver detalles |
| **PUT** | `/mobile/expenses/{id}` | UpdateExpense | Editar expense |
| **DELETE** | `/mobile/expenses/{id}` | DeleteExpense | Eliminar expense |
| **GET** | `/mobile/expenses/stats` | GetExpenseStats | Estadísticas |

---

## 📝 **Ejemplos de Uso:**

### **1. CREATE - Crear Expense**

```bash
POST /api/v1/expenses/from-text
Content-Type: application/json
Authorization: Bearer {token}

{
  "text": "Almorcé en Pardo's Chicken, 50 soles"
}

Response: 201 Created
{
  "expense": {
    "id": "uuid",
    "amount": -50.00,
    "currency": "PEN",
    "title": "Almuerzo",
    "merchant": {
      "display_name": "Pardo's Chicken"
    },
    "category": {
      "name": "Comida",
      "full_path": "Comida"
    }
  },
  "setup_metadata": {
    "category_created": false,
    "merchant_created": true,
    "cache_invalidated": true
  }
}
```

---

### **2. READ - Listar Expenses (con filtros)**

```bash
GET /api/v1/mobile/expenses?\
page=1&\
page_size=20&\
category_ids=uuid1&\
category_ids=uuid2&\
merchant_ids=uuid3&\
start_date=2025-10-01&\
end_date=2025-10-31&\
sort_by=spent_at&\
sort_order=desc

Response: 200 OK
{
  "expenses": [
    {
      "id": "uuid",
      "amount": -50.00,
      "currency": "PEN",
      "spent_at": "2025-10-20T12:30:00Z",
      "title": "Almuerzo",
      "category": { ... },
      "merchant": { ... }
    }
  ],
  "total": 150,
  "page": 1,
  "page_size": 20,
  "total_pages": 8,
  "has_next": true,
  "has_prev": false
}
```

---

### **3. READ - Ver Expense Individual**

```bash
GET /api/v1/mobile/expenses/{expense_id}
Authorization: Bearer {token}

Response: 200 OK
{
  "id": "uuid",
  "amount": -50.00,
  "currency": "PEN",
  "spent_at": "2025-10-20T12:30:00Z",
  "title": "Almuerzo en Pardo's",
  "notes": "Con postres",
  "category": {
    "id": "uuid",
    "name": "Comida",
    "full_path": "Comida",
    "icon": "🍽️"
  },
  "merchant": {
    "id": "uuid",
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  },
  "payment_method": null,
  "raw_text": "Almorcé en Pardo's Chicken, 50 soles",
  "nlp_confidence": 0.95,
  "needs_review": false,
  "source": "text_api",
  "created_at": "2025-10-20T12:31:00Z"
}
```

---

### **4. UPDATE - Editar Expense**

```bash
PUT /api/v1/mobile/expenses/{expense_id}
Content-Type: application/json
Authorization: Bearer {token}

{
  "amount": -75.50,
  "title": "Almuerzo actualizado",
  "notes": "Con postres y bebida",
  "category_id": "uuid-new-category"
}

Response: 200 OK
{
  "id": "uuid",
  "amount": -75.50,
  "currency": "PEN",
  "title": "Almuerzo actualizado",
  "notes": "Con postres y bebida",
  "needs_review": true,  ← Marcado para revisión (cambio significativo)
  ...
}
```

**Características:**
- ✅ **Partial update** - Solo actualiza campos enviados
- ✅ **Validación** - Business rules en domain layer
- ✅ **Auto-review** - Cambios significativos marcan para revisión
- ✅ **Autorización** - Solo el dueño puede editar

---

### **5. DELETE - Eliminar Expense**

```bash
DELETE /api/v1/mobile/expenses/{expense_id}
Authorization: Bearer {token}

Response: 204 No Content
(Sin body)
```

**Características:**
- ✅ **Autorización** - Solo el dueño puede eliminar
- ✅ **404** si no existe
- ✅ **403** si no es dueño
- ✅ **204** si se eliminó correctamente

---

## 📱 **Implementación en Flutter:**

### **Update Expense:**

```dart
class ExpenseService {
  Future<ExpenseResponse?> updateExpense({
    required String id,
    double? amount,
    String? title,
    String? notes,
    String? categoryId,
    String? merchantId,
  }) async {
    final body = <String, dynamic>{};

    if (amount != null) body['amount'] = amount;
    if (title != null) body['title'] = title;
    if (notes != null) body['notes'] = notes;
    if (categoryId != null) body['category_id'] = categoryId;
    if (merchantId != null) body['merchant_id'] = merchantId;

    final response = await http.put(
      Uri.parse('$baseUrl/mobile/expenses/$id'),
      headers: {
        'Authorization': 'Bearer $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode(body),
    );

    if (response.statusCode == 200) {
      return ExpenseResponse.fromJson(jsonDecode(response.body));
    } else if (response.statusCode == 403) {
      throw Exception('No autorizado para editar este gasto');
    } else if (response.statusCode == 404) {
      throw Exception('Gasto no encontrado');
    }

    throw Exception('Error al actualizar gasto');
  }

  Future<bool> deleteExpense(String id) async {
    final response = await http.delete(
      Uri.parse('$baseUrl/mobile/expenses/$id'),
      headers: {'Authorization': 'Bearer $token'},
    );

    if (response.statusCode == 204) {
      return true;  // Deleted successfully
    } else if (response.statusCode == 403) {
      throw Exception('No autorizado para eliminar este gasto');
    } else if (response.statusCode == 404) {
      return false;  // Not found
    }

    throw Exception('Error al eliminar gasto');
  }
}
```

### **UI de Edición:**

```dart
class EditExpenseScreen extends StatefulWidget {
  final Expense expense;

  EditExpenseScreen({required this.expense});

  @override
  _EditExpenseScreenState createState() => _EditExpenseScreenState();
}

class _EditExpenseScreenState extends State<EditExpenseScreen> {
  late TextEditingController amountController;
  late TextEditingController titleController;
  late TextEditingController notesController;
  String? selectedCategoryId;
  String? selectedMerchantId;

  @override
  void initState() {
    super.initState();
    amountController = TextEditingController(
      text: widget.expense.amount.abs().toString()
    );
    titleController = TextEditingController(text: widget.expense.title);
    notesController = TextEditingController(text: widget.expense.notes ?? '');
    selectedCategoryId = widget.expense.categoryId;
    selectedMerchantId = widget.expense.merchantId;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Editar Gasto'),
        actions: [
          // Delete button
          IconButton(
            icon: Icon(Icons.delete, color: Colors.red),
            onPressed: _confirmDelete,
          ),
        ],
      ),
      body: ListView(
        padding: EdgeInsets.all(16),
        children: [
          // Amount
          TextField(
            controller: amountController,
            decoration: InputDecoration(labelText: 'Monto'),
            keyboardType: TextInputType.number,
          ),

          SizedBox(height: 16),

          // Title
          TextField(
            controller: titleController,
            decoration: InputDecoration(labelText: 'Título'),
          ),

          SizedBox(height: 16),

          // Notes
          TextField(
            controller: notesController,
            decoration: InputDecoration(labelText: 'Notas'),
            maxLines: 3,
          ),

          SizedBox(height: 16),

          // Category
          DropdownButton<String>(
            value: selectedCategoryId,
            hint: Text('Categoría'),
            items: categories.map((cat) {
              return DropdownMenuItem(
                value: cat.id,
                child: Text(cat.name),
              );
            }).toList(),
            onChanged: (value) {
              setState(() => selectedCategoryId = value);
            },
          ),

          SizedBox(height: 24),

          // Save button
          ElevatedButton(
            onPressed: _saveChanges,
            child: Text('Guardar Cambios'),
          ),
        ],
      ),
    );
  }

  Future<void> _saveChanges() async {
    try {
      final updated = await ExpenseService().updateExpense(
        id: widget.expense.id,
        amount: -double.parse(amountController.text),  // Negative for expense
        title: titleController.text,
        notes: notesController.text.isEmpty ? null : notesController.text,
        categoryId: selectedCategoryId,
        merchantId: selectedMerchantId,
      );

      if (updated != null) {
        Navigator.pop(context, updated);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Gasto actualizado')),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
      );
    }
  }

  Future<void> _confirmDelete() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Eliminar gasto'),
        content: Text('¿Estás seguro de que quieres eliminar este gasto?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text('Cancelar'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            style: TextButton.styleFrom(foregroundColor: Colors.red),
            child: Text('Eliminar'),
          ),
        ],
      ),
    );

    if (confirmed == true) {
      await _deleteExpense();
    }
  }

  Future<void> _deleteExpense() async {
    try {
      final deleted = await ExpenseService().deleteExpense(widget.expense.id);

      if (deleted) {
        Navigator.pop(context, 'deleted');
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Gasto eliminado')),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
      );
    }
  }
}
```

---

## 🧪 **Testing:**

### **Update Expense:**
```bash
# Login
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}' \
  | jq -r '.access_token')

# Create expense first
EXPENSE_ID=$(curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text": "Comí pizza, 40 soles"}' \
  | jq -r '.expense.id')

# Update expense
curl -X PUT http://localhost:8000/api/v1/mobile/expenses/$EXPENSE_ID \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": -55.00,
    "title": "Pizza actualizada",
    "notes": "Con bebida"
  }' | jq .
```

### **Delete Expense:**
```bash
# Delete expense
curl -X DELETE http://localhost:8000/api/v1/mobile/expenses/$EXPENSE_ID \
  -H "Authorization: Bearer $TOKEN" \
  -v

# Expected: HTTP 204 No Content
```

---

## ✅ **Reglas de Negocio:**

### **Update:**
- ✅ Solo el dueño puede editar
- ✅ Partial update (solo campos enviados)
- ✅ Cambios significativos → `needs_review = true`
- ✅ Validación de business rules (domain layer)

### **Delete:**
- ✅ Solo el dueño puede eliminar
- ✅ Returns 204 si se eliminó
- ✅ Returns 404 si no existe
- ✅ Returns 403 si no autorizado

---

## 🎯 **HTTP Status Codes:**

| Operación | Success | Not Found | Unauthorized | Validation Error |
|-----------|---------|-----------|--------------|------------------|
| **Create** | 201 | - | - | 422 |
| **Read** | 200 | 404 | 403 | - |
| **Update** | 200 | 404 | 403 | 422 |
| **Delete** | 204 | 404 | 403 | - |

---

## 🏛️ **Clean Architecture:**

```
PUT /mobile/expenses/{id}
  ↓
Endpoint (Presentation)
  ↓
UpdateExpense (Use Case)
  ├─ Load expense
  ├─ Check authorization
  ├─ Update fields
  ├─ Validate business rules
  └─ Persist
  ↓
ExpenseRepository (Infrastructure)
  └─ SQLAlchemy update
```

---

**¡CRUD completo de Expenses implementado!** ✅

