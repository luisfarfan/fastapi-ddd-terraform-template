# Audio Processing Flow Documentation

## 🎤 **Flujo Completo: Audio → Expense**

```
┌─────────────┐
│   Usuario   │
│   (Audio)   │
└──────┬──────┘
       │
       │ 📱 WhatsApp
       ▼
┌─────────────────┐
│  Meta Webhook   │
│   (HTTP POST)   │
└──────┬──────────┘
       │
       │ 1. POST /api/v1/audio/process
       ▼
┌─────────────────────────────────────┐
│        Luppa API                    │
│  1. Guarda AudioMessage (pending)   │
│  2. Descarga audio de WhatsApp      │
└──────┬──────────────────────────────┘
       │
       │ 3. Audio file
       ▼
┌─────────────────┐
│ OpenAI Whisper  │
│  Transcription  │
└──────┬──────────┘
       │
       │ 4. Texto: "Hoy cené pollo a la brasa en Pardo's Chicken, costó 50 soles"
       ▼
┌─────────────────────────────────────┐
│           ChatGPT                   │
│  Prompt: Extrae datos del gasto    │
└──────┬──────────────────────────────┘
       │
       │ 5. JSON Response:
       │ {
       │   "description": "Cena en Pardo's Chicken",
       │   "amount": 50,
       │   "currency": "PEN",
       │   "merchant": "Pardo's Chicken",
       │   "category": "Comida/Restaurantes",
       │   "date": "2025-10-17",
       │   "confidence": 0.95
       │ }
       ▼
┌─────────────────────────────────────┐
│        Luppa API                    │
│  6. Busca/Crea Merchant             │
│  7. Busca/Crea Category             │
│  8. Crea Expense                    │
│  9. Vincula AudioMessage→Expense    │
│ 10. Actualiza status: "completed"  │
└──────┬──────────────────────────────┘
       │
       │ 11. Response
       ▼
┌─────────────────┐
│   WhatsApp      │
│  "✅ Registrado: │
│   S/50 en       │
│   Pardo's"      │
└─────────────────┘
```

---

## 📊 **Tabla: audio_messages**

### **Propósito:**
Almacenar todos los audios recibidos, su procesamiento y resultado.

### **Estados del Procesamiento:**

| Estado | Descripción |
|--------|-------------|
| `pending` | Audio recibido, no procesado |
| `processing` | En proceso de transcripción/análisis |
| `completed` | Procesado exitosamente, expense creado |
| `failed` | Error en el procesamiento |
| `needs_review` | Requiere revisión manual (baja confianza) |

### **Campos Clave:**

```python
# Audio
audio_url: str              # URL de WhatsApp/storage
audio_duration: int         # Duración en segundos
audio_format: str           # 'ogg', 'mp3', 'opus'

# Transcripción
transcription: str          # "Hoy cené pollo a la brasa..."
transcription_service: str  # 'whisper-1', 'whisper-large-v3'

# GPT Processing
gpt_prompt: str            # Prompt usado
gpt_response: str          # Response completo (JSON)
gpt_model: str             # 'gpt-4o', 'gpt-4-turbo'

# Resultado
confidence: Decimal        # 0.0 a 1.0
processing_status: str     # Ver estados arriba
expense_id: UUID           # Expense creado (si exitoso)
```

---

## 🔄 **Flujo de Procesamiento Detallado:**

### **Paso 1: Recibir Audio**

```python
# POST /api/v1/audio/process
{
  "audio_url": "https://whatsapp.com/audio/xyz.ogg",
  "source": "whatsapp",
  "source_message_id": "wamid.12345",
  "user_id": "uuid-here"
}

→ Crea AudioMessage:
  - status: "pending"
  - audio_url, source, source_message_id
```

### **Paso 2: Transcribir (Whisper API)**

```python
# Llamar a OpenAI Whisper
audio_file = download(audio_url)
transcription = openai.audio.transcribe(
    model="whisper-1",
    file=audio_file,
    language="es"
)

→ Actualiza AudioMessage:
  - transcription: "Hoy cené pollo..."
  - transcription_service: "whisper-1"
  - status: "processing"
```

### **Paso 3: Procesar con ChatGPT**

```python
# Prompt inteligente
prompt = f"""
Extrae los datos del siguiente gasto en formato JSON:

Texto: "{transcription}"

Formato de respuesta:
{{
  "description": "Descripción clara del gasto",
  "amount": número positivo,
  "currency": "PEN" o "USD" o "EUR",
  "merchant": "Nombre del comercio" o null,
  "category": "Categoría sugerida",
  "date": "YYYY-MM-DD" o null si es hoy,
  "payment_method": "efectivo" o "tarjeta" o null,
  "confidence": 0.0 a 1.0,
  "notes": "Información adicional" o null
}}
"""

response = openai.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"}
)

→ Actualiza AudioMessage:
  - gpt_prompt: prompt
  - gpt_response: response.raw
  - gpt_model: "gpt-4o"
  - confidence: parsed_data['confidence']
```

