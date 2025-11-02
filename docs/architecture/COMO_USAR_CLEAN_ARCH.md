# 🎓 Cómo Usar Clean Architecture en Luppa

**Guía práctica para desarrollar nuevos features con Clean Architecture.**

---

## 🚀 **Workflow para Agregar Nuevo Feature**

### **Ejemplo: Implementar "Update Expense"**

---

### **Paso 1: Domain Layer (Lógica de Negocio)**

#### **1.1 Agregar método a Entity**

```python
# domain/entities/expense.py

@dataclass
class ExpenseEntity:
    # ... campos existentes ...

    def update_amount(self, new_money: Money) -> None:
        """Update expense amount.

        Business rule: Amount must be negative for expenses.
        """
        if new_money.is_positive():
            raise ValueError("Expense amount must be negative")

        self.money = new_money
        self.needs_review = True  # Mark for review after update

    def update_category(self, new_category_id: UUID) -> None:
        """Update category."""
        self.category_id = new_category_id
```

#### **1.2 Agregar método a Repository Interface**

```python
# domain/repositories/expense_repository.py

class ExpenseRepository(ABC):
    # ... métodos existentes ...

    @abstractmethod
    async def update(self, expense: ExpenseEntity) -> ExpenseEntity:
        """Update an expense.

        Args:
            expense: Updated expense entity.

        Returns:
            Updated expense.
        """
        pass
```

---

### **Paso 2: Application Layer (Use Case)**

#### **2.1 Crear Input DTO**

```python
# application/dtos/expense_dto.py

@dataclass
class UpdateExpenseInput:
    """Input for updating expense."""

    expense_id: UUID
    user_id: UUID  # For authorization
    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    title: Optional[str] = None
    category_id: Optional[UUID] = None
    merchant_id: Optional[UUID] = None
```

#### **2.2 Crear Use Case**

```python
# application/use_cases/update_expense.py

class UpdateExpense:
    """Use Case: Update an existing expense."""

    def __init__(
        self,
        expense_repo: ExpenseRepository,
    ):
        self.expense_repo = expense_repo

    async def execute(self, input_dto: UpdateExpenseInput) -> ExpenseDTO:
        """Execute update.

        Business rules:
        - User can only update their own expenses
        - Amount must be valid
        - Category must exist
        """
        # 1. Load expense
        expense = await self.expense_repo.find_by_id(input_dto.expense_id)

        if not expense:
            raise ValueError("Expense not found")

        # 2. Authorization check
        if expense.user_id != input_dto.user_id:
            raise ValueError("Unauthorized to update this expense")

        # 3. Update fields (business logic in entity)
        if input_dto.amount is not None:
            new_money = Money(input_dto.amount, input_dto.currency or expense.money.currency)
            expense.update_amount(new_money)  # ← Domain method

        if input_dto.title is not None:
            expense.title = input_dto.title

        if input_dto.category_id is not None:
            expense.update_category(input_dto.category_id)

        # 4. Validate all business rules
        expense.validate()

        # 5. Persist
        updated = await self.expense_repo.update(expense)

        # 6. Return DTO
        return ExpenseDTO(
            id=updated.id,
            amount=updated.money.amount,
            currency=updated.money.currency,
            ...
        )
```

---

### **Paso 3: Infrastructure Layer (Ya implementado)**

```python
# infrastructure/persistence/repositories/expense_repository_impl.py

class ExpenseRepositoryImpl(ExpenseRepository):
    # ✅ Ya está implementado

    async def update(self, expense: ExpenseEntity) -> ExpenseEntity:
        stmt = select(ExpenseModel).where(ExpenseModel.id == expense.id)
        model = await self.session.execute(stmt)

        # Update model from entity
        self.mapper.update_model_from_entity(model, expense)
        await self.session.flush()

        return self.mapper.to_domain(model)
```

---

### **Paso 4: Presentation Layer (Endpoint)**

#### **4.1 Crear Schema Pydantic**

```python
# api/schemas/expense.py

class UpdateExpenseRequest(BaseModel):
    """Request schema for updating expense."""

    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    title: Optional[str] = None
    category_id: Optional[UUID] = None
    merchant_id: Optional[UUID] = None
```

#### **4.2 Crear Dependency Injection**

```python
# api/routes/expenses_v2.py

def get_update_expense_use_case(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UpdateExpense:
    """Inject dependencies for UpdateExpense use case."""
    expense_repo = ExpenseRepositoryImpl(db)
    return UpdateExpense(expense_repo=expense_repo)
```

#### **4.3 Crear Endpoint**

