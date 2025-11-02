# 🎯 myproject - Personal Finance API with AI

> **Backend API para gestión de finanzas personales con inteligencia artificial**
> Procesa gastos desde texto natural usando ChatGPT, con soporte para jerga peruana.

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/luisfarfan/myproject-api/releases)
[![Deploy](https://img.shields.io/badge/deploy-automated-success.svg)](https://github.com/luisfarfan/myproject-api/actions)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)

---

## 🌐 **API en Producción**

```
Base URL:     https://myprojectapi.duckdns.org
Swagger UI:   https://myprojectapi.duckdns.org/docs
Health:       https://myprojectapi.duckdns.org/api/v1/health
Version:      https://myprojectapi.duckdns.org/api/v1/version
```

---

## ✨ **Features Principales**

### **🤖 Inteligencia Artificial**
- ✅ Integración con ChatGPT (GPT-4o-mini)
- ✅ Extracción de datos desde texto natural
- ✅ Soporte para jerga peruana: "lucas", "palos", "verdes"
- ✅ Detección inteligente de categorías (270 aliases)
- ✅ Creación automática de merchants y categorías

### **💰 Gestión de Gastos**
- ✅ Categorías recursivas (67 globales, 4 niveles)
- ✅ 6 monedas soportadas (PEN, USD, EUR, CLP, ARS, BRL)
- ✅ Sistema multi-usuario con aislamiento total
- ✅ Estadísticas detalladas (por categoría, merchant, fecha)
- ✅ Paginación y filtros avanzados

### **📱 API Móvil**
- ✅ Endpoints optimizados para Flutter/React Native
- ✅ Responses simplificados para listas
- ✅ Dashboard con estadísticas pre-calculadas
- ✅ Búsqueda de texto en gastos

### **⚡ Performance**
- ✅ Redis cache (90% más rápido)
- ✅ Async/await en todo el stack
- ✅ Optimización de queries con eager loading
- ✅ 40% reducción en costos de OpenAI

### **🔒 Seguridad**
- ✅ JWT authentication
- ✅ Password hashing con bcrypt
- ✅ HTTPS con Let's Encrypt
- ✅ RDS en subnet privada
- ✅ Security Groups configurados

---

## 🚀 **Quick Start**

### **1. Clonar el Repositorio**

```bash
git clone git@github.com-personal:luisfarfan/myproject-api.git
cd myproject-api
```

### **2. Instalar Dependencias**

```bash
# Instalar Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Instalar dependencias
poetry install
```

### **3. Configurar Servicios (Docker)**

```bash
# Iniciar PostgreSQL y Redis
docker compose up -d

# Aplicar migraciones
make db-upgrade

# Seed de datos
make db-seed-categories
make db-seed-currencies
```

### **4. Configurar .env**

```bash
cp env.example .env

# Editar .env con tu OpenAI API key
nano .env
```

### **5. Iniciar API**

```bash
make dev

# API corriendo en: http://localhost:8000
# Swagger UI en: http://localhost:8000/docs
```

---

## 📚 **Documentación Completa**

### **📖 General**
- [**Resumen de Sesión**](SESION_RESUMEN.md) - Overview completo del proyecto
- [**CHANGELOG**](CHANGELOG.md) - Historial de cambios
- [**Gitignore Reference**](.gitignore.md) - Referencia de archivos ignorados

---

### **📡 API Documentation**

#### **Guías Generales:**
- [**API General**](docs/API.md) - Documentación general de la API
- [**Endpoints Reference**](docs/ENDPOINTS.md) - Referencia rápida de todos los endpoints
- [**Implementation Summary**](docs/IMPLEMENTATION_SUMMARY.md) - Resumen de implementación

#### **Módulos Específicos:**
- [**Authentication API**](docs/API_AUTH.md) - JWT, login, registro, refresh tokens
- [**Merchants API**](docs/API_MERCHANTS.md) - CRUD de merchants con estadísticas
- [**Expenses API**](docs/API_EXPENSES.md) - Gestión de gastos
- [**Mobile API**](docs/API_MOBILE.md) - Endpoints optimizados para apps móviles
- [**Mobile API Resumen**](docs/api/API_MOBILE_RESUMEN.md) - Resumen ejecutivo para móvil
- [**Ejemplos de Uso**](docs/api/EJEMPLO_USO.md) - Ejemplos prácticos con curl
- [**Audio Processing**](docs/AUDIO_PROCESSING_FLOW.md) - Flujo de procesamiento de audio
- [**Opción B Audio**](docs/api/OPCION_B_COMPLETA.md) - Sistema de audio messages

---

### **🗄️ Base de Datos**

- [**Database Schema**](docs/DATABASE.md) - Schema completo con ERD y relaciones
- [**Schema Summary**](docs/SCHEMA_SUMMARY.md) - Resumen ejecutivo del schema
- [**Schema Diagram**](docs/SCHEMA_DIAGRAM.md) - Diagramas visuales de la base de datos

---

### **☁️ Infrastructure (Terraform + AWS)**

- [**Terraform README**](docs/infrastructure/README.md) - Guía general de Terraform
- [**Checklist Pre-Deploy**](docs/infrastructure/CHECKLIST.md) - Pre-requisitos antes de aplicar
- [**Cómo Usar Terraform**](docs/infrastructure/COMO_USAR.md) - Guía paso a paso
- [**Infraestructura Creada**](docs/infrastructure/INFRAESTRUCTURA_CREADA.md) - Recursos AWS desplegados
- [**Progreso**](docs/infrastructure/PROGRESO.md) - Estado de implementación
- [**Resumen Final**](docs/infrastructure/RESUMEN_FINAL.md) - Resumen ejecutivo de Terraform

**Recursos AWS:**
- EC2 t2.micro (Free Tier - FastAPI)
- RDS PostgreSQL 16 db.t3.micro (Free Tier)
- VPC con subnets públicas/privadas
- Security Groups configurados
- Elastic IP
- **Costo:** ~$1-3/mes (12 meses Free Tier)

---

### **🚀 Deployment**

- [**Deploy Exitoso**](docs/deployment/DEPLOY_EXITOSO.md) - Información del deployment actual
- [**HTTPS Configurado**](docs/deployment/HTTPS_CONFIGURADO.md) - SSL con Let's Encrypt + DuckDNS
- [**Cómo Redesplegar**](docs/deployment/COMO_REDESPLEGAR.md) - Guía de redeploy manual y automático

---

### **📖 Guías Paso a Paso**

- [**Quick Start**](docs/guides/QUICKSTART.md) - Empezar en 5 minutos
- [**Configurar GitHub**](docs/guides/CONFIGURAR_GITHUB.md) - Múltiples cuentas de GitHub
- [**GitHub Actions**](docs/guides/CONFIGURAR_GITHUB_ACTIONS.md) - CI/CD automático
- [**Explicación de Triggers**](docs/guides/GITHUB_ACTIONS_EXPLICACION.md) - Cuándo corren los workflows
- [**Versionamiento**](docs/guides/VERSIONAMIENTO.md) - Sistema de versiones con SemVer

---

### **💻 Development**

- [**Debugging**](docs/DEBUGGING.md) - Debug con VSCode
- [**Mejoras ChatGPT**](docs/development/MEJORAS_CHATGPT_MONEDAS.md) - Optimizaciones de ChatGPT
- [**Prompt Dinámico**](docs/development/PROMPT_DINAMICO_REDIS.md) - Prompt con Redis cache
- [**Context for AI**](docs/development/CONTEXT_FOR_AI.md) - Contexto para AI agents
- [**Flutter Context**](docs/development/FLUTTER_CONTEXT.md) - Contexto para integración con Flutter

---

## 🛠️ **Tech Stack**

### **Backend:**
- **Framework:** FastAPI (async)
- **Language:** Python 3.12
- **ORM:** SQLAlchemy 2.0 (async)
- **Database:** PostgreSQL 16
- **Cache:** Redis 7
- **Authentication:** JWT (python-jose)
- **Password:** bcrypt
- **Validation:** Pydantic v2

### **AI/ML:**
- **LLM:** OpenAI GPT-4o-mini
- **Speech:** Whisper-1
- **NLP:** Custom prompt engineering
- **Cache:** Redis for prompt optimization

### **Infrastructure:**
- **Cloud:** AWS (EC2 + RDS + VPC)
- **IaC:** Terraform (modular)
- **Container:** Docker + Docker Compose
- **Reverse Proxy:** Nginx
- **SSL:** Let's Encrypt (certbot)
- **DNS:** DuckDNS

### **CI/CD:**
- **Version Control:** Git + GitHub
- **CI/CD:** GitHub Actions
- **Deploy:** Automated on push to main
- **Versioning:** Semantic Versioning + Releases

---

## 📊 **Arquitectura**

```
┌─────────────────────────────────────────────┐
│  Client (iOS/Android)                       │
│  Flutter App                                │
└────────────────┬────────────────────────────┘
                 ↓ HTTPS
┌─────────────────────────────────────────────┐
│  myprojectapi.duckdns.org                       │
│  Let's Encrypt SSL                          │
└────────────────┬────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────┐
│  Nginx (Reverse Proxy)                      │
│  EC2 t2.micro (Ubuntu 22.04)                │
└────────────────┬────────────────────────────┘
                 ↓
┌─────────────────────────────────────────────┐
│  FastAPI (Docker)                           │
│  - Auth, Users, Expenses, Merchants         │
│  - ChatGPT Integration                      │
│  - Redis Cache                              │
└───────┬─────────────────────┬───────────────┘
        ↓                     ↓
┌──────────────────┐  ┌──────────────────┐
│ RDS PostgreSQL   │  │ Redis (Local)    │
│ db.t3.micro      │  │ Cache Layer      │
│ Private Subnet   │  │ Categories+Curr  │
└──────────────────┘  └──────────────────┘
```

---

## 💰 **Costos**

### **AWS (Primeros 12 meses):**
```
EC2 t2.micro:        $0/mes (Free Tier)
RDS db.t3.micro:     $0/mes (Free Tier)
Storage (20GB):      $0/mes (Free Tier)
Data Transfer:       ~$1-2/mes (15GB gratis)
───────────────────────────────────────────
Subtotal AWS:        ~$1-3/mes
```

### **Servicios Externos:**
```
DuckDNS:             $0 (gratis)
Let's Encrypt:       $0 (gratis)
OpenAI API:          ~$3/mes (100 requests/día)
───────────────────────────────────────────
TOTAL:               ~$4-6/mes
```

**Para 10-20 usuarios:** Ideal 🎯

---

## 🔄 **Desarrollo y Deploy**

### **Desarrollo Local:**

```bash
# Iniciar servicios
docker compose up -d

# Correr API
make dev

# Tests
make test

# Linting
make lint

# Format
make format
```

### **Deploy a AWS:**

```bash
# Automático (GitHub Actions)
git push origin main
# ✅ Deploy automático en 3 minutos

# Manual (script)
./scripts/redeploy.sh
# ✅ Deploy en 2 minutos
```

### **Crear Release:**

```bash
# Patch (bug fixes)
./scripts/release.sh patch    # v1.0.0 → v1.0.1

# Minor (new features)
./scripts/release.sh minor    # v1.0.0 → v1.1.0

# Major (breaking changes)
./scripts/release.sh major    # v1.0.0 → v2.0.0
```

---

## 🎓 **Para Empezar a Leer**

### **Si Eres Nuevo:**
1. [**Resumen de Sesión**](SESION_RESUMEN.md) - Empieza aquí para entender todo
2. [**Quick Start**](docs/guides/QUICKSTART.md) - Corre el proyecto en 5 minutos
3. [**API General**](docs/API.md) - Conoce la API

### **Si Vas a Desarrollar:**
1. [**Database Schema**](docs/DATABASE.md) - Entiende la estructura de datos
2. [**API Endpoints**](docs/ENDPOINTS.md) - Referencia de endpoints
3. [**Debugging Guide**](docs/DEBUGGING.md) - Debug con VSCode

### **Si Vas a Desplegar:**
1. [**Terraform Guide**](docs/infrastructure/README.md) - Infraestructura como código
2. [**Deploy Guide**](docs/deployment/DEPLOY_EXITOSO.md) - Info del deployment actual
3. [**GitHub Actions**](docs/guides/CONFIGURAR_GITHUB_ACTIONS.md) - CI/CD automático

### **Si Vas a Integrar con Flutter:**
1. [**Flutter Context**](docs/development/FLUTTER_CONTEXT.md) - Contexto para la app móvil
2. [**Mobile API**](docs/API_MOBILE.md) - Endpoints optimizados
3. [**Mobile API Resumen**](docs/api/API_MOBILE_RESUMEN.md) - Guía de integración

---

## 📖 **Índice Completo de Documentación**

### **📡 API**
| Documento | Descripción |
|-----------|-------------|
| [API.md](docs/API.md) | Documentación general de la API |
| [API_AUTH.md](docs/API_AUTH.md) | Autenticación y JWT |
| [API_MERCHANTS.md](docs/API_MERCHANTS.md) | CRUD de merchants |
| [API_MOBILE.md](docs/API_MOBILE.md) | API optimizada para móvil |
| [API_EXPENSES.md](docs/API_EXPENSES.md) | Gestión de gastos |
| [ENDPOINTS.md](docs/ENDPOINTS.md) | Referencia rápida de endpoints |
| [API_MOBILE_RESUMEN.md](docs/api/API_MOBILE_RESUMEN.md) | Resumen de API móvil |
| [EJEMPLO_USO.md](docs/api/EJEMPLO_USO.md) | Ejemplos prácticos con curl |
| [AUDIO_PROCESSING_FLOW.md](docs/AUDIO_PROCESSING_FLOW.md) | Flujo de procesamiento de audio |
| [OPCION_B_COMPLETA.md](docs/api/OPCION_B_COMPLETA.md) | Sistema de audio messages |

### **🗄️ Base de Datos**
| Documento | Descripción |
|-----------|-------------|
| [DATABASE.md](docs/DATABASE.md) | Schema completo con ERD |
| [SCHEMA_SUMMARY.md](docs/SCHEMA_SUMMARY.md) | Resumen ejecutivo del schema |
| [SCHEMA_DIAGRAM.md](docs/SCHEMA_DIAGRAM.md) | Diagramas visuales |

### **☁️ Infrastructure**
| Documento | Descripción |
|-----------|-------------|
| [Terraform README](docs/infrastructure/README.md) | Guía general de Terraform |
| [CHECKLIST](docs/infrastructure/CHECKLIST.md) | Pre-requisitos antes de apply |
| [COMO_USAR](docs/infrastructure/COMO_USAR.md) | Paso a paso para crear infra |
| [INFRAESTRUCTURA_CREADA](docs/infrastructure/INFRAESTRUCTURA_CREADA.md) | Recursos AWS creados |
| [PROGRESO](docs/infrastructure/PROGRESO.md) | Estado de implementación |
| [RESUMEN_FINAL](docs/infrastructure/RESUMEN_FINAL.md) | Resumen ejecutivo |

### **🚀 Deployment**
| Documento | Descripción |
|-----------|-------------|
| [DEPLOY_EXITOSO](docs/deployment/DEPLOY_EXITOSO.md) | Info del deployment actual |
| [HTTPS_CONFIGURADO](docs/deployment/HTTPS_CONFIGURADO.md) | SSL con Let's Encrypt |
| [COMO_REDESPLEGAR](docs/deployment/COMO_REDESPLEGAR.md) | Guía de redeploy |

### **📖 Guías**
| Documento | Descripción |
|-----------|-------------|
| [QUICKSTART](docs/guides/QUICKSTART.md) | Inicio rápido en 5 minutos |
| [CONFIGURAR_GITHUB](docs/guides/CONFIGURAR_GITHUB.md) | Múltiples cuentas de GitHub |
| [CONFIGURAR_GITHUB_ACTIONS](docs/guides/CONFIGURAR_GITHUB_ACTIONS.md) | Setup de CI/CD |
| [GITHUB_ACTIONS_EXPLICACION](docs/guides/GITHUB_ACTIONS_EXPLICACION.md) | Triggers y filtros |
| [VERSIONAMIENTO](docs/guides/VERSIONAMIENTO.md) | Sistema de versiones SemVer |

### **💻 Development**
| Documento | Descripción |
|-----------|-------------|
| [DEBUGGING](docs/DEBUGGING.md) | Debug con VSCode |
| [MEJORAS_CHATGPT_MONEDAS](docs/development/MEJORAS_CHATGPT_MONEDAS.md) | Optimizaciones de ChatGPT |
| [PROMPT_DINAMICO_REDIS](docs/development/PROMPT_DINAMICO_REDIS.md) | Prompt dinámico con cache |
| [CONTEXT_FOR_AI](docs/development/CONTEXT_FOR_AI.md) | Contexto para AI agents |
| [FLUTTER_CONTEXT](docs/development/FLUTTER_CONTEXT.md) | Integración con Flutter |

---

## 📁 **Estructura del Proyecto**

```
myproject/
├── src/myproject/              # Código fuente
│   ├── api/                # FastAPI application
│   │   ├── routes/         # Endpoints (auth, users, expenses, etc.)
│   │   └── schemas/        # Pydantic models
│   ├── core/               # Config, security, cache
│   ├── db/                 # Database models y session
│   └── services/           # Business logic (OpenAI, expenses, etc.)
│
├── alembic/                # Database migrations
├── scripts/                # Seeds y utilities
├── tests/                  # Unit y integration tests
├── docs/                   # 📚 Documentación (30+ archivos)
│   ├── api/                # Documentación de API
│   ├── deployment/         # Deploy y HTTPS
│   ├── development/        # Guías de desarrollo
│   ├── guides/             # Guías paso a paso
│   └── infrastructure/     # Terraform y AWS
│
├── terraform/              # Infrastructure as Code
│   ├── modules/            # Módulos reutilizables
│   └── environments/       # dev, staging, prod
│
├── .github/workflows/      # CI/CD con GitHub Actions
│   ├── ci.yml              # Tests automáticos
│   ├── deploy.yml          # Deploy automático
│   └── release.yml         # Releases automáticas
│
└── docker-compose.yml      # Servicios locales (Postgres, Redis)
```

---

## 🎯 **Casos de Uso**

### **Crear Gasto desde Texto:**

```bash
curl -X POST https://myprojectapi.duckdns.org/api/v1/expenses/from-text \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hoy comí pollo a la brasa en Pardos, 50 lucas"
  }'

# ChatGPT detecta:
# - "50 lucas" → PEN 50.00
# - "Pardos" → Merchant (auto-crea)
# - "pollo a la brasa" → Categoría específica (por alias)
```

### **Listar Gastos:**

```bash
curl https://myprojectapi.duckdns.org/api/v1/expenses?page=1&page_size=20 \
  -H "Authorization: Bearer {token}"

# Response:
# - Lista paginada
# - Merchant + category incluidos
# - Totales pre-calculados
```

### **Estadísticas (Dashboard):**

```bash
curl https://myprojectapi.duckdns.org/api/v1/expenses/stats?days=30 \
  -H "Authorization: Bearer {token}"

# Response:
# - Total gastado/ingresado
# - Top 5 categorías
# - Top 5 merchants
# - Breakdown diario (para gráficos)
```

---

## 🔧 **Comandos Útiles**

### **Desarrollo:**
```bash
make dev              # Iniciar API en desarrollo
make test             # Correr tests
make lint             # Linting
make format           # Format código
make db-upgrade       # Aplicar migraciones
make db-seed-categories  # Seed categorías
make db-seed-currencies  # Seed monedas
```

### **Deploy:**
```bash
./scripts/redeploy.sh         # Redeploy manual
./scripts/release.sh minor    # Crear release
git push origin main          # Deploy automático (GitHub Actions)
```

### **Terraform:**
```bash
cd terraform/environments/dev
terraform plan      # Ver cambios
terraform apply     # Aplicar cambios
terraform destroy   # Destruir infraestructura
```

---

## 🤝 **Contribuir**

### **Branching Strategy:**

```
main     → Producción (protegida)
develop  → Desarrollo (integración)
feature/* → Features individuales
hotfix/*  → Fixes urgentes
```

### **Commit Messages:**

```
feat: nueva funcionalidad
fix: corrección de bug
docs: actualización de documentación
refactor: refactorización
perf: mejora de performance
test: agregar tests
chore: mantenimiento
```

---

## 📧 **Contacto**

- **Email:** lucho.farfan9@gmail.com
- **GitHub:** [@luisfarfan](https://github.com/luisfarfan)
- **API:** https://myprojectapi.duckdns.org

---

## 📝 **License**

MIT License - Ver [LICENSE](LICENSE) para más detalles.

---

## 🎉 **Agradecimientos**

- FastAPI por el framework increíble
- OpenAI por la API de ChatGPT
- DuckDNS por el dominio gratuito
- Let's Encrypt por SSL gratuito
- AWS por el Free Tier generoso

---

**Hecho con ❤️ en Perú 🇵🇪**

**Versión:** 1.0.0 | **Última actualización:** 19 de Octubre, 2025
