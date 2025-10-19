# Luppa - AI-Powered Expense Tracking App

## 🎯 **¿Qué es Luppa?**

Luppa es una aplicación de gestión de gastos personales que permite a los usuarios registrar sus gastos de forma **natural y automática** usando inteligencia artificial.

### **Funcionalidad Principal:**
El usuario envía un mensaje de texto (y próximamente audio) describiendo su gasto en lenguaje natural, por ejemplo:

> "Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles"

**ChatGPT procesa automáticamente:**
- 💰 Monto: 50 soles (PEN)
- 🏪 Merchant: "Pardo's Chicken"
- 🏷️ Categoría: "Comida > Restaurantes" (detectada por alias "pollo a la brasa")
- 📅 Fecha: Hoy
- ✅ Crea el gasto automáticamente

---

## 🏗️ **Arquitectura Actual:**

### **Backend:** FastAPI (Python 3.12)
- API REST con autenticación JWT
- Base de datos PostgreSQL
- Integración con OpenAI (ChatGPT + Whisper)
- Procesamiento asíncrono

### **Base de Datos:** PostgreSQL (11 tablas)
1. `users` - Usuarios autenticados
2. `user_sessions` - Sesiones JWT
3. `categories` - Categorías jerárquicas (árbol)
4. `category_aliases` - ~90 aliases para matching IA
5. `tags` - Etiquetas
6. `payment_methods` - Métodos de pago
7. `merchants` - Comercios (con normalización)
8. `expenses` - Gastos/ingresos (tabla principal)
9. `expense_tags` - Relación many-to-many
10. `audio_messages` - Audios procesados (para futuro)

---

## 🔑 **API Endpoints Disponibles:**

### **Autenticación:**
- `POST /api/v1/auth/register` - Registrar usuario
- `POST /api/v1/auth/login` - Login (retorna access_token + refresh_token)
- `POST /api/v1/auth/refresh` - Renovar token
- `POST /api/v1/auth/logout` - Cerrar sesión

### **Usuario:**
- `GET /api/v1/users/me` - Perfil del usuario
- `PUT /api/v1/users/me` - Actualizar perfil
- `PATCH /api/v1/users/me/password` - Cambiar contraseña
- `GET /api/v1/users/me/sessions` - Ver sesiones activas

### **Expenses (Gastos) - CORE:**
- `POST /api/v1/expenses/from-text` - ⭐ **PRINCIPAL:** Crear gasto desde texto natural
  - Input: `{"text": "Cené en Pardo's, 50 soles"}`
  - ChatGPT extrae datos automáticamente
  - Crea merchant y categoría si no existen
  - Retorna expense completo

- `POST /api/v1/expenses/from-text/extract` - Preview (solo extrae, no crea)

### **Merchants (Comercios):**
- `GET /api/v1/merchants` - Listar merchants con estadísticas
  - Parámetros: `page`, `page_size`, `search`, `order_by`
  - Incluye: total gastado, promedio, última visita

- `GET /api/v1/merchants/{id}` - Detalle de merchant
- `POST /api/v1/merchants` - Crear merchant
- `PUT /api/v1/merchants/{id}` - Actualizar merchant
- `DELETE /api/v1/merchants/{id}` - Eliminar merchant

---

## 📊 **Modelos de Datos Principales:**

### **User:**
```typescript
{
  id: UUID
  email: string (único)
  full_name: string
  is_active: boolean
  created_at: DateTime
}
```

### **Expense:**
```typescript
{
  id: UUID
  user_id: UUID
  amount: Decimal  // Negativo para gastos, positivo para ingresos
  currency: string  // "PEN", "USD", "EUR"
  spent_at: DateTime
  title: string
  notes?: string

  // Relaciones
  merchant_id?: UUID
  merchant?: Merchant
  category_id?: UUID
  category?: Category

  // IA/NLP
  raw_text?: string  // Texto original del usuario
  nlp_confidence?: Decimal  // 0.0 a 1.0
  needs_review: boolean  // true si confidence < 0.8

  // Metadata
  source?: string  // "text_api", "whatsapp_audio", "manual"
  created_at: DateTime
}
```

