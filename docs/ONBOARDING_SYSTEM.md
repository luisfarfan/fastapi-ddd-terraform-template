# 🎯 Sistema de Onboarding y Perfiles de Categorías

## 📋 Objetivo

El onboarding personaliza las categorías de gastos según el perfil y estilo de vida del usuario, haciendo que las categorías más relevantes sean más visibles y accesibles.

---

## ❓ Preguntas del Onboarding

### **1. ¿Cómo te gustaría que te ayude Luppa?**
**Tipo:** Selección única
**Opciones:**
- `controlar_gastos` - Quiero saber exactamente en qué gasto
- `ahorrar_mas` - Quiero ahorrar más dinero
- `saber_en_que_gasto` - Solo quiero entender mis gastos
- `todo_eso` - Quiero control total (controlar, ahorrar y entender)

**Propósito:** Define el nivel de engagement inicial y el perfil financiero base.

---

### **2. ¿Tienes metas financieras este mes?**
**Tipo:** Selección única
**Opciones:**
- `ahorro` - Quiero ahorrar X cantidad
- `pagar_deuda` - Tengo deudas que quiero pagar
- `solo_controlar` - Solo quiero llevar registro
- `aun_no_se` - Aún no tengo metas definidas

**Propósito:** Indica si el usuario necesita tracking de metas y presupuestos.

---

### **3. ¿Con qué frecuencia revisas tus gastos?**
**Tipo:** Selección única
**Opciones:**
- `diario` - Todos los días
- `semanal` - Una vez por semana
- `casi_nunca` - Casi nunca, pero quiero empezar
- `mensual` - Una vez al mes

**Propósito:** Define el nivel de participación activa vs pasiva.

---

### **4. ¿Qué método de pago usas más?**
**Tipo:** Selección múltiple
**Opciones:**
- `debito` - Tarjeta de débito
- `credito` - Tarjeta de crédito
- `efectivo` - Efectivo
- `transferencias` - Transferencias/Pago QR
- `digital_wallets` - Billeteras digitales (Yape, Plin, etc.)

**Propósito:** Indica preferencias tecnológicas y hábitos financieros.

---

### **5. ¿Tienes hijos?**
**Tipo:** Selección única
**Opciones:**
- `si` - Sí, tengo hijos
- `no` - No tengo hijos
- `planeando` - Estamos planeando tener

**Propósito:** Indica necesidad de categorías familiares (educación, entretenimiento familiar, etc.).

---

### **6. ¿Cuál es tu situación laboral?**
**Tipo:** Selección única
**Opciones:**
- `empleado_oficina` - Empleado (oficina/presencial)
- `trabajo_remoto` - Trabajo remoto/desde casa
- `freelancer` - Freelancer/Independiente
- `estudiante` - Estudiante
- `jubilado` - Jubilado/Retirado
- `desempleado` - Actualmente sin empleo

**Propósito:** Define gastos relacionados con trabajo, transporte, tecnología, etc.

---

### **7. ¿Qué tipo de servicios digitales usas?**
**Tipo:** Selección múltiple
**Opciones:**
- `streaming` - Streaming (Netflix, Disney+, etc.)
- `musica` - Música (Spotify, YouTube Music)
- `software` - Software/Suscripciones (Adobe, Office 365)
- `cloud` - Almacenamiento en la nube (iCloud, Google Drive)
- `gaming` - Videojuegos (Steam, PlayStation Plus)
- `ninguno` - No uso servicios digitales de pago

**Propósito:** Activa categorías de suscripciones digitales y entretenimiento.

---

### **8. ¿Usas servicios de delivery/comida rápida?**
**Tipo:** Selección múltiple
**Opciones:**
- `rappi` - Rappi
- `uber_eats` - Uber Eats
- `glovo` - Glovo
- `pedidosya` - PedidosYa
- `comida_rapida` - Comida rápida presencial
- `no_uso` - Casi nunca uso delivery

**Propósito:** Define si se priorizan categorías de delivery y comida fuera de casa.

---

### **9. ¿Tienes mascotas?**
**Tipo:** Selección única
**Opciones:**
- `si` - Sí, tengo mascotas
- `no` - No tengo mascotas
- `planeando` - Estoy pensando en adoptar

**Propósito:** Activa categorías de veterinaria, comida para mascotas, accesorios.

---

### **10. ¿Practicas algún deporte o actividad física?**
**Tipo:** Selección múltiple
**Opciones:**
- `gimnasio` - Gimnasio
- `deporte` - Deporte (fútbol, natación, etc.)
- `yoga_pilates` - Yoga/Pilates
- `running` - Running/Caminatas
- `ninguno` - No hago actividad física regular

**Propósito:** Activa categorías de salud, gimnasio, equipo deportivo.

---

### **11. ¿Eres propietario o alquilas?**
**Tipo:** Selección única
**Opciones:**
- `propietario` - Soy propietario
- `alquilo` - Alquilo
- `vivo_con_familia` - Vivo con mi familia

**Propósito:** Define si se priorizan gastos de alquiler, mantenimiento del hogar, servicios.

