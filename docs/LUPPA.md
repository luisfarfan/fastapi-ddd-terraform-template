# 🧭 Flujo general de la app Luppa

## 🩵 1. Pantalla de bienvenida / introducción

**Objetivo:** generar conexión emocional y explicar el propósito de Luppa.

**Animación inicial con logo + tagline:**
> "Luppa — tu dinero, más claro que nunca."

**3 slides con ilustraciones tipo Material You:**

1. Control total: visualiza a dónde va tu dinero.
2. Automatiza tus gastos: olvídate de anotar cada compra.
3. Habla con Luppa: "Compré café 10 soles" → gasto registrado.

Botón grande "Comenzar" → Onboarding.

🧠 **Sugerencia:** usar micro-interacciones suaves (transiciones, "swipe" con haptic feedback).

## 🧩 2. Onboarding inteligente (perfil del usuario)

**Objetivo:** conocer hábitos financieros y personalizar la experiencia.

**Preguntas tipo chat (con emojis y tono humano):**

### "¿Cómo te gustaría que te ayude Luppa?"
👉 Controlar gastos / Ahorrar más / Saber en qué gasto / Todo eso

### "¿Tienes metas este mes?"
👉 Ahorro / Pagar deuda / Solo controlar

### "¿Con qué frecuencia revisas tus gastos?"
👉 Diario / Semanal / Casi nunca

### "¿Qué método usas más?"
👉 Débito / Crédito / Efectivo / Transferencias

Según respuestas → se define un perfil inicial:

- **Explorador financiero** (nuevo)
- **Controlador** (quiere precisión)
- **Ahorrador** (busca metas)
- **Laissez-faire** (busca automatización sin esfuerzo)

🧠 **Extra:** la IA puede generar un texto motivador:

> "Perfecto, Luis 💪 Te ayudaremos a organizar tus finanzas sin estrés.
> Tu primera meta: tener claro tu flujo de dinero este mes."

## 📊 3. Personalización del dashboard inicial

**Objetivo:** mostrar una primera vista que se sienta "hecha para mí".

Layout dinámico según perfil.

- **Explorador:** muestra "Consejos para comenzar".
- **Controlador:** muestra gráficos y porcentaje por categoría.
- **Ahorrador:** muestra "Tu meta del mes: S/ X / S/ Y ahorrado".

### Módulos:

1. Saldo total (ingresos − gastos).
2. Últimos movimientos.
3. Categorías más usadas.
4. Atajo: "Registrar gasto con voz".

## 💳 4. Registro de cuentas

**Objetivo:** centralizar las fuentes de dinero.

**Tipos:** 💰 Efectivo, 🏦 Cuenta de débito, 💳 Tarjeta de crédito, 💼 Otros.

Opción de conectar automáticamente (integraciones bancarias o por CSV).

### Campos manuales:

- Nombre cuenta
- Saldo actual
- Tipo (activo/pasivo)
- Moneda
- Notas o alias

Posibilidad de asignar color + emoji a cada cuenta.

🧠 **Extra idea:** Luppa puede sugerir agrupaciones:

> "¿Deseas que tus cuentas del BCP y BBVA se agrupen como 'bancos principales'?"

## 🧾 5. Registro de gastos (manual y automático)

**Objetivo:** simplificar al máximo el ingreso de movimientos.

### 🟦 Manual

Botón + grande "Registrar gasto".

**Campos:** monto, categoría, método de pago, nota.

- Autocompletado de categorías según historial.
- Acceso rápido a categorías recientes.

### 🤖 Automático / Lenguaje natural

Input tipo chat:
```
"Compré un café en Starbucks por 12 soles con tarjeta."
→ Detecta: monto = 12 S/, categoría = Comida > Café, método = Tarjeta.
```

O también por voz (Speech-to-Text).

💡 La IA clasifica, guarda y puede sugerir emojis + color para la categoría.

## ⚙️ 6. Automatización en background

**Objetivo:** convertir a Luppa en un asistente pasivo.

### Permisos opcionales:

1. Leer notificaciones bancarias (Android + iOS API).
2. Analizar correos con facturas o recibos (integración Gmail/Outlook).
3. Leer SMS con alertas de compras.

### Motor de detección:

- Extrae monto, comercio, fecha.
- Categoriza automáticamente.
- Notifica: "💳 Registramos tu compra en Tambo — S/ 8.50 (Snacks)".
- Dashboard se actualiza sin intervención manual.

🧠 **Extra:** "Modo fantasma" → registra en silencio y sincroniza cuando hay Wi-Fi.

## 🧠 7. IA financiera y resumen

**Objetivo:** entregar valor analítico real.

**Resumen diario/semanal tipo chat:**
> "Gastaste S/ 230 esta semana. Tu categoría top fue 'Comida afuera' (40 %)."

### Insights automáticos:

- "Estás gastando 15 % más que el mes pasado."
- "Si mantienes este ritmo, llegarás a S/ 1200 en Comida."

**Sugerencias tipo coach:**
> "¿Quieres que te avise si superas tu límite semanal en Delivery?"

## 🧘‍♂️ 8. Gamificación y metas

**Objetivo:** mantener el hábito.

- "Reto 30 días sin gastar de más."
- "Logro: registraste 10 gastos seguidos."
- "Badge: Primer mes con saldo positivo."

Recompensas visuales o fondos premium.

## 💡 9. Extras que puedes añadir

1. Widget Android/iOS: registrar gasto o ver saldo rápido.
2. Modo viaje: cambio de moneda, presupuesto temporal.
3. Análisis por voz: "Luppa, ¿cuánto gasté en comida este mes?"
4. Integración con Google Calendar: gastos asociados a eventos ("Cena con amigos – S/ 80").

## 🎨 Flujo de pantallas (resumen para mockups)

1. **Splash + Introducción**
   → Pantalla intro (3 slides + "Comenzar").
2. **Onboarding – Preguntas**
   → Flow tipo chat.
3. **Dashboard personalizado**
   → Cards + gráficos según perfil.
4. **Registrar cuentas**
   → Lista + formulario + colores.
5. **Registrar gasto**
   → Manual / IA chat.
6. **Automatización**
   → Permisos + configuración background.
7. **Resumen IA**
   → Chat tipo "coach financiero".
8. **Gamificación / Metas**
   → Badges, reto mensual.