### **Merchant:**
```typescript
{
  id: UUID
  user_id: UUID
  display_name: string  // "Pardo's Chicken"
  normalized_name: string  // "pardos chicken" (sin tildes, minúsculas)
  created_at: DateTime

  // Estadísticas (en endpoints)
  stats?: {
    total_expenses: number
    total_spent: Decimal
    avg_expense: Decimal
    last_expense_date?: DateTime
    first_expense_date?: DateTime
  }
}
```

### **Category:**
```typescript
{
  id: UUID
  user_id: UUID
  parent_id?: UUID  // Jerarquía (null = root)
  name: string
  kind: "expense" | "income"
  color?: string
  icon?: string
  created_at: DateTime
}
```

---

## 🎨 **Categorías Predefinidas (Seeds):**

El sistema viene con 9 categorías principales y 30+ subcategorías:

1. **Comida** 🍽️
   - Restaurantes, Supermercado, Delivery, Cafetería, Bar

2. **Transporte** 🚗
   - Taxi/Uber, Gasolina, Estacionamiento, Pasajes, Mantenimiento

3. **Entretenimiento** 🎮
   - Streaming, Cine, Eventos, Hobbies

4. **Servicios** 💡
   - Luz, Agua, Internet, Teléfono, Gas

5. **Salud** 🏥
   - Medicinas, Doctor, Gym, Seguro

6. **Compras** 🛍️
   - Ropa, Electrónica, Casa, Personal

7. **Educación** 📚
   - Cursos, Libros, Materiales

8. **Ingresos** 💰
   - Salario, Freelance, Inversiones, Otros

9. **Otros Gastos** 📦

---

## 🧠 **Inteligencia Artificial:**

### **Matching de Categorías por Aliases:**
- "pollo a la brasa" → Comida/Restaurantes
- "uber", "taxi" → Transporte/Taxi-Uber
- "netflix" → Entretenimiento/Streaming
- "inkafarma" → Salud/Medicinas
- "plaza vea", "wong" → Comida/Supermercado

Total: ~90 aliases predefinidos en español (optimizado para Perú)

### **Normalización de Merchants:**
Evita duplicados:
- "Pardo's" → normalizado: "pardos"
- "Pardo's Chicken" → normalizado: "pardos chicken"
- "PARDOS chicken" → normalizado: "pardos chicken"

Todos se agrupan como el mismo merchant.

---

## 🔐 **Autenticación:**

**Tipo:** JWT (JSON Web Tokens)
- **Access Token:** 30 minutos (para requests)
- **Refresh Token:** 30 días (para renovar)

**Header en requests:**
```
Authorization: Bearer {access_token}
```

---

## 🌐 **API Base URL:**

**Desarrollo:** `http://localhost:8000`
**Producción:** (por definir)

**Documentación interactiva:** `http://localhost:8000/docs` (Swagger UI)

---

## 🎯 **Flujo Principal de la App:**

```
1. USUARIO SE REGISTRA
   → POST /auth/register
   → Recibe access_token + refresh_token

2. SEED CATEGORÍAS (primera vez)
   → Llamar endpoint de seed (cuando lo creemos)
   → Carga 30+ categorías y aliases

3. CREAR GASTO (¡Lo más importante!)
   → Usuario escribe: "Cené en Pardo's, 50 soles"
   → POST /expenses/from-text {"text": "..."}
   → ChatGPT extrae datos
   → API crea merchant si no existe
   → API encuentra categoría por alias
   → Retorna expense completo

4. VER MERCHANTS
   → GET /merchants
   → Lista ordenada por gasto total
   → Muestra estadísticas

5. VER EXPENSES
   → GET /expenses (cuando lo creemos)
   → Lista con filtros
   → Agrupado por categoría/merchant
```

---

## 📱 **Funcionalidades para la App Flutter:**

### **Pantallas Sugeridas:**

1. **Login/Register** ✅ (endpoints listos)

2. **Home/Dashboard**
   - Resumen del mes
   - Gasto total
   - Top 3 categorías
   - Top 3 merchants

3. **Crear Gasto (Principal)** ✅ (endpoint listo)
   - Input de texto libre
   - Botón "Agregar Gasto"
   - Preview de lo que extrajo ChatGPT
   - Confirmación

4. **Lista de Gastos**
   - Por fecha (descendente)
   - Filtros: categoría, merchant, fecha
   - Swipe para editar/eliminar

5. **Merchants** ✅ (endpoints listos)
   - Lista de comercios
   - Estadísticas por merchant
   - Gráfico de barras

