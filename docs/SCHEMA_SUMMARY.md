# Database Schema Summary

## 📊 Overview

El esquema de base de datos implementado para Luppa es un sistema completo de gestión de gastos/expenses con las siguientes características:

- **9 tablas** relacionales
- **Soporte multi-usuario** con aislamiento de datos
- **Jerarquía de categorías** (árbol recursivo)
- **Relaciones many-to-many** (expenses ↔ tags)
- **Datos de geolocalización**
- **Tracking de fuentes** (WhatsApp, manual, API)
- **Soporte NLP/AI** para procesamiento automático

## 🗃️ Tablas Implementadas

### 1. `users`
**Tabla principal de usuarios**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `email` | CITEXT (UK) | Email único, case-insensitive |
| `password_hash` | TEXT | Contraseña hasheada (bcrypt) |
| `full_name` | TEXT | Nombre completo |
| `is_active` | BOOLEAN | Estado de la cuenta |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Relaciones:** 1:N con todas las demás tablas

---

### 2. `user_sessions`
**Sesiones de autenticación (refresh tokens)**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `user_id` | UUID (FK) | Referencia a users |
| `refresh_token` | TEXT (UK) | Token único |
| `user_agent` | TEXT | Navegador/cliente |
| `ip_address` | INET | IP de origen |
| `expires_at` | TIMESTAMPTZ | Expiración del token |
| `revoked_at` | TIMESTAMPTZ | Revocación manual |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Relaciones:** N:1 con `users`

---

### 3. `categories`
**Categorías de gastos/ingresos (árbol jerárquico)**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `user_id` | UUID (FK) | Dueño de la categoría |
| `parent_id` | UUID (FK) | Categoría padre (self-ref) |
| `name` | TEXT | Nombre de la categoría |
| `kind` | TEXT | 'expense' o 'income' |
| `color` | TEXT | Color para UI |
| `icon` | TEXT | Icono/emoji |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Características:**
- ✅ Jerarquía recursiva (subcategorías ilimitadas)
- ✅ Separación de gastos e ingresos
- ✅ Personalización visual (color, icono)

**Relaciones:** 
- N:1 con `users`
- N:1 con `categories` (parent)
- 1:N con `categories` (children)
- 1:N con `expenses`

---

### 4. `category_aliases`
**Nombres alternativos para categorías (mejora matching NLP)**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `user_id` | UUID (FK) | Usuario (nullable = global) |
| `alias` | TEXT | Nombre alternativo |
| `category_id` | UUID (FK) | Categoría asociada |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Ejemplo:**
- Categoría: "Transporte"
- Aliases: "uber", "taxi", "colectivo", "transporte público"

**Relaciones:** 
- N:1 con `users` (nullable)
- N:1 con `categories`

---

### 5. `tags`
**Etiquetas para clasificación flexible**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `user_id` | UUID (FK) | Dueño del tag |
| `name` | TEXT | Nombre del tag |
| `color` | TEXT | Color para UI |
| `icon` | TEXT | Icono/emoji |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Constraints:**
- UNIQUE(user_id, name) - Nombres únicos por usuario

**Relaciones:** 
- N:1 con `users`
- N:M con `expenses` (via `expense_tags`)

---

### 6. `payment_methods`
**Métodos de pago**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `user_id` | UUID (FK) | Dueño del método |
| `name` | TEXT | Nombre del método |
| `type` | TEXT | 'card', 'cash', 'transfer', etc |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Constraints:**
- UNIQUE(user_id, name) - Nombres únicos por usuario

**Relaciones:** 
- N:1 con `users`
- 1:N con `expenses`

---

### 7. `merchants`
**Comercios/tiendas donde se realizaron gastos**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `user_id` | UUID (FK) | Dueño del merchant |
| `display_name` | TEXT | Nombre para mostrar |
| `normalized_name` | TEXT | Nombre normalizado |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Constraints:**
- UNIQUE(user_id, normalized_name) - Nombres normalizados únicos

**Uso:**
- `display_name`: "Starbucks Coffee Shop #123"
- `normalized_name`: "starbucks" (para matching)

**Relaciones:** 
- N:1 con `users`
- 1:N con `expenses`

---

### 8. `expenses`
**Tabla principal de gastos/ingresos** 💰

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID (PK) | Identificador único |
| `user_id` | UUID (FK) | Dueño del gasto |
| `category_id` | UUID (FK) | Categoría |
| `payment_method_id` | UUID (FK) | Método de pago |
| `merchant_id` | UUID (FK) | Comercio |
| `amount` | NUMERIC(14,2) | Monto (- gasto, + ingreso) |
| `currency` | TEXT | Código de moneda (USD, EUR) |
| `spent_at` | TIMESTAMPTZ | Cuándo ocurrió el gasto |
| `title` | TEXT | Título/descripción |
| `notes` | TEXT | Notas adicionales |
| `photo_url` | TEXT | URL de foto/recibo |
| `geo_lat` | NUMERIC(10,8) | Latitud |
| `geo_lng` | NUMERIC(11,8) | Longitud |
| `source` | TEXT | Origen ('whatsapp', 'manual', 'api') |
| `source_message_id` | TEXT (UK) | ID único del mensaje fuente |
| `raw_text` | TEXT | Texto original procesado |
| `nlp_confidence` | NUMERIC(5,4) | Confianza del NLP (0-1) |
| `needs_review` | BOOLEAN | Requiere revisión manual |
| `created_at` | TIMESTAMPTZ | Fecha de creación |