```python
# api/routes/expenses_v2.py

@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: UUID,
    data: UpdateExpenseRequest,
    current_user: CurrentUser,
    use_case: Annotated[UpdateExpense, Depends(get_update_expense_use_case)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Update an expense."""
    try:
        # Create input DTO
        input_dto = UpdateExpenseInput(
            expense_id=expense_id,
            user_id=current_user.id,
            amount=data.amount,
            currency=data.currency,
            title=data.title,
            category_id=data.category_id,
            merchant_id=data.merchant_id,
        )

        # Execute use case
        expense_dto = await use_case.execute(input_dto)

        # Commit
        await db.commit()

        # Return response
        return ExpenseResponse(...)

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
```

---

## 🧪 **Cómo Escribir Tests**

### **Test de Domain Entity:**

```python
# tests/domain/entities/test_expense.py

def test_expense_validation():
    """Test business rules without database."""

    # Valid expense
    money = Money(Decimal("-50.00"), "PEN")
    expense = ExpenseEntity(
        user_id=uuid4(),
        money=money,
        title="Valid Expense",
    )
    expense.validate()  # Should not raise

    # Invalid: Empty title
    with pytest.raises(ValueError, match="Title is required"):
        expense = ExpenseEntity(
            user_id=uuid4(),
            money=money,
            title="",
        )
        expense.validate()
```

### **Test de Use Case:**

```python
# tests/application/use_cases/test_create_expense_from_text.py

@pytest.mark.asyncio
async def test_create_expense_from_text():
    """Test use case with mocks."""

    # Arrange
    mock_expense_repo = Mock(ExpenseRepository)
    mock_expense_repo.create = AsyncMock(
        return_value=ExpenseEntity(...)
    )

    mock_merchant_repo = Mock(MerchantRepository)
    mock_merchant_repo.find_by_normalized_name = AsyncMock(return_value=None)
    mock_merchant_repo.create = AsyncMock(return_value=MerchantEntity(...))

    mock_openai = Mock()
    mock_openai.extract_expense_data_from_text = AsyncMock(
        return_value={
            "is_valid_expense": True,
            "amount": 50.00,
            "currency": "PEN",
            "description": "Almuerzo",
            "merchant": {"display_name": "Pardo's"},
            "confidence": 0.95,
        }
    )

    use_case = CreateExpenseFromText(
        expense_repo=mock_expense_repo,
        merchant_repo=mock_merchant_repo,
        category_repo=Mock(),
        openai_service=mock_openai,
    )

    # Act
    input_dto = CreateExpenseFromTextInput(
        user_id=uuid4(),
        text="Almorcé en Pardo's, 50 soles",
        user_email="user@example.com",
    )
    result = await use_case.execute(input_dto)

    # Assert
    assert result.amount == Decimal("-50.00")
    assert result.currency == "PEN"
    assert result.merchant_created is True
    mock_expense_repo.create.assert_called_once()
    mock_merchant_repo.create.assert_called_once()
```

---

## 📚 **Convenciones de Código**

### **1. Naming:**
```python
# Entities: *Entity
ExpenseEntity, CategoryEntity

# Value Objects: Sin sufijo
Money, Currency

# Repositories: *Repository (interface)
ExpenseRepository

# Repository Impl: *RepositoryImpl
ExpenseRepositoryImpl

# Use Cases: Verbo + Sustantivo
CreateExpenseFromText, GetExpensesForUser

# DTOs: *Input, *Output, *DTO
CreateExpenseFromTextInput, ExpenseDTO
```

### **2. File Structure:**
```
Cada entity en su archivo
Cada use case en su archivo
Cada repository en su archivo
```

### **3. Dependencies:**
```python
# ❌ NO importar de infrastructure en domain
# ✅ SÍ importar domain en infrastructure

# Domain
from myproject.domain.entities.expense import ExpenseEntity  # ✅

# Application
from myproject.domain.repositories.expense_repository import ExpenseRepository  # ✅

# Infrastructure
from myproject.domain.entities.expense import ExpenseEntity  # ✅
from myproject.infrastructure.persistence.mappers.expense_mapper import ExpenseMapper  # ✅

# Presentation
from myproject.application.use_cases.create_expense_from_text import CreateExpenseFromText  # ✅
```

---

## 🎯 **Checklist para Nuevo Feature**

- [ ] Crear/actualizar Domain Entity
- [ ] Agregar business rules en `validate()`
- [ ] Crear Repository Interface (si no existe)
- [ ] Crear Repository Implementation
- [ ] Crear Mapper (si no existe)
- [ ] Crear Use Case
- [ ] Crear Input/Output DTOs
- [ ] Crear Endpoint
- [ ] Crear Dependency Injection
- [ ] Escribir tests unitarios
- [ ] Documentar

---

**¡Ahora estás listo para extender el proyecto con Clean Architecture!** 🚀