6. **Categorías**
   - Vista de árbol
   - Gasto por categoría
   - Gráfico de dona/pie

7. **Perfil**
   - Datos del usuario
   - Cambiar contraseña
   - Cerrar sesión

---

## 🔧 **Configuración Técnica:**

### **API Key de OpenAI:**
La app Flutter NO necesita la API key. Todo el procesamiento con ChatGPT se hace en el backend.

### **Autenticación:**
1. Login → guardar `access_token` y `refresh_token` (SecureStorage)
2. Incluir `access_token` en header de cada request
3. Si expira (401) → usar `refresh_token` para renovar

### **Monedas Soportadas:**
- PEN (Soles peruanos)
- USD (Dólares)
- EUR (Euros)

---

## 📊 **Estructura de Responses Importantes:**

### **Expense creado desde texto:**
```json
{
  "id": "uuid",
  "amount": -50.00,
  "currency": "PEN",
  "title": "Cena en Pardo's Chicken",
  "merchant": {
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  },
  "category": {
    "name": "Restaurantes",
    "parent_name": "Comida",
    "full_path": "Comida/Restaurantes",
    "icon": "🍴"
  },
  "nlp_confidence": 0.95,
  "needs_review": false,
  "spent_at": "2025-10-17T22:30:00Z"
}
```

### **Merchant con estadísticas:**
```json
{
  "id": "uuid",
  "display_name": "Pardo's Chicken",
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

## 🎨 **UI/UX Sugerencias:**

### **Al crear gasto:**
1. Usuario escribe texto libre
2. Mostrar loading mientras ChatGPT procesa
3. Mostrar preview:
   - "✅ Detecté: S/50 en Pardo's Chicken (Restaurantes)"
   - Si `needs_review`: "⚠️ Revisa este gasto (confianza baja)"
4. Botón confirmar

### **Al listar merchants:**
1. Ordenar por gasto total (default)
2. Mostrar icono de categoría más frecuente
3. Badge con "S/450 en 8 visitas"
4. Última visita "hace 2 días"

### **Colores:**
Usar los colores de las categorías (vienen en hex):
- Comida: #FF6B6B
- Transporte: #4ECDC4
- Entretenimiento: #95E1D3
- Servicios: #FFD93D
- Salud: #6BCF7F
- etc.

---

## 🚀 **Próximos Endpoints (Por Implementar):**

- `GET /api/v1/expenses` - Listar expenses con filtros
- `GET /api/v1/expenses/{id}` - Ver detalle
- `PUT /api/v1/expenses/{id}` - Editar expense
- `DELETE /api/v1/expenses/{id}` - Eliminar expense
- `GET /api/v1/categories` - Listar categorías (árbol)
- `POST /api/v1/categories/seed` - Seed categorías para usuario
- `GET /api/v1/analytics/summary` - Dashboard/analytics

---

## 📝 **Información Técnica:**

**Backend URL:** `http://localhost:8000` (desarrollo)

**Stack Backend:**
- FastAPI (Python)
- PostgreSQL con asyncpg
- SQLAlchemy 2.0
- OpenAI API (ChatGPT + Whisper)
- JWT authentication

**Documentación API:** `http://localhost:8000/docs` (Swagger UI)

**Moneda principal:** PEN (Soles peruanos)
**Idioma:** Español
**Mercado:** Perú

---

## 🎯 **Features Clave para Flutter:**

### **MVP (Mínimo Viable):**
1. ✅ Login/Register
2. ✅ Crear gasto desde texto (con ChatGPT)
3. ✅ Ver lista de merchants con stats
4. 🔄 Ver lista de gastos (endpoint por crear)
5. 🔄 Dashboard/resumen mensual

### **Future Features:**
- 🎤 Crear gasto desde audio (grabación de voz)
- 📊 Analytics y gráficos
- 🏷️ Gestión de tags
- 💳 Gestión de métodos de pago
- 📅 Filtros por fecha
- 💰 Presupuestos
- 📤 Exportar datos

---

## 🔐 **Autenticación en Flutter:**

