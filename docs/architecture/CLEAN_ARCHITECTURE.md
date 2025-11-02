# 🏛️ Clean Architecture - Luppa

**Arquitectura limpia implementada en el proyecto.**

---

## 📐 **Estructura del Proyecto**

```
src/myproject.
├── domain/                          # ⭐ CAPA DE DOMINIO (Core)
│   ├── entities/                    # Entidades de dominio (lógica de negocio)
│   │   ├── expense.py              # ExpenseEntity
│   │   ├── category.py             # CategoryEntity
│   │   └── merchant.py             # MerchantEntity
│   ├── value_objects/              # Value Objects (inmutables)
│   │   └── money.py                # Money (amount + currency)
│   ├── repositories/               # Interfaces (abstractas)
│   │   ├── expense_repository.py
│   │   ├── category_repository.py
│   │   └── merchant_repository.py
│   └── services/                   # Domain Services (opcional)
│
├── application/                     # ⭐ CAPA DE APLICACIÓN
│   ├── use_cases/                  # Casos de uso (orquestación)
│   │   └── create_expense_from_text.py
│   └── dtos/                       # Data Transfer Objects
│       └── expense_dto.py
│
├── infrastructure/                  # ⭐ CAPA DE INFRAESTRUCTURA
│   ├── persistence/
│   │   ├── repositories/           # Implementaciones concretas
│   │   │   ├── expense_repository_impl.py
│   │   │   ├── category_repository_impl.py
│   │   │   └── merchant_repository_impl.py
│   │   └── mappers/                # Domain <-> DB mapping
│   │       ├── expense_mapper.py
│   │       ├── category_mapper.py
│   │       └── merchant_mapper.py
│   └── external/                   # Servicios externos
│       └── openai_service.py
│
├── api/                            # ⭐ CAPA DE PRESENTACIÓN
│   ├── routes/                     # Endpoints (controllers)
│   │   ├── expenses.py
│   │   └── setup.py
│   └── schemas/                    # Pydantic schemas (API contracts)
│       └── expense.py
│
├── db/                             # Legacy (SQLAlchemy models)
│   └── models/
│
├── services/                       # Legacy (será migrado gradualmente)
│   ├── expense_service.py
│   └── openai_service.py
│
└── core/                           # Configuración, seguridad
    ├── config.py
    └── security.py
```

---

## 🎯 **Principios de Clean Architecture**

### **1. Dependency Rule (Regla de Dependencias)**

```
📊 Flujo de dependencias (de afuera hacia adentro):

Presentation → Application → Domain
    ↓             ↓            ↑
Infrastructure ←──────────────┘

❌ Domain NO depende de nada
❌ Application solo depende de Domain
❌ Infrastructure depende de Domain (interfaces)
✅ Presentation depende de Application
```

### **2. Capas y Responsabilidades**

#### **Domain (Núcleo - Sin dependencias)**
- ✅ Entidades de negocio (ExpenseEntity)
- ✅ Value Objects (Money)
- ✅ Interfaces de repositorios
- ✅ Lógica de negocio pura
- ❌ NO conoce SQLAlchemy
- ❌ NO conoce FastAPI
- ❌ NO conoce OpenAI

#### **Application (Casos de Uso)**
- ✅ Orquesta repositorios
- ✅ Coordina flujo de datos
- ✅ DTOs para entrada/salida
- ❌ NO conoce implementaciones concretas
- ❌ NO conoce detalles de DB

#### **Infrastructure (Implementaciones)**
- ✅ Repositorios concretos (SQLAlchemy)
- ✅ Mappers (Domain ↔ DB)
- ✅ Servicios externos (OpenAI, Redis)
- ✅ Implementa interfaces del Domain

#### **Presentation (API)**
- ✅ Endpoints FastAPI
- ✅ Validación con Pydantic
- ✅ Manejo de errores HTTP
- ✅ Dependency Injection

---

## 🔄 **Flujo de una Request: Create Expense from Text**

