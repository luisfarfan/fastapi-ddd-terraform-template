# 🏷️ Versionamiento Profesional - Luppa

**Sistema de versionamiento con Semantic Versioning + GitHub Releases**

---

## 📋 **Sistema Implementado**

### **Semantic Versioning (SemVer)**

```
Formato: MAJOR.MINOR.PATCH

Ejemplos:
  v1.0.0  → Primera versión de producción
  v1.0.1  → Bug fix
  v1.1.0  → Nueva feature
  v2.0.0  → Breaking change
```

### **Cuándo Hacer Bump:**

| Tipo de Cambio | Versión | Ejemplo |
|----------------|---------|---------|
| **Bug fix** | PATCH (x.x.1) | Corregir error en endpoint |
| **Nueva feature** | MINOR (x.1.x) | Agregar endpoint nuevo |
| **Breaking change** | MAJOR (1.x.x) | Cambiar schema de response |
| **Docs/refactor** | No bump | Solo commit, sin tag |

---

## 🎯 **Flujo de Trabajo**

### **1. Desarrollo Normal (Sin Release)**

```bash
# Hacer cambios
code src/myproject....

# Commit con Conventional Commits
git add .
git commit -m "feat: agregar filtro por fecha en expenses"
git push origin main

# Resultado:
✅ Deploy automático
❌ NO crea release (no hay tag)
```

### **2. Crear Release (Cada 5-10 features)**

```bash
# Decidir qué tipo de bump hacer
# Bug fixes → v1.0.1
# New features → v1.1.0
# Breaking change → v2.0.0

# Crear tag
git tag v1.1.0 -m "Release v1.1.0: Mobile improvements"

# Push tag
git push origin v1.1.0

# Resultado:
✅ GitHub crea Release automáticamente
✅ Changelog generado automáticamente
✅ Visible en: github.com/luisfarfan/myproject.api/releases
```

---

## 📝 **Conventional Commits (Ya los Estás Usando)**

### **Formato:**

```
<type>(<scope>): <subject>

Ejemplos:
feat(api): add expense filtering by category
fix(db): correct category hierarchy query
docs(readme): update installation guide
refactor(services): optimize OpenAI prompt
perf(cache): improve Redis cache hit rate
chore(deps): update fastapi to v0.115.1
```

### **Types:**

| Type | Bump | Descripción | Ejemplo |
|------|------|-------------|---------|
| `feat` | MINOR | Nueva feature | `feat: add expense export to CSV` |
| `fix` | PATCH | Bug fix | `fix: correct date timezone handling` |
| `feat!` | MAJOR | Breaking change | `feat!: change expense schema` |
| `perf` | PATCH | Performance | `perf: optimize DB queries` |
| `refactor` | - | Refactor | `refactor: simplify auth logic` |
| `docs` | - | Documentación | `docs: add API examples` |
| `chore` | - | Mantenimiento | `chore: update dependencies` |
| `test` | - | Tests | `test: add expense service tests` |

---

## 🏷️ **Crear una Nueva Versión**

### **Paso 1: Decidir el Bump**

```bash
# Ver commits desde el último tag
git log $(git describe --tags --abbrev=0)..HEAD --oneline

# Contar tipos de cambios
git log $(git describe --tags --abbrev=0)..HEAD --oneline | grep -c "^.*feat:"    # Features
git log $(git describe --tags --abbrev=0)..HEAD --oneline | grep -c "^.*fix:"     # Fixes
git log $(git describe --tags --abbrev=0)..HEAD --oneline | grep -c "^.*feat!:"   # Breaking
```

**Decidir:**
- Solo fixes → PATCH (v1.0.1)
- Hay features → MINOR (v1.1.0)
- Hay breaking → MAJOR (v2.0.0)

### **Paso 2: Actualizar Versión en Código**

```bash
# Editar pyproject.toml
sed -i '' 's/version = "1.0.0"/version = "1.1.0"/' pyproject.toml

# Editar config.py
sed -i '' 's/api_version: str = "1.0.0"/api_version: str = "1.1.0"/' src/myproject.core/config.py

# Commit
git add pyproject.toml src/myproject.core/config.py
git commit -m "chore: bump version to 1.1.0"
```