### **Paso 4: Buscar/Crear Merchant**

```python
# Normalizar nombre
normalized = "pardos chicken"  # sin tildes, minúsculas

# Buscar
merchant = await session.execute(
    select(Merchant).where(
        Merchant.user_id == user_id,
        Merchant.normalized_name.contains(normalized)
    )
)

if not merchant:
    merchant = Merchant(
        user_id=user_id,
        display_name="Pardo's Chicken",
        normalized_name="pardos chicken"
    )
```

### **Paso 5: Buscar/Crear Categoría (Inteligente)**

```python
# Opción A: Por alias
category_alias = await session.execute(
    select(CategoryAlias)
    .where(CategoryAlias.user_id == user_id)
    .where(CategoryAlias.alias.in_(["pollo a la brasa", "cena", "restaurante"]))
)

if category_alias:
    category = category_alias.category
else:
    # Opción B: ChatGPT sugiere categoría
    suggested = "Comida/Restaurantes"
    
    # Buscar o crear
    category = find_or_create_category(suggested, user_id)
```

### **Paso 6: Crear Expense**

```python
expense = Expense(
    user_id=user_id,
    amount=Decimal("-50.00"),  # Negativo para gasto
    currency="PEN",
    spent_at=datetime.now(),
    title="Cena en Pardo's Chicken",
    notes="Pollo a la brasa",
    
    # Relaciones
    merchant_id=merchant.id,
    category_id=category.id,
    
    # Audio tracking
    audio_message_id=audio_message.id,
    
    # NLP data
    raw_text="Hoy cené pollo a la brasa en Pardo's Chicken, costó 50 soles",
    nlp_confidence=Decimal("0.95"),
    needs_review=False,  # True si confidence < 0.8
    
    # Source
    source="whatsapp_audio",
    source_message_id="wamid.12345"
)
```

### **Paso 7: Finalizar AudioMessage**

```python
audio_message.expense_id = expense.id
audio_message.processing_status = "completed"
audio_message.processed_at = datetime.now()

await session.commit()
```

---

## 🧠 **Matching Inteligente de Categorías**

### **Estrategia Multi-Nivel:**

```python
# 1. Buscar por alias exacto
aliases = ["pollo a la brasa", "pardo's", "restaurante"]
match = CategoryAlias.query.filter(
    CategoryAlias.alias.in_(aliases),
    CategoryAlias.user_id == user_id
).first()

# 2. Buscar por alias parcial (LIKE)
if not match:
    match = CategoryAlias.query.filter(
        CategoryAlias.alias.contains("pollo"),
        CategoryAlias.user_id == user_id
    ).first()

# 3. Usar categoría sugerida por ChatGPT
if not match:
    gpt_suggests = "Comida/Restaurantes"
    category = find_or_create_from_path(gpt_suggests, user_id)

# 4. Crear nueva categoría si es única
if not match and is_new_category:
    category = Category(
        name="Pollo a la Brasa",
        parent=food_category,
        kind="expense"
    )
```

---

## 📝 **Categorías Predefinidas (Seeds)**

### **Incluidas en el seed:**

1. **Comida** (5 subcategorías)
   - Restaurantes, Supermercado, Delivery, Cafetería, Bar

2. **Transporte** (5 subcategorías)
   - Taxi/Uber, Gasolina, Estacionamiento, Pasajes, Mantenimiento

3. **Entretenimiento** (4 subcategorías)
   - Streaming, Cine, Eventos, Hobbies

4. **Servicios** (5 subcategorías)
   - Luz, Agua, Internet, Teléfono, Gas

5. **Salud** (4 subcategorías)
   - Medicinas, Doctor, Gym, Seguro

6. **Compras** (4 subcategorías)
   - Ropa, Electrónica, Casa, Personal

7. **Educación** (3 subcategorías)
   - Cursos, Libros, Materiales

8. **Ingresos** (4 subcategorías)
   - Salario, Freelance, Inversiones, Otros

9. **Otros Gastos** (sin subcategorías)

### **Aliases predefinidos: ~90 aliases comunes**

Ejemplos:
- "pollo a la brasa" → Comida > Restaurantes
- "uber" → Transporte > Taxi/Uber
- "netflix" → Entretenimiento > Streaming
- "inkafarma" → Salud > Medicinas
- "pardos" → Comida > Restaurantes

---

## 🎯 **Ventajas de esta Arquitectura:**

### **1. Auditoría Completa:**
✅ Audio original guardado
✅ Transcripción guardada
✅ Prompt y response de GPT guardados
✅ Trazabilidad completa del procesamiento

