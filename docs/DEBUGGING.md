# Debugging Guide - Python/FastAPI

## 🐛 **Cómo Debuggear con Breakpoints (Como en NestJS)**

### **Opción 1: VSCode/Cursor - Run and Debug (RECOMENDADO)**

#### **Paso 1: Instalar extensión**
Cursor/VSCode debería pedirte instalar la extensión `Python` y `Debugpy`. Si no:
1. Presiona `Cmd+Shift+X` (macOS) o `Ctrl+Shift+X` (Windows)
2. Busca "Python"
3. Instala "Python" de Microsoft

#### **Paso 2: Usar Run and Debug**

1. **Abre el panel de Debug:**
   - `Cmd+Shift+D` (macOS) o `Ctrl+Shift+D` (Windows)
   - O click en el ícono de "bug" en la barra lateral

2. **Selecciona configuración:**
   - En el dropdown arriba: "FastAPI: Run and Debug"

3. **Pon breakpoints:**
   - Click en el margen izquierdo del código (aparece un punto rojo)
   - O presiona `F9` en la línea donde quieres parar

4. **Inicia debugging:**
   - Presiona `F5` o click en el botón verde "▶ Start Debugging"

#### **Paso 3: Ejemplo Práctico**

```python
# En src/myproject.api/routes/expenses.py

@router.post("/from-text", ...)
async def create_expense_from_text(...):
    # Pon un breakpoint aquí ← Click en el margen izquierdo
    gpt_data = await extract_expense_data_from_text(data.text, current_user.email)

    # Y otro aquí
    expense = await create_expense_from_gpt_data(db, current_user.id, gpt_data)

    # El código se detendrá aquí y podrás:
    # - Ver valores de variables
    # - Ejecutar paso a paso (F10)
    # - Entrar en funciones (F11)
    # - Ver call stack
    # - Evaluar expresiones en consola
```

#### **Controles del Debugger:**

| Tecla | Acción |
|-------|--------|
| `F5` | Continue (continuar hasta siguiente breakpoint) |
| `F10` | Step Over (siguiente línea) |
| `F11` | Step Into (entrar en función) |
| `Shift+F11` | Step Out (salir de función) |
| `Cmd+Shift+F5` | Restart debugging |
| `Shift+F5` | Stop debugging |

---

### **Opción 2: Debugger en Terminal (pdb/ipdb)**

#### **Con pdb (built-in):**

```python
# En tu código, donde quieras parar:
import pdb; pdb.set_trace()

# O en Python 3.7+:
breakpoint()
```

**Comandos en pdb:**
```
(Pdb) n        # next (siguiente línea)
(Pdb) s        # step (entrar en función)
(Pdb) c        # continue (continuar)
(Pdb) p var    # print variable
(Pdb) pp var   # pretty print
(Pdb) l        # list (ver código alrededor)
(Pdb) h        # help
(Pdb) q        # quit
```

#### **Con ipdb (mejorado, colorizado):**

```bash
# Instalar
poetry add --group dev ipdb

# Usar en código:
import ipdb; ipdb.set_trace()
```

---

### **Opción 3: Debug Remoto (Para Docker)**

Si corres la API en Docker:

```python
# En tu código
import debugpy
debugpy.listen(("0.0.0.0", 5678))
print("⏳ Waiting for debugger attach...")
debugpy.wait_for_client()
```

En VSCode/Cursor, agrega a `launch.json`:
```json
{
  "name": "Python: Remote Attach",
  "type": "debugpy",
  "request": "attach",
  "connect": {
    "host": "localhost",
    "port": 5678
  },
  "pathMappings": [
    {
      "localRoot": "${workspaceFolder}",
      "remoteRoot": "/app"
    }
  ]
}
```

---

## 🎯 **Debugging FastAPI - Casos Comunes:**

### **1. Debug Request/Response:**

```python
@router.post("/from-text")
async def create_expense_from_text(data: ExpenseFromText, ...):
    # Breakpoint aquí ⭕
    print(f"📥 Received text: {data.text}")

    # Breakpoint aquí ⭕
    gpt_data = await extract_expense_data_from_text(...)
    print(f"🧠 GPT extracted: {gpt_data}")

    # Breakpoint aquí ⭕
    expense = await create_expense_from_gpt_data(...)
    print(f"💾 Expense created: {expense.id}")

    return expense
```

### **2. Debug Database Queries:**

```python
from myproject.db.session import async_engine

# En config.py, activa echo
async_engine = create_async_engine(
    settings.database_url,
    echo=True,  # ← Muestra todas las queries SQL
    ...
)
```

### **3. Debug OpenAI Calls:**

```python
# En services/openai_service.py
async def extract_expense_data_from_text(...):
    # Breakpoint aquí ⭕
    response = await client.chat.completions.create(...)

    # Ver el response completo
    print(f"🤖 ChatGPT response: {response.choices[0].message.content}")

    result = json.loads(response.choices[0].message.content)
    # Breakpoint aquí para ver result ⭕
    return result
```

---

## 🔍 **Debugging Avanzado:**

### **Ver Variables en Tiempo Real:**

Cuando el código para en un breakpoint, puedes:

1. **Ver variables locales** - Panel "Variables" (izquierda)
2. **Ver call stack** - Panel "Call Stack"
3. **Evaluar expresiones** - Panel "Debug Console"

Ejemplo en Debug Console:
```python
>>> gpt_data
{'amount': 50.0, 'merchant': {'display_name': "Pardo's"}, ...}

>>> gpt_data['amount']
50.0

>>> current_user.email
'demo@example.com'

>>> await db.execute(select(Category).where(...))
# Puedes ejecutar queries!
```

### **Conditional Breakpoints:**

