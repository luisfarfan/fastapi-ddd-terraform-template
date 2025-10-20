# ✅ Validación de Texto - Expense from Text

**Sistema de validación inteligente para detectar textos no válidos.**

---

## 🎯 **Problema Resuelto**

### **Antes:**
```
Usuario escribe: "hola"
Sistema: Crea un expense vacío o con datos incorrectos ❌
```

### **Ahora:**
```
Usuario escribe: "hola"
Sistema: Detecta que NO es un gasto y retorna error HTTP 422 ✅
```

---

## 🤖 **Cómo Funciona**

### **Validación en ChatGPT:**

El prompt ahora incluye:

```
VALIDACIÓN IMPORTANTE:
Si el texto NO es un gasto/ingreso (ej: "hola", "cómo estás", preguntas):
  → Retornar: {"is_valid_expense": false, "reason": "..."}
```

### **Validación en la API:**

```python
# 1. ChatGPT analiza el texto
gpt_data = await extract_expense_data_from_text(text, email, db)

# 2. Si no es válido → HTTP 422
if not gpt_data.get("is_valid_expense", True):
    raise HTTPException(422, detail={
        "message": "El texto no describe un gasto válido",
        "reason": "...",
        "suggestion": "..."
    })

# 3. Si es válido → Crear expense normal
expense = await create_expense_from_gpt_data(...)
```

---

## 📝 **Ejemplos de Textos**

### **✅ Textos Válidos (Crea Expense):**

```
"Hoy comí pollo a la brasa, 50 soles"
"Gasté 100 lucas en Wong"
"Uber me costó 20 soles"
"Pagué 50 verdes en Netflix"
"Compré pan en la panadería, 5 soles"
"Me ingresaron mi sueldo, 3000 soles"
"Freelance, 500 dólares"
```

**Response:** HTTP 201 + Expense creado

---

### **❌ Textos No Válidos (Retorna Error):**

```
"hola"
"cómo estás"
"qué tal el día"
"buenos días"
"ayuda"
"información"
"cuánto gasté ayer"  ← Query, no registro
"muéstrame mis gastos"  ← Query, no registro
```

**Response:** HTTP 422 + Mensaje de error

---

## 🔍 **Responses de la API**

### **Texto Válido (Gasto):**

**Request:**
```bash
POST /api/v1/expenses/from-text
{
  "text": "Hoy comí en Pardo's, 50 lucas"
}
```

**Response:** HTTP 201 Created
```json
{
  "id": "expense-uuid",
  "amount": -50.00,
  "currency": "PEN",
  "merchant": {
    "display_name": "Pardo's Chicken",
    "normalized_name": "pardos chicken"
  },
  "category": {
    "name": "Comida",
    "full_path": "Comida",
    "icon": "🍽️"
  },
  "nlp_confidence": 0.95,
  "needs_review": false
}
```

---

### **Texto No Válido:**

**Request:**
```bash
POST /api/v1/expenses/from-text
{
  "text": "hola cómo estás"
}
```

**Response:** HTTP 422 Unprocessable Entity
```json
{
  "detail": {
    "message": "El texto no describe un gasto o ingreso válido",
    "reason": "El texto es un saludo, no un gasto",
    "suggestion": "Intenta describir un gasto, por ejemplo: 'Hoy comí en un restaurante, 50 soles'",
    "raw_text": "hola cómo estás"
  }
}
```

---

## 🎯 **Casos Límite que Detecta:**

### **Saludos:**
```
"hola" → ❌ No válido
"buenos días" → ❌ No válido
"qué tal" → ❌ No válido
```

### **Preguntas:**
```
"cuánto gasté ayer" → ❌ No válido (es query, no registro)
"muéstrame mis gastos" → ❌ No válido (es query)
"dónde comí" → ❌ No válido (es query)
```

### **Textos Ambiguos:**
```
"fui al mercado" → ⚠️ Válido pero confidence bajo (0.3-0.5)
  → needs_review: true
  → amount: 0.00 (no especificó)

"comí pizza" → ⚠️ Válido pero confidence bajo
  → needs_review: true
  → amount: 0.00
```

---

## 📱 **Manejo en Flutter**

### **Código de Ejemplo:**

```dart
class ExpenseService {
  Future<ExpenseResponse?> createFromText(String text) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/expenses/from-text'),
        headers: {
          'Authorization': 'Bearer $token',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'text': text}),
      );
      
      if (response.statusCode == 201) {
        // ✅ Gasto creado exitosamente
        return ExpenseResponse.fromJson(jsonDecode(response.body));
      } 
      
      else if (response.statusCode == 422) {
        // ❌ Texto no válido
        final error = jsonDecode(response.body)['detail'];
        
        // Mostrar mensaje al usuario
        showDialog(
          context: context,
          child: AlertDialog(
            title: Text('Texto no válido'),
            content: Text(error['message']),
            actions: [
              Text(error['suggestion']),
              TextButton(
                child: Text('OK'),
                onPressed: () => Navigator.pop(context),
              ),
            ],
          ),
        );
        
        return null;
      }
      
      else {
        // Otro error
        throw Exception('Error: ${response.statusCode}');
      }
      
    } catch (e) {
      print('Error creating expense: $e');
      return null;
    }
  }
}
```

### **UI/UX Sugerido:**

```dart
// Usuario escribe en TextField
TextField(
  controller: textController,
  onSubmitted: (text) async {
    // Mostrar loading
    showLoading();
    
    final expense = await createFromText(text);
    
    if (expense != null) {
      // ✅ Éxito
      showSuccess('Gasto creado: ${expense.merchant}');
      clearTextField();
    } else {
      // ❌ No válido (el error ya se mostró en el método)
      // El campo queda con el texto para que el usuario lo corrija
    }
    
    hideLoading();
  },
)
```

---

## 🧪 **Testing de Validación**

### **Textos a Probar:**

```bash
# ❌ No válido
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"text": "hola"}' | jq .

# ❌ No válido
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"text": "cuánto gasté ayer"}' | jq .

# ✅ Válido
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"text": "comí pizza, 40 soles"}' | jq .

# ⚠️ Válido pero con confidence bajo
curl -X POST http://localhost:8000/api/v1/expenses/from-text \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"text": "fui al mercado"}' | jq .
```

---

## 📊 **Estados Posibles:**

| HTTP Code | Estado | Descripción | Frontend |
|-----------|--------|-------------|----------|
| **201** | ✅ Creado | Gasto válido y creado | Mostrar éxito |
| **422** | ❌ No válido | Texto no es un gasto | Mostrar error + sugerencia |
| **500** | ⚠️ Error | Error de ChatGPT/sistema | Reintentar |

---

## 💡 **Mejoras Adicionales (Opcional):**

### **Confidence Levels:**

```python
# En el response, agregar flags:
{
  "expense": {...},
  "needs_review": true,        # Si confidence < 0.7
  "confidence_level": "low",   # low, medium, high
  "warnings": [
    "No se especificó monto exacto",
    "Merchant no reconocido"
  ]
}
```

---

**¿Procedo con la implementación?** 🚀

Voy a:
1. ✅ Actualizar prompt de ChatGPT
2. ✅ Agregar validación en el endpoint
3. ✅ Retornar HTTP 422 con mensaje claro
4. ✅ Agregar ejemplos en documentación
