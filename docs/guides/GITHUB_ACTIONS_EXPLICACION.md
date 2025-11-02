# 🤖 GitHub Actions - Explicación de Triggers

**Cuándo se ejecutan los workflows automáticamente.**

---

## 🎯 **Workflows Configurados**

### **1. CI (Tests) - `ci.yml`**

**Se ejecuta cuando:**
```
✅ Push a main/develop Y cambias:
   - src/** (código fuente)
   - tests/** (tests)
   - pyproject.toml (dependencias)
   - poetry.lock (dependencias)
   - .github/workflows/ci.yml (el workflow mismo)

❌ NO se ejecuta cuando cambias:
   - docs/** (documentación)
   - *.md (archivos markdown)
   - terraform/** (infraestructura)
   - .vscode/** (configuración de editor)
```

**Qué hace:**
- Corre tests con pytest
- Linting con ruff
- Type checking con mypy
- Coverage report

**Tiempo:** ~2-3 minutos

---

### **2. Deploy - `deploy.yml`**

**Se ejecuta cuando:**
```
✅ Push a main Y cambias:
   - src/** (código de la API)
   - alembic/** (migraciones)
   - scripts/** (seeds y scripts)
   - pyproject.toml (dependencias)
   - poetry.lock (dependencias)
   - Dockerfile (imagen Docker)
   - .dockerignore
   - alembic.ini
   - .github/workflows/deploy.yml (el workflow mismo)

❌ NO se ejecuta cuando cambias:
   - docs/** (documentación)
   - **.md (archivos markdown)
   - terraform/** (infraestructura)
   - .vscode/** (configuración de editor)
   - .github/workflows/ci.yml (solo CI)
```

**Qué hace:**
1. Sync código al EC2
2. Build Docker image
3. Restart contenedor
4. Health check

**Tiempo:** ~2-3 minutos

---

## 📝 **Ejemplos Prácticos**

### **Cambio en Documentación:**

```bash
# Editas README.md
echo "# Nuevo contenido" >> README.md

git add README.md
git commit -m "docs: actualizar README"
git push origin main

# Resultado:
❌ CI: NO corre (no hay cambios en código)
❌ Deploy: NO corre (no hay cambios en código)
✅ Solo se sube al repo
```

### **Cambio en Código:**

```bash
# Editas una ruta de API
code src/myproject.api/routes/expenses.py

git add src/
git commit -m "feat: mejorar endpoint de expenses"
git push origin main

# Resultado:
✅ CI: Corre (hay cambios en src/)
✅ Deploy: Corre (hay cambios en src/)
✅ En 3 min: producción actualizada
```

### **Cambio en Terraform:**

```bash
# Editas Terraform
code terraform/modules/compute/main.tf

git add terraform/
git commit -m "infra: actualizar EC2 config"
git push origin main

# Resultado:
❌ CI: NO corre (Terraform no afecta la app)
❌ Deploy: NO corre (Terraform no afecta la app)
✅ Solo se sube al repo

# Para aplicar cambios de Terraform:
cd terraform/environments/dev
terraform apply
```

### **Cambio en Dependencias:**

```bash
# Agregas una nueva librería
poetry add requests

git add pyproject.toml poetry.lock
git commit -m "deps: add requests library"
git push origin main

# Resultado:
✅ CI: Corre (dependencias cambiaron)
✅ Deploy: Corre (necesita rebuild con nueva lib)
```

---

## 🔄 **Deploy Manual (Sin Importar lo que Cambies)**

Si quieres forzar un deploy sin hacer cambios en código:

### **Opción A: Desde GitHub UI**

```
1. Ir a: https://github.com/luisfarfan/myproject.api/actions
2. Sidebar → "Deploy to AWS EC2"
3. Click "Run workflow"
4. Select branch: main
5. Click "Run workflow"
```

### **Opción B: Script Manual**

```bash
./scripts/redeploy.sh
```

---

## 📊 **Qué Archivos Activan Qué:**

| Archivo Cambiado | CI | Deploy | Por Qué |
|------------------|----|----|---------|
| `src/**/*.py` | ✅ | ✅ | Código de la app |
| `tests/**/*.py` | ✅ | ❌ | Solo tests |
| `alembic/**/*.py` | ❌ | ✅ | Migraciones de BD |
| `scripts/**/*.py` | ❌ | ✅ | Seeds y scripts |
| `docs/**/*.md` | ❌ | ❌ | Solo documentación |
| `README.md` | ❌ | ❌ | Solo documentación |
| `pyproject.toml` | ✅ | ✅ | Dependencias |
| `Dockerfile` | ❌ | ✅ | Build de imagen |
| `terraform/**` | ❌ | ❌ | Infraestructura (separado) |

---

## 💡 **Ventajas de Esta Configuración:**

### **Eficiencia:**
```
✅ No redeploys innecesarios
✅ Ahorra tiempo (3 min por deploy)
✅ Ahorra recursos de GitHub Actions (2000 min gratis/mes)
✅ Menos riesgo (no tocas producción sin necesidad)
```

### **Control:**
```
✅ Deploy automático solo cuando cambias código
✅ Tests solo cuando cambias código/tests
✅ Puedes forzar deploy manual si quieres
```

---

## 🚀 **Siguiente Push:**

```bash
git push origin main

# Como solo moviste docs:
❌ CI: NO correrá
❌ Deploy: NO correrá
✅ Solo sube la documentación organizada

# Para ver:
https://github.com/luisfarfan/myproject.api/actions
# Verás: "No workflow runs yet" (normal)
```

**El próximo deploy será cuando cambies algo en `src/` o `alembic/`** ✅

---

**¿Hacemos el push ahora?** 🚀