---

### **12. ¿Tienes vehículo propio?**
**Tipo:** Selección única
**Opciones:**
- `auto` - Sí, tengo auto
- `moto` - Sí, tengo moto
- `ambos` - Tengo auto y moto
- `no` - No tengo vehículo

**Propósito:** Activa categorías de transporte (gasolina, mantenimiento, estacionamiento).

---

### **13. ¿Cuántas personas viven en tu hogar?**
**Tipo:** Selección única
**Opciones:**
- `solo` - Solo yo
- `pareja` - Pareja (2 personas)
- `familia_pequena` - Familia pequeña (3-4 personas)
- `familia_grande` - Familia grande (5+ personas)

**Propósito:** Define escala de gastos (supermercado, servicios, etc.).

---

### **14. ¿Qué tipo de entretenimiento prefieres?**
**Tipo:** Selección múltiple
**Opciones:**
- `cine` - Cine
- `conciertos` - Conciertos/Eventos
- `restaurantes` - Restaurantes/Salir a comer
- `viajes` - Viajes/Turismo
- `hobbies` - Hobbies/Actividades creativas
- `hogar` - Prefiero quedarme en casa

**Propósito:** Define preferencias de entretenimiento y categorías relacionadas.

---

## 🎭 Perfiles Generados

Basado en las respuestas, se asignan perfiles que determinan qué categorías se priorizan.

### **A) Perfil Financiero** (de pregunta 1)
- `controlador` - Quiere precisión y detalle
- `ahorrador` - Enfocado en metas de ahorro
- `explorador` - Solo quiere entender sus gastos
- `laissez_faire` - Quiere automatización sin esfuerzo

### **B) Perfil de Estilo de Vida** (combinación de respuestas 5, 6, 7, 8, 9, 11, 12, 13)

#### **1. Perfil Digital/Tech** 🖥️
**Criterios:**
- Trabajo remoto + Servicios digitales (streaming, música, software) + Uso frecuente de delivery

**Categorías Prioritarias:**
- Streaming (Netflix, Disney+, HBO Max, YouTube Premium)
- Música (Spotify, Apple Music)
- Software/Suscripciones (Adobe, Office 365, Notion)
- Cloud/Almacenamiento (iCloud, Google Drive)
- Gaming (Steam, PlayStation Plus, Xbox Game Pass)
- Delivery (Rappi, Uber Eats, Glovo)
- Comida rápida
- Tecnología/Electrónica
- Internet/Telecomunicaciones
- Cafeterías (si trabaja desde casa)

**Categorías Secundarias (disponibles pero poco visibles):**
- Educación (si no es estudiante)
- Salud infantil (si no tiene hijos)
- Veterinaria (si no tiene mascotas)

---

#### **2. Perfil Padre/Madre de Familia** 👨‍👩‍👧‍👦
**Criterios:**
- Tiene hijos + Familia (3+ personas) + Puede tener mascotas

**Categorías Prioritarias:**
- Educación (Mensualidad del colegio, Útiles escolares, Matrícula)
- Entretenimiento familiar (Parques, Cine familiar, Juguetes)
- Salud (Pediatra, Medicinas, Seguro médico familiar)
- Supermercado (Gran escala)
- Servicios del hogar (Luz, Agua, Internet, Gas)
- Ropa (Principalmente para hijos)
- Actividades extraescolares
- Veterinaria (si tiene mascotas)
- Transporte (si tiene vehículo)

**Categorías Secundarias:**
- Gaming personal
- Bares/Noches fuera
- Suscripciones premium

---

#### **3. Perfil Estudiante** 🎓
**Criterios:**
- Situación laboral: Estudiante + Puede vivir solo o con familia

**Categorías Prioritarias:**
- Educación (Matrícula, Mensualidad, Materiales, Cursos)
- Transporte (Pasajes, Uber, Taxi)
- Comida (Restaurantes económicos, Delivery, Supermercado básico)
- Tecnología (Laptop, Software educativo)
- Entretenimiento (Streaming, Gaming, Cine)
- Ropa básica
- Servicios básicos (si vive solo)

**Categorías Secundarias:**
- Mantenimiento del hogar
- Veterinaria
- Educación para hijos

---

#### **4. Perfil Empleado Presencial** 🏢
**Criterios:**
- Empleado oficina + Auto/Moto + Alquila o es propietario

**Categorías Prioritarias:**
- Transporte (Gasolina, Estacionamiento, Mantenimiento)
- Comida fuera (Almuerzos, Restaurantes)
- Servicios del hogar (Luz, Agua, Internet)
- Supermercado
- Alquiler (si alquila) o Mantenimiento (si es propietario)
- Ropa/Profesional
- Salud (Seguro médico, Doctor)

**Categorías Secundarias:**
- Streaming
- Veterinaria (si no tiene mascotas)
- Educación (si no es estudiante)

---

#### **5. Perfil Freelancer/Independiente** 💼
**Criterios:**
- Trabajo: Freelancer + Puede trabajar remoto o presencial

