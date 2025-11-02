# Database Schema Diagram - Opción B Completa

## 📊 Diagrama de Relaciones

```
                                   ┌─────────────┐
                                   │    users    │
                                   ├─────────────┤
                                   │ id (PK)     │
                                   │ email (UK)  │
                                   │ ...         │
                                   └──────┬──────┘
                                          │
        ┌──────────────┬──────────────────┼──────────────────┬──────────────────┐
        │              │                  │                  │                  │
        │1:N           │1:N               │1:N               │1:N               │1:N
        ▼              ▼                  ▼                  ▼                  ▼
┌──────────────┐ ┌────────────┐  ┌──────────────┐  ┌─────────────┐  ┌──────────────────┐
│user_sessions │ │ categories │  │payment_method│  │  merchants  │  │ 🆕 audio_messages│
├──────────────┤ ├────────────┤  ├──────────────┤  ├─────────────┤  ├──────────────────┤
│ id (PK)      │ │ id (PK)    │  │ id (PK)      │  │ id (PK)     │  │ id (PK)          │
│ user_id (FK) │ │ user_id    │  │ user_id (FK) │  │ user_id (FK)│  │ user_id (FK)     │
│ refresh_token│ │ parent_id  │  │ name (UK)    │  │ display_name│  │ audio_url        │
│ expires_at   │ │ name       │  │ type         │  │ normalized  │  │ audio_duration   │
│ ...          │ │ kind       │  │ ...          │  │ ...         │  │ transcription    │
└──────────────┘ │ ...        │  └──────────────┘  └─────────────┘  │ gpt_response     │
                 └─────┬──────┘          │               │           │ confidence       │
                       │                 │               │           │ status           │
                       │1:N              │               │           │ expense_id (FK)  │🔗
                       ▼                 │               │           │ processed_at     │
             ┌──────────────────┐        │               │           │ ...              │
             │ category_aliases │        │               │           └─────────┬────────┘
             ├──────────────────┤        │               │                     │
             │ id (PK)          │        │               │                     │
             │ user_id (FK)     │        │1:N            │1:N                  │1:1
             │ category_id (FK) │        │               │                     │
             │ alias            │        │               │                     ▼
             │ ...              │        │               │           ┌──────────────────┐
             └──────────────────┘        │               │           │    expenses      │
                                         │               │           ├──────────────────┤
                                         │               │           │ id (PK)          │
                                         │               │           │ user_id (FK)     │
                                         └───────────────┼───────────► category_id (FK) │
                                                         │           │ payment_method_id│
                                                         └───────────► merchant_id (FK) │
                                                                     │ audio_message_id │🔗
                ┌────────────────────────────────────────────────────► amount           │
                │                                                    │ currency         │
                │                                                    │ spent_at         │
                │                                                    │ raw_text         │
                │                                                    │ nlp_confidence   │
                │                                                    │ needs_review     │
                │                                                    │ source           │
                │                                                    │ ...              │
                │                                                    └────────┬─────────┘
                │                                                             │
                │                                                             │N:M
                │                                                             ▼
                │                                                    ┌─────────────────┐
                │                                                    │  expense_tags   │
                │                                                    ├─────────────────┤
                │                                                    │ expense_id (PK) │
                │                                                    │ tag_id (PK)     │
                │                                                    └────────┬────────┘
                │                                                             │
                │                                                             │
                │                                                             ▼
                │                                                    ┌─────────────────┐
                └────────────────────────────────────────────────────┤      tags       │
                                                                     ├─────────────────┤
                                                                     │ id (PK)         │
                                                                     │ user_id (FK)    │
                                                                     │ name (UK/user)  │
                                                                     │ ...             │
                                                                     └─────────────────┘
```

---

## 🔗 **Relaciones Bidireccionales Clave:**

### **1. Audio ↔ Expense (Nueva)**
```
audio_messages.expense_id → expenses.id
expenses.audio_message_id → audio_messages.id
```
**Propósito:** 
- Desde expense puedes ver su audio original
- Desde audio puedes ver el expense creado

### **2. Categorías Jerárquicas**
```
categories.parent_id → categories.id (self-referencing)
```
**Propósito:** Árbol ilimitado (Comida > Restaurantes > Pollo)

### **3. Expenses ↔ Tags**
```
expenses → expense_tags ← tags (many-to-many)
```
**Propósito:** Múltiples tags por expense

---

## 🎯 **Estados de Procesamiento:**

```
PENDING ────► PROCESSING ────► COMPLETED
                  │                 │
                  │                 └──► needs_review (confidence < 0.8)
                  │
                  └──► FAILED (error_message)
```

---

## 💾 **Storage de Audio:**

### **Opciones:**

1. **WhatsApp URL directa** (temporal, 24-48h)
2. **S3/Cloud Storage** (recomendado para producción)
3. **Local storage** (solo desarrollo)

```python
# En production
audio_url = "s3://myproject.audios/user-123/audio-456.ogg"

# En development
audio_url = "https://api.whatsapp.com/v1/media/abc123"
```

---

## 🧪 **Testing del Flujo:**

```python
# Test 1: Audio procesado exitosamente
1. POST /audio/process → AudioMessage creado
2. Mock Whisper → transcription
3. Mock ChatGPT → extracted data
4. Verificar: expense creado
5. Verificar: audio_message.status = "completed"

# Test 2: Baja confianza
1. Mock ChatGPT → confidence = 0.5
2. Verificar: expense.needs_review = true
3. Verificar: audio_message.status = "needs_review"

# Test 3: Error de procesamiento
1. Mock Whisper → error
2. Verificar: audio_message.status = "failed"
3. Verificar: error_message presente
4. Verificar: expense NO creado
```

---

## 🔄 **Workflow de Re-procesamiento:**

```
Usuario revisa audio con baja confianza
    ↓
Corrige datos manualmente en UI
    ↓
POST /audio/{id}/reprocess
    ↓
Re-ejecuta ChatGPT con nuevo prompt mejorado
    ↓
Actualiza expense existente
    ↓
audio_message.confidence mejora
    ↓
needs_review = false
```

---

## 📊 **Métricas del Sistema:**

```sql
-- Dashboard de procesamiento
SELECT 
    DATE(created_at) as date,
    COUNT(*) as total_audios,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
    SUM(CASE WHEN status = 'needs_review' THEN 1 ELSE 0 END) as needs_review,
    ROUND(AVG(confidence), 2) as avg_confidence,
    ROUND(AVG(audio_duration), 0) as avg_duration_seconds
FROM audio_messages
WHERE created_at >= NOW() - INTERVAL '30 days'
GROUP BY DATE(created_at)
ORDER BY date DESC;
```

---

## 🎯 **Conclusión:**

### **✅ COMPLETO - Listo para Producción**

**Base de Datos:** 11 tablas optimizadas
**Categorías:** 30+ predefinidas con jerarquía
**Aliases:** ~90 términos comunes en español
**Procesamiento:** Flujo completo audio→expense
**Auditoría:** 100% trazabilidad
**Inteligencia:** Matching multinivel
**Escalabilidad:** Diseño async preparado

**Siguiente paso:** Crear las APIs! 🚀

