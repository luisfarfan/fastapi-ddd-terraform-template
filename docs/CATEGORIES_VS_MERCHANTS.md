# 🏷️ Categories vs Merchants - Diferencia Fundamental

## 🎯 **El Problema que Planteas**

Tienes razón en estar confundido. Necesitamos aclarar:

**Pregunta clave:** ¿Netflix, Notion, Adobe, Prime, HBO, ChatGPT Plus son CATEGORÍAS o MERCHANTS?

---

## 📊 **Cómo Funciona ACTUALMENTE**

### **Categoría (Category)**
- **Propósito:** Clasificar el TIPO de gasto
- **Ejemplos:** "Entretenimiento", "Salud", "Transporte", "Educación"
- **Características:**
  - Jerarquía (padre/hijo)
  - Globales (user_id = NULL) O personales (user_id específico)
  - Se usan para agrupar/gruppear gastos
  - Permiten análisis por tipo

### **Merchant**
- **Propósito:** El comercio/servicio DONDE se hizo el gasto
- **Ejemplos:** "Pardo's Chicken", "BCP", "Wong", "Uber"
- **Características:**
  - Actualmente solo USER-SPECIFIC (user_id NOT NULL)
  - Se usan para tracking de frecuencia
  - Permiten estadísticas por comercio
  - Normalizados para evitar duplicados

---

## 🤔 **El Problema: Suscripciones Digitales**

### **Escenario Real:**

Usuario dice: *"Pagué Netflix 50 soles"*

**¿Cómo se guarda?**

**Opción A (Actual):**
- Category: "Entretenimiento" (o "Streaming")
- Merchant: "Netflix" (creado automáticamente para ese usuario)
- Expense: amount: 50, currency: PEN

**Problema:** Cada usuario tiene su propio "Netflix" como merchant, cuando es el MISMO servicio.

**Opción B (Propuesta):**
- Category: Podría ser "Streaming > Netflix" como subcategoría
- Merchant: Aún "Netflix" (pero duplicado por usuario)
- Expense: amount: 50, currency: PEN

**Problema:** Aún duplicación de merchants.

**Opción C (Ideal):**
- Category: "Suscripciones > Streaming > Netflix" (subcategoría específica)
- Merchant: Ya no necesario (o mantener pero compartido)
- Expense: amount: 50, currency: PEN

**Ventaja:** Evita duplicación.

---

## 💡 **Mi Análisis**

### **Netflix, Notion, Adobe DEBERÍAN SER:**

#### **Subcategorías dentro de Categorías**

**Razones:**

1. **Son TIPOS de gasto**, no comercios físicos
2. **Son globales** (solo hay un Netflix)
3. **Afectan el onboarding** (perfil Digital/Tech debe verlas)
4. **Mejor para análisis** ("gasté en suscripciones este mes")
5. **Evitan duplicación** (no cada usuario crea "Netflix")

### **Estructura Propuesta:**

```
Entretenimiento
├── Streaming
│   ├── Netflix (SUBCATEGORÍA específica)
│   ├── Disney+
│   ├── HBO Max
│   ├── Amazon Prime Video
│   └── Star+
├── Música
│   ├── Spotify
│   ├── Apple Music
│   └── YouTube Music
└── ...

(OR)

Suscripciones Digitales (NUEVA categoría raíz)
├── Streaming
│   ├── Netflix
│   ├── Disney+
│   └── ...
├── Música
│   ├── Spotify
│   └── ...
├── Software
│   ├── Adobe Creative Cloud
│   ├── Notion
│   ├── Figma
│   └── ...
├── Cloud Storage
│   ├── iCloud
│   ├── Google One
│   └── ...
└── ...

Comercios Tradicionales (Siguen siendo Merchants)
├── Pardo's Chicken
├── BCP
├── Wong
└── ...
```

---

## 🎯 **Respuesta Final**

### **¿Dónde va Netflix, Notion, etc.?**

**Como SUBCATEGORÍAS dentro de la jerarquía de Categories**

**Ejemplos:**

1. **Netflix** → Category: "Entretenimiento > Streaming > Netflix" (3 niveles)
2. **Notion** → Category: "Suscripciones > Software > Notion"
3. **Adobe** → Category: "Suscripciones > Software > Adobe Creative Cloud"
4. **Spotify** → Category: "Entretenimiento > Música > Spotify"

**Merchant:**
- Ya NO necesario para suscripciones digitales
- Se mantiene para comercios físicos (Pardo's, BCP, etc.)

---

## 🔧 **Cómo Implements Esto**

### **Paso 1: Agregar Subcategorías a Global Categories**

En `scripts/seed_global_categories.py`, expandir:

```
GLOBAL_CATEGORIES = {
    ...
    "Entretenimiento": {
        "children": {
            "Streaming": {
                "children": {
                    "Netflix": {"icon": "🎬"},
                    "Disney+": {"icon": "🪐"},
                    "HBO Max": {"icon": "🎭"},
                    ...
                }
            },
            "Música": {
                "children": {
                    "Spotify": {"icon": "🎵"},
                    "Apple Music": {"icon": "🍎"},
                    ...
                }
            }
        }
    }
}
```

### **Paso 2: Agregar Aliases**

Para que ChatGPT match:

```
"Netflix": ["netflix", "nf", "red"]
"Spotify": ["spotify", "music streaming"]
"Notion": ["notion", "notion.so"]
```

### **Paso 3: Actualizar Onboarding**

Profile Digital/Tech prioriza:
- "Entretenimiento > Streaming > Netflix"
- "Suscripciones > Software > Notion"
- etc.

---

## ✅ **Resumen para Ti**

**Netflix, Notion, etc. = CATEGORÍAS (subcategorías específicas)**

**NO son Merchants** porque:
- Son globales (un solo Netflix)
- Son tipos de gasto (no lugares físicos)
- Evitan duplicación

**Merchants quedan para:**
- Comercios físicos (Pardo's, Wong)
- Servicios locales (BCP, Uber)
- Sitios donde el usuario compra

---

## ❓ **Próximos Pasos**

**Antes de hacer código, confirma:**

1. ✅ ¿Estás de acuerdo con que Netflix/Notion son Categorías?
2. ❓ ¿Prefieres mantener "Entretenimiento" como padre O crear "Suscripciones Digitales"?
3. ❓ ¿Qué nivel de detalle quieres? (Netflix como categoría propia vs "Streaming" genérico)
4. ❓ ¿Agregamos TODAS las apps ahora O las vamos agregando on-demand?

**Una vez confirmes, armo la estructura completa y actualizo el seed script.** 🚀

