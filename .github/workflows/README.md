# 🤖 GitHub Actions Workflows

Automatización de CI/CD para Luppa.

---

## 📋 **Workflows Disponibles**

### **1. CI (Tests y Linting)**
- **Archivo:** `ci.yml`
- **Trigger:** Push o Pull Request a `main`/`develop`
- **Qué hace:**
  - Corre tests con pytest
  - Linting con ruff
  - Type checking con mypy
  - Coverage report
- **Tiempo:** ~2-3 minutos

### **2. Deploy a AWS**
- **Archivo:** `deploy.yml`
- **Trigger:** Push a `main` (automático)
- **Qué hace:**
  1. Sync código al EC2
  2. Build Docker image
  3. Restart contenedor
  4. Health check
- **Tiempo:** ~2-3 minutos

---

## 🔑 **Configurar Secrets en GitHub**

### **Paso 1: Ir a Configuración**

```
Tu Repo → Settings → Secrets and variables → Actions → New repository secret
```

### **Paso 2: Agregar estos 3 Secrets**

#### **Secret 1: EC2_SSH_KEY**
```
Name:  EC2_SSH_KEY
Value: [Contenido de ~/.ssh/myproject.dev-key.pem]

# Para obtener el contenido:
cat ~/.ssh/myproject.dev-key.pem
# Copiar TODO (desde -----BEGIN hasta -----END)
```

#### **Secret 2: EC2_IP**
```
Name:  EC2_IP
Value: 54.157.235.159
```

#### **Secret 3: API_URL**
```
Name:  API_URL
Value: https://myproject.pi.duckdns.org
```

---

## 🚀 **Cómo Usar**

### **Deploy Automático:**

```bash
# 1. Hacer cambios
code src/myproject....

# 2. Commit y push
git add .
git commit -m "feat: nueva funcionalidad"
git push origin main

# 3. ¡GitHub Actions se encarga del resto!
# - Ve a: https://github.com/TU_USUARIO/myproject.api/actions
# - Verás el workflow corriendo
# - Tarda ~3 minutos
# - ✅ Deploy automático
```

### **Deploy Manual (desde GitHub):**

```
1. Ir a: Actions tab
2. Seleccionar "Deploy to AWS EC2"
3. Click "Run workflow"
4. Select branch: main
5. Run workflow
```

---

## 📊 **Logs y Monitoring**

### **Ver Progreso del Deploy:**

```
GitHub → Actions → Click en el workflow
  → Ver cada paso en tiempo real
  → Ver logs detallados
  → Ver si pasó o falló
```

### **Notificaciones:**

```
- Email automático si el deploy falla
- Badge en README (opcional)
- Slack/Discord integration (opcional)
```

---

## 🆘 **Troubleshooting**

### **Error: "Permission denied (publickey)"**

```
✗ Secret EC2_SSH_KEY mal configurado
✓ Verificar que copiaste TODO el contenido del .pem
✓ Incluir: -----BEGIN RSA PRIVATE KEY-----
✓ Incluir: -----END RSA PRIVATE KEY-----
```

### **Error: "Health check failed"**

```
✗ API no inició correctamente
✓ Ver logs en el workflow de GitHub
✓ SSH al EC2: sudo docker logs myproject.api
```

### **Error: "Host key verification failed"**

```
✗ Known hosts issue
✓ El workflow usa StrictHostKeyChecking=no (ya configurado)
```

---

## 🎯 **Ventajas de GitHub Actions**

### **vs Script Manual:**

| Característica | Script Manual | GitHub Actions |
|----------------|---------------|----------------|
| **Tiempo** | 1-2 min | 2-3 min |
| **Automático** | ❌ | ✅ |
| **Tests antes** | ❌ | ✅ |
| **Historial** | ❌ | ✅ |
| **Rollback** | Manual | Fácil |
| **Notificaciones** | ❌ | ✅ |
| **Team-friendly** | ❌ | ✅ |

---

## 📝 **Próximos Pasos:**

### **1. Configurar Secrets (5 min):**
```
GitHub → Settings → Secrets → Add:
  - EC2_SSH_KEY
  - EC2_IP
  - API_URL
```

### **2. Hacer Push:**
```bash
git add .github/
git commit -m "ci: add GitHub Actions workflows"
git push origin main
```

### **3. Ver el Deploy:**
```
GitHub → Actions → Ver workflow corriendo
```

---

**¿Listo para configurar los secrets en GitHub?** 🔑

Te guío paso a paso.