**Categorías Prioritarias:**
- Tecnología/Software (Herramientas de trabajo)
- Internet/Telecomunicaciones
- Servicios del hogar (si trabaja desde casa)
- Transporte (si necesita moverse)
- Comida (Delivery o Restaurantes según rutina)
- Salud (Seguro independiente)
- Educación continua (Cursos, Certificaciones)

**Categorías Secundarias:**
- Veterinaria
- Entretenimiento familiar

---

#### **6. Perfil Jubilado/Retirado** 🏖️
**Criterios:**
- Situación: Jubilado + Puede tener familia o vivir solo

**Categorías Prioritarias:**
- Salud (Medicinas, Doctor, Seguro médico)
- Supermercado
- Servicios del hogar
- Transporte (si tiene vehículo)
- Entretenimiento (Cine, Restaurantes, Viajes)
- Servicios (Limpieza, Mantenimiento del hogar)

**Categorías Secundarias:**
- Educación
- Tecnología avanzada
- Gaming

---

#### **7. Perfil Mínimo/Básico** 📱
**Criterios:**
- Usuario nuevo que no encaja claramente en otros perfiles
- Respuestas generales o no definidas

**Categorías Prioritarias (Básicas Universales):**
- Supermercado
- Comida (Restaurantes, Delivery básico)
- Transporte básico
- Servicios básicos (Luz, Agua, Internet)
- Salud básica
- Ropa básica

**Todas las demás categorías quedan disponibles pero poco visibles.**

---

## 🔄 Lógica de Asignación de Categorías

### **Paso 1: Análisis de Respuestas**
1. Se evalúan todas las respuestas
2. Se identifican los criterios que más se cumplen
3. Se asigna el perfil de estilo de vida más cercano

### **Paso 2: Priorización de Categorías**
1. **Categorías Prioritarias:** Se marcan como `is_preferred: true` y `priority: 1`
2. **Categorías Secundarias:** Se marcan como `is_preferred: false` y `priority: 2`
3. **Otras categorías:** Disponibles pero con `priority: 3` (poco visibles)

### **Paso 3: Creación de Relación Usuario-Categoría**
- Se crean registros en `user_category_preferences` (tabla que falta crear)
- Cada registro relaciona: `user_id`, `category_id`, `is_preferred`, `priority`, `is_visible`

### **Paso 4: Perfil Financiero**
- Se guarda `profile_type` en `users` según pregunta 1
- Valores: `controlador`, `ahorrador`, `explorador`, `laissez_faire`

---

## 📊 Ejemplo de Mapeo

### **Usuario: Carlos (Perfil Digital/Tech)**

**Respuestas:**
- Pregunta 1: `todo_eso`
- Pregunta 3: `diario`
- Pregunta 4: `debito`, `digital_wallets`
- Pregunta 5: `no`
- Pregunta 6: `trabajo_remoto`
- Pregunta 7: `streaming`, `musica`, `software`, `cloud`
- Pregunta 8: `rappi`, `uber_eats`
- Pregunta 11: `alquilo`
- Pregunta 12: `no`
- Pregunta 13: `solo`

**Resultado:**
- **Perfil Financiero:** `controlador` (derivado de "todo_eso")
- **Perfil Estilo de Vida:** `digital_tech`
- **Categorías Prioritarias:** Streaming, Música, Software, Cloud, Delivery, Tecnología
- **Categorías Secundarias:** Educación, Veterinaria (ocultas por defecto)

---

### **Usuario: María (Perfil Familia)**

**Respuestas:**
- Pregunta 1: `ahorrar_mas`
- Pregunta 3: `semanal`
- Pregunta 4: `credito`, `debito`
- Pregunta 5: `si`
- Pregunta 6: `empleado_oficina`
- Pregunta 7: `streaming` (solo para niños)
- Pregunta 9: `si` (mascotas)
- Pregunta 11: `propietario`
- Pregunta 12: `auto`
- Pregunta 13: `familia_grande`

**Resultado:**
- **Perfil Financiero:** `ahorrador`
- **Perfil Estilo de Vida:** `padre_familia`
- **Categorías Prioritarias:** Educación, Entretenimiento familiar, Salud, Supermercado, Servicios, Veterinaria, Transporte
- **Categorías Secundarias:** Gaming, Bares, Software premium

---

## 🎯 Próximos Pasos

1. ✅ Crear tabla `user_category_preferences` para relación usuario-categoría
2. ✅ Expandir catálogo de categorías globales (si es necesario)
3. ✅ Crear lógica de inferencia de perfiles
4. ✅ Crear endpoints de onboarding
5. ✅ Crear sistema de priorización de categorías en UI

---

## 📝 Notas de Diseño

- **Flexibilidad:** Usuario siempre puede agregar categorías manualmente
- **Evolución:** Perfil puede actualizarse si el usuario cambia sus hábitos
- **No restrictivo:** Todas las categorías disponibles, solo cambia la visibilidad
- **Aprendizaje:** Sistema puede aprender de gastos frecuentes y sugerir activar categorías