**Características especiales:**
- ✅ Montos negativos para gastos, positivos para ingresos
- ✅ Geolocalización opcional
- ✅ Tracking de fuente (WhatsApp, manual, etc)
- ✅ Soporte para procesamiento NLP/AI
- ✅ Flag de revisión manual
- ✅ Deduplicación por `source_message_id`

**Relaciones:** 
- N:1 con `users`, `categories`, `payment_methods`, `merchants`
- N:M con `tags` (via `expense_tags`)

---

### 9. `expense_tags`
**Tabla de asociación expenses ↔ tags (many-to-many)**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `expense_id` | UUID (PK, FK) | Referencia a expense |
| `tag_id` | UUID (PK, FK) | Referencia a tag |

**Composite Primary Key:** (expense_id, tag_id)

**Relaciones:** 
- N:1 con `expenses`
- N:1 con `tags`

---

## 🔑 Características Técnicas

### Tipos de Datos PostgreSQL

- **UUID** - IDs únicos universales
- **CITEXT** - Texto case-insensitive (emails)
- **INET** - Direcciones IP
- **TIMESTAMPTZ** - Timestamps con zona horaria
- **NUMERIC** - Decimales precisos (dinero, coordenadas)

### Índices

Todos los foreign keys están indexados para optimizar joins:
- `user_id` en todas las tablas
- `category_id`, `payment_method_id`, `merchant_id` en expenses
- `spent_at`, `created_at` para búsquedas por fecha
- `source_message_id` para deduplicación

### Constraints

- **Primary Keys**: UUID en todas las tablas
- **Unique Keys**: emails, tokens, nombres normalizados
- **Foreign Keys**: Con `ON DELETE CASCADE` o `SET NULL` según el caso
- **Unique Composites**: (user_id, name) en tags y payment_methods

### Cascadas

- **CASCADE**: user_sessions, categories, tags, etc (se eliminan con el user)
- **SET NULL**: expenses mantienen datos históricos aunque se elimine categoría/merchant

---

## 🎯 Casos de Uso

### 1. Registro de Gasto desde WhatsApp

```python
expense = Expense(
    user_id=user.id,
    amount=Decimal("-50.00"),
    currency="USD",
    spent_at=datetime.utcnow(),
    title="Almuerzo",
    source="whatsapp",
    source_message_id="whatsapp_msg_12345",
    raw_text="Gasté 50 dólares en almuerzo",
    nlp_confidence=Decimal("0.95"),
    category_id=food_category.id,
    merchant_id=restaurant.id,
)
```

### 2. Categorización Jerárquica

```
Gastos
├── Comida
│   ├── Restaurantes
│   ├── Supermercado
│   └── Delivery
├── Transporte
│   ├── Uber
│   └── Gasolina
└── Entretenimiento
```

### 3. Etiquetado Flexible

Un gasto puede tener múltiples tags:
- Tags: "Trabajo", "Urgente", "Reembolsable"
- Permite análisis cruzado y filtrado avanzado

### 4. Matching Inteligente

```python
# Usuario dice: "uber 15 dólares"
# Sistema busca:
# 1. merchant.normalized_name = "uber"
# 2. category_aliases.alias = "uber" -> categoría "Transporte"
```

---

## 📈 Análisis Posibles

Con este esquema puedes generar:

1. **Reportes por categoría** (jerarquía completa)
2. **Análisis por tags** (gastos de trabajo, personales, etc)
3. **Tendencias por merchant** (¿dónde gasto más?)
4. **Geolocalización** de gastos
5. **Confiabilidad NLP** (revisar gastos con baja confianza)
6. **Análisis por método de pago**
7. **Timeline** de gastos vs ingresos
8. **Detección de duplicados** (source_message_id)

---

## 🔐 Seguridad

- ✅ **Aislamiento por usuario**: Todas las queries filtran por user_id
- ✅ **Passwords hasheados**: bcrypt con salt
- ✅ **Session management**: Refresh tokens con expiración y revocación
- ✅ **IP tracking**: Para detección de accesos sospechosos
- ✅ **UUIDs**: Previene enumeration attacks

---

## 🚀 Próximas Extensiones Posibles

- [ ] **Presupuestos** (budgets por categoría)
- [ ] **Metas de ahorro** (savings goals)
- [ ] **Recordatorios** (recurring expenses)
- [ ] **Compartir gastos** (shared expenses entre usuarios)
- [ ] **Exports** (PDF, Excel, CSV)
- [ ] **Webhooks** para integraciones
- [ ] **Reglas automáticas** (auto-categorización)
- [ ] **Multicurrency** con conversiones

