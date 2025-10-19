# Luppa - Contexto para App Flutter

## 🎯 ¿Qué es Luppa?

App de gastos personales donde el usuario **escribe en lenguaje natural** y la IA crea el gasto automáticamente.

**Ejemplo:**
- Usuario escribe: "Cené en Pardo's, 50 soles"
- ChatGPT extrae: monto, merchant, categoría
- Se crea el gasto automáticamente

---

## 🌐 API Backend

**URL:** `http://localhost:8000`
**Docs:** `http://localhost:8000/docs`
**Auth:** JWT (Bearer token)

---

## 🔑 Endpoints Principales

### Autenticación:
```dart
POST /api/v1/auth/register
Body: {"email": "user@example.com", "full_name": "Name", "password": "pass123"}
Response: {id, email, full_name, is_active, created_at}

POST /api/v1/auth/login
Body: {"email": "user@example.com", "password": "pass123"}
Response: {"access_token": "...", "refresh_token": "...", "token_type": "bearer"}
```

### Crear Gasto (⭐ PRINCIPAL):
```dart
POST /api/v1/expenses/from-text
Headers: Authorization: Bearer {access_token}
Body: {"text": "Cené en Pardo's, 50 soles"}
Response: {
  id, amount: -50.00, currency: "PEN", title: "Cena en Pardo's Chicken",
  merchant: {display_name: "Pardo's Chicken"},
  category: {name: "Restaurantes", full_path: "Comida/Restaurantes", icon: "🍴"},
  nlp_confidence: 0.95, needs_review: false
}
```

### Listar Merchants:
```dart
GET /api/v1/merchants?page=1&page_size=50&order_by=total_spent
Response: {
  merchants: [{
    id, display_name, normalized_name,
    stats: {total_expenses, total_spent, avg_expense, last_expense_date}
  }],
  total, page, page_size, has_more
}
```

---

## 📱 Pantallas Necesarias

1. **Login/Register** - Autenticación simple
2. **Home** - Input de texto + botón "Crear Gasto"
3. **Merchants** - Lista de comercios con stats
4. **Profile** - Perfil y logout

---

## 🎨 UI/UX

### Pantalla Principal (Crear Gasto):
```
┌─────────────────────────┐
│  💰 Luppa              │
├─────────────────────────┤
│                         │
│  [Input de texto]       │
│  "Cené en Pardo's,      │
│   50 soles"             │
│                         │
│  [🚀 Crear Gasto]       │
│                         │
│  ─── Últimos Gastos ─── │
│  🍴 Pardo's    -S/50    │
│  🚕 Uber       -S/35    │
│  🛒 Wong       -S/120   │
└─────────────────────────┘
```

### Mostrar Preview antes de crear:
```
┌─────────────────────────┐
│  ✅ Detecté:            │
│                         │
│  💰 S/50.00             │
│  🏪 Pardo's Chicken     │
│  🍴 Restaurantes        │
│  📅 Hoy                 │
│                         │
│  [Confirmar] [Editar]   │
└─────────────────────────┘
```

---

## 💾 Modelos Dart

### User:
```dart
class User {
  final String id;
  final String email;
  final String fullName;
  final bool isActive;
  final DateTime createdAt;
}
```

### Expense:
```dart
class Expense {
  final String id;
  final double amount;  // Negativo para gastos
  final String currency;
  final DateTime spentAt;
  final String? title;
  final Merchant? merchant;
  final Category? category;
  final double? nlpConfidence;  // 0.0 a 1.0
  final bool needsReview;
}
```

### Merchant:
```dart
class Merchant {
  final String id;
  final String displayName;
  final MerchantStats? stats;
}

class MerchantStats {
  final int totalExpenses;
  final double totalSpent;
  final double avgExpense;
  final DateTime? lastExpenseDate;
}
```

### Category:
```dart
class Category {
  final String id;
  final String name;
  final String? parentName;
  final String fullPath;  // "Comida/Restaurantes"
  final String? icon;     // "🍴"
}
```

---

## 🔐 Autenticación

```dart
// 1. Login y guardar tokens
final loginResponse = await dio.post('/auth/login', data: loginData);
await secureStorage.write(key: 'access_token', value: loginResponse.data['access_token']);

// 2. Agregar token a todas las requests
dio.interceptors.add(InterceptorsWrapper(
  onRequest: (options, handler) async {
    final token = await secureStorage.read(key: 'access_token');
    if (token != null) {
      options.headers['Authorization'] = 'Bearer $token';
    }
    return handler.next(options);
  },
));

// 3. Manejar token expirado (401)
onError: (error, handler) async {
  if (error.response?.statusCode == 401) {
    // Refresh token o redirect a login
  }
  return handler.next(error);
}
```

---

## 💡 Feature Principal - Crear Gasto

```dart
Future<Expense> createExpenseFromText(String text) async {
  final response = await dio.post(
    '/api/v1/expenses/from-text',
    data: {'text': text},
  );
  return Expense.fromJson(response.data);
}

// Uso en UI:
onPressed: () async {
  final expense = await createExpenseFromText(textController.text);

  // Mostrar confirmación
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(content: Text('✅ ${expense.currency} ${expense.amount.abs()} creado')),
  );
}
```

---

## 🎨 Colores de Categorías

```dart
final categoryColors = {
  'Comida': Color(0xFFFF6B6B),
  'Transporte': Color(0xFF4ECDC4),
  'Entretenimiento': Color(0xFF95E1D3),
  'Servicios': Color(0xFFFFD93D),
  'Salud': Color(0xFF6BCF7F),
  'Compras': Color(0xFFC77DFF),
  'Educación': Color(0xFFF4A261),
  'Ingresos': Color(0xFF38A169),
};
```

---

## ⚠️ Consideraciones

1. **Montos negativos:** Gastos son negativos en API, mostrar con `abs()` en UI
2. **needs_review:** Si es `true`, mostrar badge "⚠️ Revisar"
3. **Moneda:** Soporta PEN, USD, EUR - mostrar símbolo correcto
4. **Loading:** Mostrar spinner mientras ChatGPT procesa (~2-3 segundos)

---

## 📦 Paquetes Flutter Necesarios

```yaml
dependencies:
  dio: ^5.0.0  # HTTP
  flutter_riverpod: ^2.0.0  # State management
  flutter_secure_storage: ^9.0.0  # Tokens
  google_fonts: ^6.0.0
  intl: ^0.19.0  # Formato de números/fechas
```

---

## 🎯 MVP - 3 Pantallas

1. **Login** → `POST /auth/login`
2. **Crear Gasto** → Input texto + `POST /expenses/from-text`
3. **Merchants** → `GET /merchants` (lista con stats)

---

**Eso es TODO lo que Cursor necesita saber.** 🚀

Cuando abras Cursor en Flutter, solo dile:
> "Lee FLUTTER_CONTEXT.md y ayúdame a crear la app"

