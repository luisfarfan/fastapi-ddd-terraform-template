# 🔄 Cómo Redesplegar Luppa

**Cada vez que hagas cambios en el código.**

---

## ⚡ **Método Rápido (Script Automático)**

### **1 Comando:**

```bash
./scripts/redeploy.sh
```

**Tiempo:** 1-2 minutos
**Qué hace:**
1. ✅ Sincroniza código al EC2
2. ✅ Rebuild de Docker image
3. ✅ Reinicia contenedor
4. ✅ Verifica que funcione

---

## 📝 **Flujo Completo (Desarrollo → Producción)**

### **Paso 1: Desarrollar Localmente**

```bash
# En tu Mac
cd /Users/lucho/projects/luppa

# Hacer cambios en el código
code src/myproject....

# Probar localmente
make dev

# Test en http://localhost:8000
```

### **Paso 2: Commit (Opcional)**

```bash
git add .
git commit -m "feat: nueva funcionalidad"
git push origin main
```

### **Paso 3: Redesplegar a AWS**

```bash
# Un solo comando
./scripts/redeploy.sh

# O manualmente:
# 1. Sync código
rsync -avz ... ubuntu@EC2:/opt/myproject.

# 2. Rebuild
ssh ubuntu@EC2 "cd /opt/myproject.&& sudo docker build -t myproject.latest ."

# 3. Restart
ssh ubuntu@EC2 "sudo docker restart myproject.api"
```

### **Paso 4: Verificar**

```bash
# Health check
curl https://myproject.pi.duckdns.org/api/v1/health

# Swagger UI
open https://myproject.pi.duckdns.org/docs
```

---

## 🤖 **Futuro: GitHub Actions (CI/CD Automático)**

### **Configuración (una sola vez - 30 min):**

```yaml
# .github/workflows/deploy.yml

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - Checkout code
      - Build Docker image
      - SSH to EC2
      - Deploy
```

### **Uso (después de configurar):**

```bash
# Solo hacer push
git push origin main

# GitHub Actions automáticamente:
# 1. Corre tests
# 2. Build image
# 3. Deploy a EC2
# 4. Reinicia API
# 5. Te notifica si falló

# ¡Sin hacer nada más!
```

**Ventajas:**
- ✅ 100% automático
- ✅ Tests antes de deploy
- ✅ Historial de deploys
- ✅ Rollback fácil

**Desventaja:**
- ⏱️ Configuración inicial (30 min)

---

## 🎯 **Comparación:**

| Método | Tiempo Deploy | Setup | Automático | Recomendado |
|--------|---------------|-------|------------|-------------|
| **Script manual** | 1-2 min | 0 min | ❌ | ✅ Para ahora |
| **GitHub Actions** | 3-5 min | 30 min | ✅ | ✅ Para después |

---

## 💡 **Mi Recomendación:**

### **AHORA (MVP):**

Usa el script `./scripts/redeploy.sh`:
- ✅ Rápido
- ✅ Simple
- ✅ Sin configuración adicional

```bash
# Hacer cambios
code src/...

# Redesplegar
./scripts/redeploy.sh

# ¡Listo en 2 minutos!
```

### **DESPUÉS (cuando tengas usuarios):**

Configurar GitHub Actions:
- ✅ Deploy automático al hacer push
- ✅ Tests antes de deploy
- ✅ Sin intervención manual

---

## 🚀 **Prueba el Script Ahora:**

```bash
# Hacer un pequeño cambio
echo "# Test" >> README.md

# Redesplegar
./scripts/redeploy.sh

# Debería tomar 1-2 minutos
```

---

**¿Quieres que te configure GitHub Actions ahora o prefieres usar el script manual por ahora?** 🤔