```dart
// 1. Login
final response = await dio.post('/auth/login', data: {
  'email': email,
  'password': password,
});

// 2. Guardar tokens (flutter_secure_storage)
await storage.write(key: 'access_token', value: response.data['access_token']);
await storage.write(key: 'refresh_token', value: response.data['refresh_token']);

// 3. Configurar interceptor para agregar token automáticamente
dio.interceptors.add(InterceptorsWrapper(
  onRequest: (options, handler) async {
    final token = await storage.read(key: 'access_token');
    options.headers['Authorization'] = 'Bearer $token';
    return handler.next(options);
  },
));
```

---

## 💡 **Ejemplo de Flujo en Flutter:**

### **Pantalla: Crear Gasto**

```dart
// Usuario escribe
TextField(
  hintText: "Ej: Cené en Pardo's, 50 soles",
  controller: textController,
)

// Al presionar "Crear"
Future<void> createExpense() async {
  setState(() => loading = true);

  // 1. Llamar API
  final response = await dio.post('/expenses/from-text', data: {
    'text': textController.text,
  });

  // 2. Mostrar resultado
  final expense = Expense.fromJson(response.data);

  // 3. Mostrar confirmación
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(
      content: Text(
        '✅ ${expense.currency} ${expense.amount.abs()} '
        'en ${expense.merchant?.displayName ?? "---"} '
        '(${expense.category?.name ?? "---"})'
      ),
    ),
  );

  setState(() => loading = false);
}
```

---

## 🎨 **Paleta de Colores Sugerida:**

```dart
// Basado en los colores de categorías
class AppColors {
  static const primary = Color(0xFF4ECDC4);  // Turquesa
  static const expense = Color(0xFFFF6B6B);  // Rojo (gastos)
  static const income = Color(0xFF38A169);   // Verde (ingresos)
  static const background = Color(0xFFF7F7F7);
  static const text = Color(0xFF2D3748);
  static const textLight = Color(0xFF718096);
}
```

---

## 📦 **Paquetes Flutter Recomendados:**

```yaml
dependencies:
  # HTTP
  dio: ^5.0.0

  # State Management
  flutter_riverpod: ^2.0.0  # o provider, bloc

  # Storage
  flutter_secure_storage: ^9.0.0

  # UI
  google_fonts: ^6.0.0
  fl_chart: ^0.66.0  # Gráficos
  shimmer: ^3.0.0  # Loading effects

  # Utils
  intl: ^0.19.0  # Formateo de fechas/números
  cached_network_image: ^3.3.0

  # Audio (futuro)
  record: ^5.0.0
  audioplayers: ^6.0.0
```

---

## 🔔 **Consideraciones Importantes:**

### **Montos Negativos:**
- En la API, los **gastos son negativos** (`amount: -50.00`)
- Los **ingresos son positivos** (`amount: 3000.00`)
- En la UI, mostrar siempre el valor absoluto con el signo apropiado

### **Confidence (Confianza IA):**
- `nlp_confidence >= 0.8` → ✅ Confiable
- `nlp_confidence < 0.8` → ⚠️ Mostrar badge "Revisar"
- Si `needs_review: true` → Permitir editar fácilmente

### **Merchants Duplicados:**
El backend maneja normalización automática, pero en UI:
- Mostrar siempre `display_name`
- Agrupar por `normalized_name` en analytics

---

## 📚 **Documentación Completa:**

- `README.md` - Overview del proyecto
- `QUICKSTART.md` - Guía de inicio rápido
- `docs/API_AUTH.md` - Autenticación detallada
- `docs/API_EXPENSES.md` - Endpoint de expenses con ejemplos
- `docs/API_MERCHANTS.md` - Endpoint de merchants
- `docs/DATABASE.md` - Schema completo de BD
- `docs/DEBUGGING.md` - Guía de debugging
- `EJEMPLO_USO.md` - Ejemplos de uso con curl

---

## 🎯 **Objetivo del Proyecto:**

Hacer que registrar gastos sea **tan fácil como enviar un mensaje**.

Sin formularios complicados, sin seleccionar categorías manualmente. Solo escribes naturalmente y la IA hace el resto.

**Target:** Usuarios en Perú que quieren trackear gastos sin fricción.

---

## 🚀 **Estado Actual:**

✅ Backend completo con IA
✅ Autenticación JWT
✅ Creación inteligente de gastos
✅ Merchants con estadísticas
✅ Base de datos PostgreSQL
✅ Categorización automática

**Siguiente:** App móvil en Flutter 📱

