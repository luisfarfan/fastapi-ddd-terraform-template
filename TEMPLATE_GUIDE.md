# 🎯 Guía: Convertir este Proyecto en Template Reutilizable

Esta guía explica cómo convertir este proyecto en un **template** para crear nuevos proyectos con la misma arquitectura.

---

## 📋 **Opciones Recomendadas**

### **Opción 1: Crear Branch Template (⭐ RECOMENDADO)**
- Mantener proyecto actual intacto
- Crear branch `template` limpio
- Fácil de actualizar
- Puedes seguir usando el proyecto actual

### **Opción 2: Crear Repo Template Separado**
- Repo GitHub independiente
- Más profesional
- Puedes hacer "Use this template" en GitHub
- Separación clara

### **Opción 3: Script de Renombrado**
- Automatizar cambio de nombres
- Útil para copias rápidas
- Menos mantenimiento

**Recomendación:** Usa **Opción 1 + Opción 2** (branch template + repo separado)

---

## 🚀 **Paso a Paso: Crear Template**

### **Paso 1: Crear Branch Template**

```bash
# Crear branch limpio desde main
git checkout -b template

# O si quieres desde un commit limpio anterior
git checkout main
git checkout -b template
```

### **Paso 2: Limpiar Datos Sensibles y Específicos**

Ejecuta el script de limpieza:

```bash
# Ejecutar script de template-ificación
./scripts/make_template.sh
```

Esto:
- ✅ Reemplaza "myproject. → "{{PROJECT_NAME}}"
- ✅ Elimina credenciales sensibles
- ✅ Limpia configuración específica
- ✅ Genera `TEMPLATE_SETUP.md`

### **Paso 3: Verificar y Commit**

```bash
# Revisar cambios
git status
git diff

# Si todo se ve bien, commit
git add .
git commit -m "feat: Create template version for new projects"
git push origin template
```

### **Paso 4: Crear Repo Template en GitHub (Opcional)**

1. Crear nuevo repo: `fastapi-ddd-terraform-template`
2. Push del branch template:
   ```bash
   git remote add template git@github.com:tu-usuario/fastapi-ddd-terraform-template.git
   git push template template:main
   ```
3. En GitHub: Settings → Template repository → ✅ Enable

---

## 📦 **Cómo Usar el Template**

### **Método 1: Clonar y Configurar**

```bash
# Clonar template
git clone git@github.com:tu-usuario/fastapi-ddd-terraform-template.git mi-nuevo-proyecto
cd mi-nuevo-proyecto

# Ejecutar setup
./scripts/setup_new_project.sh MiNuevoProyecto mi-nuevo-proyecto
```

### **Método 2: GitHub Template Button**

1. Ir a: https://github.com/tu-usuario/fastapi-ddd-terraform-template
2. Click "Use this template"
3. Crear nuevo repo
4. Clonar y ejecutar setup

---

## 🔄 **Actualizar el Template**

Cuando quieras actualizar el template con mejoras del proyecto principal:

```bash
# Desde el proyecto principal
git checkout main
git pull

# Merge al branch template
git checkout template
git merge main

# Resolver conflictos si hay (preferir template en conflictos)
# Limpiar cualquier dato específico que se haya agregado
./scripts/make_template.sh

git commit -m "chore: Update template with latest improvements"
git push origin template
```

---

## 📝 **Qué se Reemplaza en el Template**

### **Nombres y Referencias:**

- `myproject. → `{{PROJECT_NAME}}` (lowercase)
- `Luppa` → `{{PROJECT_NAME_TITLE}}` (Title Case)
- `LUPPA` → `{{PROJECT_NAME_UPPER}}` (UPPERCASE)
- Descripciones específicas → Descripciones genéricas

### **Archivos que se Modifican:**

- `pyproject.toml`
- `README.md`
- `src/myproject.` → `src/{{project_name}}/`
- `terraform/environments/dev/variables.tf`
- `docker-compose.yml`
- `docs/` (algunos archivos)

### **Archivos que se Eliminan:**

- `terraform.tfstate*` (estado de Terraform)
- `.env` (si existe)
- `alembic/versions/*.py` (migraciones específicas - solo dejar ejemplo)
- Datos de seeds específicos
- Credenciales hardcodeadas

---

## 🎯 **Estructura del Template**

El template mantendrá:

✅ **Arquitectura DDD completa:**
- Domain layer (entities, value objects, repositories)
- Application layer (use cases, DTOs)
- Infrastructure layer (persistence, external services)
- Presentation layer (FastAPI routes, schemas)

✅ **Infraestructura Terraform:**
- Módulos (networking, compute, database, security)
- Variables configurables
- Documentación completa

✅ **Scripts y Herramientas:**
- Alembic migrations (estructura base)
- Seeds (ejemplos)
- Makefile con comandos útiles
- Scripts de deployment

✅ **CI/CD:**
- GitHub Actions workflow
- Testing setup
- Deployment automation

✅ **Documentación:**
- Arquitectura
- APIs
- Deployment guides
- Best practices

---

## ✅ **Checklist para Template**

Antes de considerar el template "listo":

- [ ] Todos los nombres "myproject. reemplazados
- [ ] Credenciales eliminadas o con placeholders
- [ ] Migraciones específicas eliminadas (solo estructura)
- [ ] Seeds específicos eliminados (solo ejemplos)
- [ ] Terraform state eliminado
- [ ] `.env` no incluido (solo `.env.example`)
- [ ] README actualizado con instrucciones de template
- [ ] Script `setup_new_project.sh` funcionando
- [ ] Documentación de template creada
- [ ] Test del template (crear proyecto de prueba)

---

## 🚨 **Importante**

### **Datos Sensibles:**
- ❌ NUNCA commitear `.env`
- ❌ NUNCA commitear `terraform.tfstate` con credenciales
- ❌ NUNCA commitear API keys reales
- ✅ Usar siempre `.env.example`

### **Mantener Separación:**
- Proyecto actual: sigue siendo "myproject.
- Template: versión genérica reutilizable
- Pueden evolucionar independientemente

---

## 📚 **Documentación Adicional**

Después de crear el template, asegúrate de tener:

1. `TEMPLATE_SETUP.md` - Cómo usar el template
2. `ARCHITECTURE.md` - Explicación de la arquitectura DDD
3. `DEPLOYMENT.md` - Cómo desplegar
4. `.github/` - Templates de PR, issues, etc.

---

## 🎉 **Ventajas del Template**

✅ **Rapidez:** Nuevo proyecto en minutos
✅ **Consistencia:** Misma arquitectura en todos los proyectos
✅ **Mejores Prácticas:** Ya incluidas
✅ **Aprendizaje:** Ver cómo está estructurado
✅ **Comunidad:** Compartir con otros desarrolladores

---

**¿Listo para crear el template?**

Ejecuta: `./scripts/make_template.sh`

