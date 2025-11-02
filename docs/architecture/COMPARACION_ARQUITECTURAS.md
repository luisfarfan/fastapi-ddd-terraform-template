# ⚖️ Comparación: Legacy vs Clean Architecture

**Análisis comparativo de ambos enfoques en el mismo proyecto.**

---

## 📊 **Ejemplo: Create Expense from Text**

### **V1 - Legacy (Actual)**

```python
# expenses.py (endpoint)
@router.post("/from-text")
async def create_expense_from_text(data, user, db):
    # 1. Llama servicio externo directamente
    gpt_data = await extract_expense_data_from_text(text, email, db)

    # 2. Llama función helper que mezcla lógica + DB
    expense = await create_expense_from_gpt_data(db, user_id, gpt_data)

    # 3. Commit
    await db.commit()

    # 4. Reload con joins
    expense = await db.execute(select(Expense)...)

    # 5. Build response manualmente
    return {
        "id": expense.id,
        "amount": expense.amount,
        ...
    }
```

```python
# expense_service.py (helper functions)
async def create_expense_from_gpt_data(db, user_id, gpt_data):
    # Mezcla lógica de negocio + queries de DB
    merchant_id = await find_or_create_merchant(db, user_id, ...)
    category_id = await find_or_create_category(db, user_id, ...)

    # Crea SQLAlchemy model directamente
    expense = Expense(
        user_id=user_id,
        amount=...,
        ...
    )
    db.add(expense)
    return expense
```

**Problemas:**
- ❌ Lógica de negocio en funciones helper
- ❌ SQLAlchemy models = Domain entities
- ❌ Difícil de testear (requiere DB real)
- ❌ Acoplamiento alto
- ❌ No hay validación de reglas de negocio

---

### **V2 - Clean Architecture (Nuevo)**

```python
# expenses_v2.py (endpoint)
@router.post("/from-text/v2")
async def create_expense_from_text_v2(
    data,
    user,
    use_case: CreateExpenseFromText,  # ← Inyectado
    db,
):
    # 1. Crear input DTO
    input_dto = CreateExpenseFromTextInput(
        user_id=user.id,
        text=data.text,
        user_email=user.email,
    )

    # 2. Ejecutar use case (toda la lógica está ahí)
    expense_dto = await use_case.execute(input_dto)

    # 3. Commit
    await db.commit()

    # 4. Return (DTO ya tiene todo)
    return ExpenseCreateResponse(
        expense=expense_response,
        setup_metadata=setup_metadata,
    )
```

```python
# create_expense_from_text.py (use case)
class CreateExpenseFromText:
    def __init__(self, expense_repo, merchant_repo, category_repo, openai):
        self.repos = ...  # Dependency Injection

    async def execute(self, input_dto):
        # 1. Extract con ChatGPT
        gpt_data = await self.openai.extract(...)

        # 2. Find/create merchant (repository)
        merchant_id, created = await self.merchant_repo.find_or_create(...)

        # 3. Find/create category (repository)
        category_id, created = await self.category_repo.find_or_create(...)

        # 4. Create domain entity (business logic)
        entity = ExpenseEntity.create_from_text(
            amount=...,
            currency=...,
        )
        entity.validate()  # ← Business rules

        # 5. Persist (repository)
        created = await self.expense_repo.create(entity)

        # 6. Return DTO
        return ExpenseDTO(...)
```

```python
# expense.py (domain entity)
@dataclass
class ExpenseEntity:
    money: Money  # Value Object
    title: str

    def validate(self):
        # Business rules
        if not self.title:
            raise ValueError("Title required")

        if len(self.title) > 255:
            raise ValueError("Too long")

    @classmethod
    def create_from_text(...):
        # Factory method con lógica de negocio
        if amount > 0:
            amount = -amount  # Expenses are negative

        money = Money(amount, currency)
        entity = ExpenseEntity(money=money, ...)
        entity.validate()
        return entity
```

**Ventajas:**
- ✅ Lógica de negocio en entidades de dominio
- ✅ Use Cases claros y explícitos
- ✅ Fácil de testear (mock repositories)
- ✅ Bajo acoplamiento
- ✅ Validación centralizada

---

## 🧪 **Testing**

### **V1 - Legacy (Difícil)**

```python
async def test_create_expense():
    # ❌ Requiere DB real (PostgreSQL + Docker)
    db = await get_test_db()
    user = await create_test_user(db)

    # ❌ Requiere API key de OpenAI
    result = await create_expense_from_text(...)

    # ❌ Lento (DB queries reales)
    # ❌ Frágil (depende de estado de DB)
```

### **V2 - Clean Architecture (Fácil)**