### **Paso 3: Crear Tag y Push**

```bash
# Crear tag anotado
git tag -a v1.1.0 -m "Release v1.1.0

Features:
- Mobile API improvements
- Better error handling
- Performance optimizations"

# Push código y tag
git push origin main
git push origin v1.1.0
```

### **Paso 4: GitHub Crea Release Automáticamente**

```
✅ GitHub Actions detecta el tag
✅ Genera changelog automático
✅ Crea release en GitHub
✅ Visible en: /releases
```

---

## 🤖 **Automatización con Script**

### **Script Helper:**

```bash
# scripts/release.sh (puedo crearlo)

./scripts/release.sh patch   # v1.0.0 → v1.0.1
./scripts/release.sh minor   # v1.0.0 → v1.1.0
./scripts/release.sh major   # v1.0.0 → v2.0.0

# Hace:
# 1. Calcula nueva versión
# 2. Actualiza pyproject.toml y config.py
# 3. Commit del bump
# 4. Crea tag
# 5. Push
# 6. ¡GitHub crea release!
```

---

## 📊 **Ver Versiones**

### **Desde la API:**

```bash
curl https://myproject.pi.duckdns.org/api/v1/version

# Response:
{
  "version": "1.0.0",
  "commit": "1f7fac9",
  "branch": "main",
  "environment": "production",
  "build_time": "2025-10-19T07:15:30Z"
}
```

### **Desde Git:**

```bash
# Ver todos los tags
git tag

# Ver versión actual
git describe --tags

# Ver changelog de una versión
git show v1.0.0
```

### **Desde GitHub:**

```
https://github.com/luisfarfan/myproject.api/releases
```

---

## 📚 **Ejemplos Reales**

### **Ejemplo 1: Bug Fix Release**

```bash
# Fixes acumulados
git log v1.0.0..HEAD --oneline
# fix: corregir timezone en expenses
# fix: validar currency code

# Crear patch release
git tag v1.0.1 -m "Bug fixes"
git push origin v1.0.1

# Resultado: v1.0.0 → v1.0.1
```

### **Ejemplo 2: Feature Release**

```bash
# Features nuevas
git log v1.0.1..HEAD --oneline
# feat: add expense export to PDF
# feat: add category statistics
# fix: improve error messages

# Crear minor release
git tag v1.1.0 -m "New features and fixes"
git push origin v1.1.0

# Resultado: v1.0.1 → v1.1.0
```

### **Ejemplo 3: Breaking Change**

```bash
# Cambio incompatible
git log v1.1.0..HEAD --oneline
# feat!: change expense response schema
# feat: new authentication method

# Crear major release
git tag v2.0.0 -m "Breaking changes"
git push origin v2.0.0

# Resultado: v1.1.0 → v2.0.0
```

---

## 🎯 **Best Practices**

### **Frecuencia de Releases:**

```
MVP/Desarrollo:  Cada 5-10 features
Producción:      Cada 2-4 semanas
Hotfixes:        Inmediatamente
```

### **Naming:**

```
✅ v1.0.0  (con 'v' prefix)
✅ v1.2.3
❌ 1.0.0  (sin 'v')
❌ version-1.0.0
```

### **Changelog:**

```
✅ Actualizar CHANGELOG.md antes de release
✅ Incluir breaking changes
✅ Link a issues/PRs
```

---

## 🔄 **Rollback (Si Algo Sale Mal)**

```bash
# Volver a versión anterior
git checkout v1.0.0

# O hacer hotfix
git tag v1.0.2 -m "Hotfix: revert breaking change"
git push origin v1.0.2

# Deploy manual
./scripts/redeploy.sh
```

---

## ✅ **Checklist para Release**

- [ ] Todos los tests pasan
- [ ] Documentación actualizada
- [ ] CHANGELOG.md actualizado
- [ ] Versión bumpeada en pyproject.toml y config.py
- [ ] Tag creado con mensaje descriptivo
- [ ] Push de tag a GitHub
- [ ] Verificar release en GitHub
- [ ] Probar en https://myproject.pi.duckdns.org

---

**¿Quieres que cree el script `release.sh` para automatizar el bump de versión?** 🚀

