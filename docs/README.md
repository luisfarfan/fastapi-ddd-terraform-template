# 📚 Documentación de Luppa

**Índice organizado de toda la documentación del proyecto.**

---

## 🚀 **Quick Start**

- [**SESION_RESUMEN.md**](../SESION_RESUMEN.md) - Resumen ejecutivo de todo el proyecto
- [**Guía Rápida**](guides/QUICKSTART.md) - Empezar a usar Luppa en 5 minutos

---

## 📂 **Documentación por Categoría**

### **1. API Documentation** 📡

- [**API General**](API.md) - Documentación general de la API
- [**API Endpoints**](ENDPOINTS.md) - Referencia rápida de endpoints
- [**API Auth**](API_AUTH.md) - Autenticación y JWT
- [**API Merchants**](API_MERCHANTS.md) - CRUD de merchants
- [**API Mobile**](API_MOBILE.md) - Endpoints optimizados para móvil
- [**API Expenses**](API_EXPENSES.md) - Gestión de gastos
- [**CRUD Expenses**](api/CRUD_EXPENSES.md) - CRUD completo con Clean Architecture ✨
- [**Setup API**](api/SETUP_OPTIMIZATION.md) - Optimización de performance y cache 🚀
- [**Filtros Múltiples**](api/FILTROS_MULTIPLES.md) - Filtrado avanzado por múltiples categorías/merchants 🎯
- [**API Categories & Merchants**](api/CATEGORIES_MERCHANTS_API.md) - Filtros para Flutter
- [**Validación de Texto**](api/VALIDACION_TEXTO.md) - Validación inteligente de textos ✨
- [**Categorías Dinámicas**](api/CATEGORIAS_DINAMICAS.md) - Auto-learning de categorías 🧠
- [**Mobile Resumen**](api/API_MOBILE_RESUMEN.md) - Resumen de API móvil
- [**Ejemplos de Uso**](api/EJEMPLO_USO.md) - Ejemplos prácticos
- [**Audio Processing**](AUDIO_PROCESSING_FLOW.md) - Flujo de procesamiento de audio
- [**Opción B Completa**](api/OPCION_B_COMPLETA.md) - Implementación de audio messages

---

### **2. Base de Datos** 🗄️

- [**Database Schema**](DATABASE.md) - Schema completo con ERD
- [**Schema Summary**](SCHEMA_SUMMARY.md) - Resumen ejecutivo del schema
- [**Schema Diagram**](SCHEMA_DIAGRAM.md) - Diagramas visuales

---

### **3. Deployment** 🚀

- [**Deploy Exitoso**](deployment/DEPLOY_EXITOSO.md) - Información del deployment actual
- [**HTTPS Configurado**](deployment/HTTPS_CONFIGURADO.md) - Configuración de SSL
- [**Cómo Redesplegar**](deployment/COMO_REDESPLEGAR.md) - Guía de redeploy

---

### **4. Infrastructure (Terraform)** ☁️

- [**Terraform README**](infrastructure/README.md) - Guía general de Terraform
- [**Terraform Checklist**](infrastructure/CHECKLIST.md) - Pre-requisitos
- [**Cómo Usar Terraform**](infrastructure/COMO_USAR.md) - Paso a paso
- [**Infraestructura Creada**](infrastructure/INFRAESTRUCTURA_CREADA.md) - Recursos AWS
- [**Resumen Final**](infrastructure/RESUMEN_FINAL.md) - Resumen de Terraform
- [**Progreso**](infrastructure/PROGRESO.md) - Estado de implementación

---

### **5. Architecture** 🏛️

- [**Clean Architecture**](architecture/CLEAN_ARCHITECTURE.md) - Arquitectura del proyecto
- [**Comparación V1 vs V2**](architecture/COMPARACION_ARQUITECTURAS.md) - Legacy vs Clean Arch

---

### **6. Development** 💻

- [**Debugging**](DEBUGGING.md) - Debugging con VSCode
- [**ChatGPT Mejoras**](development/MEJORAS_CHATGPT_MONEDAS.md) - Optimizaciones de ChatGPT
- [**Prompt Dinámico**](development/PROMPT_DINAMICO_REDIS.md) - Prompt con Redis
- [**Context for AI**](development/CONTEXT_FOR_AI.md) - Contexto para AI agents
- [**Flutter Context**](development/FLUTTER_CONTEXT.md) - Contexto para app Flutter

---

### **7. Guides** 📖

- [**Quick Start**](guides/QUICKSTART.md) - Inicio rápido
- [**Configurar GitHub**](guides/CONFIGURAR_GITHUB.md) - Múltiples cuentas GitHub
- [**Configurar GitHub Actions**](guides/CONFIGURAR_GITHUB_ACTIONS.md) - CI/CD automático
- [**Implementation Summary**](IMPLEMENTATION_SUMMARY.md) - Resumen de implementación

---

### **8. Reference** 📋

- [**Gitignore Reference**](.gitignore.md) - Referencia de .gitignore

---

## 🎯 **Para Empezar**

### **Nuevo en el Proyecto:**
1. Lee [SESION_RESUMEN.md](../SESION_RESUMEN.md)
2. Sigue [Quick Start](guides/QUICKSTART.md)
3. Explora [API Docs](API.md)

### **Desarrollo:**
1. [Debugging Guide](DEBUGGING.md)
2. [Database Schema](DATABASE.md)
3. [Redeploy Guide](deployment/COMO_REDESPLEGAR.md)

### **Deployment:**
1. [Terraform Guide](infrastructure/README.md)
2. [Deploy Guide](deployment/DEPLOY_EXITOSO.md)
3. [GitHub Actions](guides/CONFIGURAR_GITHUB_ACTIONS.md)

---

## 📊 **Estructura del Proyecto**

```
myproject.
├── README.md                    ← Inicio
├── SESION_RESUMEN.md           ← Resumen ejecutivo
│
├── docs/
│   ├── README.md               ← Este archivo
│   │
│   ├── api/                    ← Documentación de API
│   │   ├── API.md
│   │   ├── API_MOBILE.md
│   │   ├── ENDPOINTS.md
│   │   └── ...
│   │
│   ├── deployment/             ← Deployment y HTTPS
│   │   ├── DEPLOY_EXITOSO.md
│   │   ├── HTTPS_CONFIGURADO.md
│   │   └── COMO_REDESPLEGAR.md
│   │
│   ├── infrastructure/         ← Terraform (movido desde raíz)
│   │   ├── README.md
│   │   ├── CHECKLIST.md
│   │   └── ...
│   │
│   ├── development/            ← Desarrollo y mejoras
│   │   ├── MEJORAS_CHATGPT.md
│   │   ├── PROMPT_DINAMICO.md
│   │   └── ...
│   │
│   └── guides/                 ← Guías paso a paso
│       ├── QUICKSTART.md
│       ├── CONFIGURAR_GITHUB.md
│       └── ...
│
├── src/                        ← Código fuente
├── terraform/                  ← IaC (Terraform)
├── .github/workflows/          ← CI/CD
└── ...
```

---

**Documentación actualizada:** 19 de Octubre, 2025