```python
def test_create_expense():
    # ✅ Mock repositories (sin DB)
    expense_repo = Mock(ExpenseRepository)
    expense_repo.create = AsyncMock(return_value=expense_entity)

    merchant_repo = Mock(MerchantRepository)
    merchant_repo.find_by_name = AsyncMock(return_value=None)
    merchant_repo.create = AsyncMock(return_value=merchant_entity)

    # ✅ Mock OpenAI (sin API key)
    openai = Mock()
    openai.extract = AsyncMock(return_value={
        "amount": 50.00,
        "currency": "PEN",
        ...
    })

    # ✅ Test puro (sin infraestructura)
    use_case = CreateExpenseFromText(expense_repo, merchant_repo, ...)
    result = await use_case.execute(input_dto)

    # ✅ Assert
    assert result.amount == Decimal("50.00")
    expense_repo.create.assert_called_once()

    # ✅ Rápido (milisegundos)
    # ✅ Confiable (sin dependencias externas)
```

---

## 📈 **Mantenibilidad**

### **Caso: Cambiar regla de negocio**

**Regla:** "Gastos mayores a 1000 soles deben marcarse para revisión"

#### **V1 - Legacy:**
```python
# ❌ Lógica dispersa en múltiples archivos

# expense_service.py
async def create_expense_from_gpt_data(...):
    expense = Expense(...)
    # ¿Dónde pongo la validación?

# expenses.py
async def create_expense_from_text(...):
    expense = await create_expense_from_gpt_data(...)
    # ¿O aquí?

# Difícil de encontrar, fácil de duplicar
```

#### **V2 - Clean Architecture:**
```python
# ✅ Lógica centralizada en domain entity

# expense.py (domain entity)
@dataclass
class ExpenseEntity:
    def validate(self):
        # Business rule en un solo lugar
        if abs(self.money.amount) > 1000:
            self.needs_review = True

# Use case lo usa automáticamente
entity = ExpenseEntity.create_from_text(...)
entity.validate()  # ← Aplica regla automáticamente
```

---

## 🔄 **Extensibilidad**

### **Caso: Agregar evento "ExpenseCreated"**

#### **V1 - Legacy:**
```python
# ❌ Tendría que modificar múltiples archivos
# ❌ No hay lugar claro para eventos
```

#### **V2 - Clean Architecture:**
```python
# ✅ Agregar en domain entity
@dataclass
class ExpenseEntity:
    events: list = field(default_factory=list)

    @classmethod
    def create_from_text(...):
        entity = ExpenseEntity(...)
        entity.events.append(ExpenseCreatedEvent(...))
        return entity

# ✅ Use case publica eventos
async def execute(...):
    entity = ExpenseEntity.create_from_text(...)
    created = await self.expense_repo.create(entity)

    # Publish events
    for event in created.events:
        await self.event_bus.publish(event)
```

---

## 📦 **Estructura de Archivos**

### **V1 - Legacy**
```
src/myproject.
├── api/routes/expenses.py           (200 líneas - mezcla todo)
├── services/expense_service.py       (350 líneas - helpers)
└── db/models/expense.py              (50 líneas - SQLAlchemy)

Total: 1 archivo gigante + helpers desordenados
```

### **V2 - Clean Architecture**
```
src/myproject.
├── domain/
│   ├── entities/expense.py          (120 líneas - lógica pura)
│   ├── repositories/expense_repository.py  (40 líneas - interface)
│   └── value_objects/money.py       (60 líneas - value object)
├── application/
│   ├── use_cases/create_expense_from_text.py  (200 líneas - orquestación)
│   └── dtos/expense_dto.py          (40 líneas - DTOs)
├── infrastructure/
│   ├── repositories/expense_repository_impl.py  (100 líneas - SQLAlchemy)
│   └── mappers/expense_mapper.py    (60 líneas - conversión)
└── api/routes/expenses_v2.py        (100 líneas - solo API)

Total: Cada archivo con responsabilidad única y clara
```

---

## 🎯 **Recomendación**

### **Para Nuevos Features:**
✅ **Usar Clean Architecture (V2)**

### **Para Features Existentes:**
⏳ **Migrar gradualmente**
- Endpoint por endpoint
- No romper funcionalidad actual
- Deprecar V1 cuando V2 esté probado

---

## 🚀 **Endpoints Disponibles**

| Endpoint | Versión | Estado |
|----------|---------|--------|
| `POST /expenses/from-text` | V1 | ✅ Legacy (funciona) |
| `POST /expenses/from-text/v2` | V2 | ✅ Clean Arch (nuevo) |

**Ambos funcionan en paralelo mientras migramos** ✅

---

## 📚 **Referencias**

- [Clean Architecture (Robert C. Martin)](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Domain-Driven Design](https://martinfowler.com/tags/domain%20driven%20design.html)
- [FastAPI + Clean Architecture](https://github.com/zhanymkanov/fastapi-best-practices)

---

**¡Ahora tienes ambos enfoques para comparar!** 🎉