### **2. Re-procesamiento:**
✅ Puedes re-procesar audios con nuevos prompts
✅ Mejorar categorización retroactivamente
✅ A/B testing de diferentes modelos GPT

### **3. Debug y Mejora:**
✅ Ver qué audios fallaron (status='failed')
✅ Ver qué audios necesitan revisión
✅ Analizar confidence promedio
✅ Entrenar con datos reales

### **4. Escalabilidad:**
✅ Procesar en background (async tasks)
✅ Batch processing de múltiples audios
✅ Rate limiting por usuario
✅ Costos rastreables (GPT API usage)

### **5. Multi-fuente:**
✅ WhatsApp, Telegram, app móvil
✅ Diferentes formatos de audio
✅ Diferentes servicios de transcripción

---

## 💰 **Análisis de Costos Rastreable:**

```sql
-- Cuánto gasto en OpenAI este mes
SELECT 
    COUNT(*) as total_audios,
    SUM(audio_duration) as total_seconds,
    COUNT(DISTINCT gpt_model) as models_used,
    AVG(confidence) as avg_confidence
FROM audio_messages
WHERE created_at >= '2025-10-01'
AND processing_status = 'completed';

-- Audios que necesitaron revisión
SELECT 
    COUNT(*) as needs_review_count,
    AVG(confidence) as avg_confidence
FROM audio_messages
WHERE needs_review = true;
```

---

## 🔍 **Queries Útiles:**

### **Audios pendientes de procesar:**
```sql
SELECT * FROM audio_messages 
WHERE processing_status = 'pending'
ORDER BY created_at ASC;
```

### **Audios sin expense (fallidos):**
```sql
SELECT * FROM audio_messages 
WHERE expense_id IS NULL 
AND processing_status = 'completed';
```

### **Gastos con audio original:**
```sql
SELECT 
    e.*,
    am.audio_url,
    am.transcription,
    am.confidence
FROM expenses e
JOIN audio_messages am ON e.audio_message_id = am.id
WHERE e.user_id = 'uuid-here'
ORDER BY e.spent_at DESC;
```

---

## 🚀 **Endpoints Necesarios:**

### **1. Procesar Audio**
```
POST /api/v1/audio/process
- Recibe audio de WhatsApp
- Crea AudioMessage
- Procesa async
- Retorna status
```

### **2. Ver Audios**
```
GET /api/v1/audio
- Lista audios del usuario
- Filtros: status, date range
- Paginación
```

### **3. Re-procesar**
```
POST /api/v1/audio/{id}/reprocess
- Re-procesa un audio
- Útil para mejorar categorización
```

### **4. Ver Detalle**
```
GET /api/v1/audio/{id}
- Detalle completo
- Incluye transcription, gpt_response
- Para debugging
```

---

## 📈 **Mejoras Futuras Posibles:**

1. **Stream Processing**
   - Procesar audio mientras se sube
   - Feedback en tiempo real

2. **Batch Processing**
   - Procesar múltiples audios juntos
   - Descuento en API de OpenAI

3. **Caché de Transcripciones**
   - Audios similares
   - Reducir costos

4. **Aprendizaje Automático**
   - Entrenar modelo custom
   - Mejorar aliases automáticamente
   - Detectar patrones del usuario

5. **Validación Cruzada**
   - "Dijiste 50 soles pero el promedio en Pardo's es 40"
   - Detección de anomalías

---

## 💡 **Prompt Ejemplo para ChatGPT:**

```
Eres un asistente que extrae datos de gastos desde transcripciones de audio.

Usuario dice: "Hoy cené pollo a la brasa en Pardo's Chicken y gasté 50 soles"

Extrae:
1. Descripción clara y concisa
2. Monto (número)
3. Moneda (PEN/USD/EUR)
4. Comercio/merchant
5. Categoría (usar jerarquía: "Padre/Hijo")
6. Fecha (si se menciona, sino null)
7. Método de pago (si se menciona)
8. Tu nivel de confianza (0.0-1.0)

Responde SOLO con JSON válido:
{
  "description": "Cena en Pardo's Chicken",
  "amount": 50.00,
  "currency": "PEN",
  "merchant": "Pardo's Chicken",
  "category": "Comida/Restaurantes",
  "date": null,
  "payment_method": null,
  "confidence": 0.95,
  "notes": "Pollo a la brasa"
}
```

---

## ✅ **Con esta Arquitectura Puedes:**

1. ✅ Procesar audio automáticamente
2. ✅ Guardar transcripción y audio original
3. ✅ Rastrear todo el procesamiento GPT
4. ✅ Re-procesar audios si mejoras el prompt
5. ✅ Detectar duplicados (source_message_id)
6. ✅ Flag de revisión manual
7. ✅ Análisis de costos de OpenAI
8. ✅ Debugging completo
9. ✅ Categorización inteligente con aliases
10. ✅ Matching de merchants normalizado