1. Click derecho en el breakpoint (punto rojo)
2. Selecciona "Edit Breakpoint"
3. Agrega condición:
   ```python
   gpt_data['confidence'] < 0.8
   # Solo para cuando confidence < 0.8
   ```

### **Logpoints (sin detener ejecución):**

1. Click derecho en el margen
2. "Add Logpoint"
3. Escribe: `gpt_data = {gpt_data}`

Imprime sin detener el código.

---

## 📊 **Logging Estructurado (Alternativa):**

### **Setup logging:**

```python
# src/myproject.core/logging.py
import logging
import sys

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log')
    ]
)

logger = logging.getLogger("myproject.)
```

### **Usar en tu código:**

```python
from myproject.core.logging import logger

@router.post("/from-text")
async def create_expense_from_text(...):
    logger.info(f"📥 Received text: {data.text}")

    gpt_data = await extract_expense_data_from_text(...)
    logger.debug(f"🧠 GPT data: {gpt_data}")

    if gpt_data.get('confidence', 0) < 0.8:
        logger.warning(f"⚠️ Low confidence: {gpt_data['confidence']}")

    expense = await create_expense_from_gpt_data(...)
    logger.info(f"✅ Expense created: {expense.id}")

    return expense
```

---

## 🎯 **Configuraciones Disponibles:**

### **En `.vscode/launch.json` tienes 5 opciones:**

1. **"FastAPI: Run and Debug"**
   - Inicia servidor con debugger
   - Pon breakpoints en cualquier endpoint
   - F5 para iniciar

2. **"FastAPI: Debug Current File"**
   - Para debuggear un script específico

3. **"Python: Run Script"**
   - Para scripts de utilidad

4. **"Pytest: Debug Current Test"**
   - Debuggear un test específico
   - Pon breakpoints en tests

5. **"Pytest: Debug All Tests"**
   - Debuggear suite completa de tests

---

## 💡 **Ejemplo Completo de Debugging:**

### **1. Pon breakpoints:**

```python
# src/myproject.services/openai_service.py - línea 50
async def extract_expense_data_from_text(text: str, user_email: str):
    prompt = f"""..."""

    # ⭕ BREAKPOINT AQUÍ
    response = await client.chat.completions.create(...)

    # ⭕ BREAKPOINT AQUÍ
    result = json.loads(response.choices[0].message.content)

    return result
```

### **2. Inicia debugging:**
- Presiona `F5`
- Selecciona "FastAPI: Run and Debug"

### **3. Haz la request:**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer TOKEN" \
  -d '{"text": "Gasté 50 soles en Pardos"}'
```

### **4. El código se detiene en el breakpoint:**
- Puedes ver el valor de `text`, `user_email`, `prompt`
- Presiona `F10` para avanzar línea por línea
- Presiona `F11` para entrar en `client.chat.completions.create()`
- En Debug Console puedes escribir: `response.choices[0].message`

---

## 🔧 **Alternativa: Rich Debug (muy visual)**

```bash
poetry add --group dev rich

# En tu código:
from rich import print as rprint
from rich.pretty import pprint

gpt_data = await extract_expense_data_from_text(...)
rprint("[bold green]GPT Data:[/bold green]")
pprint(gpt_data)
```

---

## 🚀 **Quick Setup:**

```bash
# 1. Ya creé los archivos .vscode/launch.json y settings.json

# 2. Instala extensión Python en Cursor/VSCode (si no está)

# 3. Abre cualquier archivo Python

# 4. Pon un breakpoint (click en margen izquierdo o F9)

# 5. Presiona F5

# 6. Selecciona "FastAPI: Run and Debug"

# 7. ¡Listo! El servidor inicia en modo debug
```

---

## 📱 **Tips Pro:**

### **1. Debug Console es poderoso:**
Mientras el código está pausado, puedes:
```python
>>> gpt_data['merchant']
{'display_name': "Pardo's", 'normalized_name': 'pardos'}

>>> await db.execute(select(Merchant).where(...))
# Ejecutar queries en vivo!

>>> import requests
>>> requests.get('http://example.com')
# Llamar APIs externas!
```

### **2. Watch Expressions:**
En el panel Debug, agrega expresiones para monitorear:
- `gpt_data['confidence']`
- `expense.amount`
- `current_user.email`

Se actualizan en cada paso.

### **3. Logpoints vs Breakpoints:**
- **Breakpoint**: Detiene ejecución
- **Logpoint**: Imprime sin detener (mejor para producción)

---

## ✅ **Resumen:**

| Feature | NestJS | Python/FastAPI |
|---------|--------|----------------|
| Run & Debug | ✅ | ✅ (F5 en VSCode/Cursor) |
| Breakpoints | ✅ | ✅ (Click en margen o F9) |
| Step Over | ✅ | ✅ (F10) |
| Step Into | ✅ | ✅ (F11) |
| Variables panel | ✅ | ✅ |
| Debug Console | ✅ | ✅ |
| Hot reload | ✅ | ✅ (uvicorn --reload) |
| Conditional BP | ✅ | ✅ |

**Es EXACTAMENTE igual que en NestJS!** 🎯

---

## 🎬 **Pruébalo Ahora:**

1. Abre `src/myproject.api/routes/expenses.py`
2. Pon un breakpoint en línea 71: `expense = await create_expense_from_gpt_data(...)`
3. Presiona `F5`
4. Selecciona "FastAPI: Run and Debug"
5. Haz el curl del expense
6. ¡El código se detendrá y podrás ver todo! 🎉

**Archivos creados:**
- `.vscode/launch.json` - Configuraciones de debug
- `.vscode/settings.json` - Settings de Python
- `.vscode/extensions.json` - Extensiones recomendadas

¡Pruébalo! Es súper útil para ver qué está haciendo ChatGPT 🚀