```
┌─────────────────────────────────────────────────────────────┐
│ 1. PRESENTATION LAYER (FastAPI)                             │
│                                                              │
│  POST /api/v1/expenses/from-text                            │
│  {                                                           │
│    "text": "Almorcé en Pardo's, 50 soles"                  │
│  }                                                           │
│                                                              │
│  ┌───────────────────────────────────────────┐             │
│  │ Endpoint valida con Pydantic              │             │
│  │ Obtiene user_id del JWT                   │             │
│  │ Inyecta dependencias (repositories)       │             │
│  └────────────────┬──────────────────────────┘             │
└────────────────────┼──────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. APPLICATION LAYER (Use Case)                             │
│                                                              │
│  CreateExpenseFromText.execute()                            │
│                                                              │
│  ┌────────────────────────────────────────┐                │
│  │ 1. Llama OpenAI Service (externo)     │                │
│  │ 2. Valida respuesta                   │                │
│  │ 3. Llama MerchantRepository            │                │
│  │    ├─ find_by_normalized_name()       │                │
│  │    └─ create() si no existe           │                │
│  │ 4. Llama CategoryRepository            │                │
│  │    └─ create() si ChatGPT sugiere     │                │
│  │ 5. Crea ExpenseEntity (domain)        │                │
│  │    └─ validate() business rules       │                │
│  │ 6. Llama ExpenseRepository.create()   │                │
│  │ 7. Retorna ExpenseDTO                 │                │
│  └────────────────┬───────────────────────┘                │
└────────────────────┼──────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. DOMAIN LAYER (Entities + Repositories)                   │
│                                                              │
│  ExpenseEntity.create_from_text()                           │
│  ├─ Money(amount, currency)  ← Value Object                │
│  ├─ validate()  ← Business rules                           │
│  └─ Auto-genera ID                                          │
│                                                              │
│  ExpenseRepository (interface)                              │
│  ├─ create(entity) → abstract                              │
│  └─ find_by_id() → abstract                                │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. INFRASTRUCTURE LAYER (SQLAlchemy)                        │
│                                                              │
│  ExpenseRepositoryImpl.create(entity)                       │
│  ┌─────────────────────────────────────┐                   │
│  │ 1. ExpenseMapper.to_model(entity)  │                   │
│  │    └─ Convert: Entity → SQLAlchemy │                   │
│  │ 2. session.add(model)               │                   │
│  │ 3. session.flush()                  │                   │
│  │ 4. ExpenseMapper.to_domain(model)  │                   │
│  │    └─ Convert: SQLAlchemy → Entity │                   │
│  │ 5. Return entity con ID generado    │                   │
│  └─────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 💡 **Ventajas de esta Arquitectura**

### **1. Testabilidad**

```python
# Test unitario sin base de datos
def test_create_expense_from_text():
    # Arrange
    mock_expense_repo = Mock(ExpenseRepository)
    mock_merchant_repo = Mock(MerchantRepository)
    mock_category_repo = Mock(CategoryRepository)
    mock_openai = Mock()

    use_case = CreateExpenseFromText(
        expense_repo=mock_expense_repo,
        merchant_repo=mock_merchant_repo,
        category_repo=mock_category_repo,
        openai_service=mock_openai,
    )

    # Act
    result = await use_case.execute(input_dto)

    # Assert
    assert result.amount == Decimal("50.00")
    mock_expense_repo.create.assert_called_once()
```

### **2. Mantenibilidad**

```
Cambiar PostgreSQL → MongoDB:
- ❌ NO tocar Domain
- ❌ NO tocar Application
- ✅ Solo cambiar Infrastructure (repositorios)
```

### **3. Flexibilidad**

```
Cambiar FastAPI → GraphQL:
- ❌ NO tocar Domain
- ❌ NO tocar Application
- ✅ Solo cambiar Presentation layer
```

### **4. Claridad**

```
Cada capa tiene responsabilidades claras:
- Domain: Qué ES el negocio
- Application: Qué HACE la aplicación
- Infrastructure: CÓMO se implementa
- Presentation: CÓMO se expone
```

---

## 🔄 **Migración Gradual**

### **Estado Actual**

```
✅ Refactorizado: /expenses/from-text
⏳ Legacy: Otros endpoints

Conviven:
- services/ (viejo)
- application/use_cases/ (nuevo)
```

### **Plan de Migración**

```
Fase 1: ✅ CreateExpenseFromText
Fase 2: GetExpensesForUser
Fase 3: GetSetupData
Fase 4: UpdateExpense
Fase 5: DeleteExpense
...
```

---

## 📚 **Comparación con NestJS DDD**

| NestJS | FastAPI Clean Arch |
|--------|-------------------|
| `@Controller()` | `presentation/api/routes/` |
| `@Injectable()` | Dependency injection manual |
| DTOs | `application/dtos/` |
| Services | `application/use_cases/` |
| Domain Entities | `domain/entities/` |
| Repositories | `domain/repositories/` (interfaces) |
| Repository Impl | `infrastructure/persistence/repositories/` |
| TypeORM | SQLAlchemy + Mappers |

---

## 🎯 **Convenciones de Código**

### **Entidades de Dominio**

```python
@dataclass
class ExpenseEntity:
    """Domain entity - Sin dependencias externas."""

    # Validación en __post_init__ o validate()
    def validate(self) -> None:
        if not self.title:
            raise ValueError("Title required")

    # Factory methods para casos especiales
    @classmethod
    def create_from_text(...) -> "ExpenseEntity":
        ...
```

### **Value Objects**

```python
@dataclass(frozen=True)  # Inmutable
class Money:
    """Value object - Comparado por valor."""
    amount: Decimal
    currency: str
```

### **Repositories (Interfaces)**

```python
class ExpenseRepository(ABC):
    """Interface - NO implementación."""

    @abstractmethod
    async def create(self, entity) -> Entity:
        pass
```

### **Use Cases**

```python
class CreateExpenseFromText:
    """Use case - Orquesta repositorios."""

    def __init__(self, repos...):
        self.repos = repos

    async def execute(self, input_dto) -> output_dto:
        # Lógica de aplicación
        ...
```

---

## 🚀 **Próximos Pasos**

1. ✅ Migrar más endpoints a Clean Architecture
2. ⏳ Agregar tests unitarios para Use Cases
3. ⏳ Agregar tests de integración para Repositories
4. ⏳ Documentar cada Use Case
5. ⏳ Crear Domain Services si se necesitan

---

**¡Clean Architecture implementada exitosamente!** 🎉

