# 🤖 Configurar GitHub Actions - Guía Paso a Paso

**Deploy automático cada vez que hagas `git push`**

---

## 📋 **Paso 1: Agregar Secrets a GitHub (5 minutos)**

### **Ir a tu repositorio:**

```
https://github.com/luisfarfan/myproject.api/settings/secrets/actions
```

O:
```
Tu Repo → Settings → Secrets and variables → Actions → New repository secret
```

---

### **Agregar 3 Secrets:**

#### **Secret 1: EC2_SSH_KEY** 🔑

**Name:** `EC2_SSH_KEY`

**Value:** Copiar el contenido COMPLETO de tu SSH key:

```bash
# En tu terminal Mac:
cat ~/.ssh/myproject.dev-key.pem

# Copiar TODO (incluyendo las líneas BEGIN y END)
# Algo como:
-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
... (muchas líneas)
...
-----END RSA PRIVATE KEY-----
```

**IMPORTANTE:**
- ✅ Incluir `-----BEGIN RSA PRIVATE KEY-----`
- ✅ Incluir `-----END RSA PRIVATE KEY-----`
- ✅ Todas las líneas intermedias
- ✅ Sin espacios extra

---

#### **Secret 2: EC2_IP** 🌐

**Name:** `EC2_IP`

**Value:**
```
54.157.235.159
```

---

#### **Secret 3: API_URL** 🔗

**Name:** `API_URL`

**Value:**
```
https://myproject.pi.duckdns.org
```

---

## ✅ **Verificar Secrets**

Después de agregar los 3, deberías ver:

```
Repository secrets (3)
├── EC2_SSH_KEY      Updated X minutes ago
├── EC2_IP           Updated X minutes ago
└── API_URL          Updated X minutes ago
```

---

## 🚀 **Paso 2: Hacer Push**

```bash
cd /Users/lucho/projects/luppa

# Agregar workflows
git add .github/workflows/

# Commit
git commit -m "ci: add GitHub Actions for automated deployment"

# Push (esto activará el workflow)
git push origin main
```

---

## 👀 **Paso 3: Ver el Deploy en Acción**

### **Ir a Actions:**

```
https://github.com/luisfarfan/myproject.api/actions
```

Verás:
```
Deploy to AWS EC2  ← Workflow corriendo
  ├─ Checkout code          ✓
  ├─ Setup SSH              ✓
  ├─ Sync code to EC2       ⏳ (en progreso)
  ├─ Build and restart API  ⏳
  ├─ Wait for API to start  ⏳
  ├─ Health check           ⏳
  └─ Notify success         ⏳
```

**Tiempo:** ~2-3 minutos

---

## 🎯 **Flujo de Trabajo Normal (Después de Configurar)**

### **Cada vez que desarrolles:**

```bash
# 1. Hacer cambios
code src/myproject.api/routes/...

# 2. Probar localmente
make dev
# Test en http://localhost:8000

# 3. Commit
git add .
git commit -m "feat: agregar nueva funcionalidad"

# 4. Push
git push origin main

# 5. ¡GitHub Actions hace TODO automáticamente!
#    - Tests (si hay)
#    - Deploy a EC2
#    - Restart API
#    - Health check
#    - Notificación de éxito/fallo

# 6. En 3 minutos: https://myproject.pi.duckdns.org actualizado ✅
```

---

## 📊 **Notificaciones**

### **Email Automático:**

GitHub te enviará email si:
- ❌ El deploy falla
- ✅ El deploy tiene éxito (configurable)

### **En el Repositorio:**

```
- Badge verde/rojo en README
- Historial de todos los deploys
- Logs completos de cada paso
```

---

## 🔄 **Deploy Manual (Sin Push)**

Si quieres hacer deploy SIN hacer push:

```
1. Ir a: https://github.com/luisfarfan/myproject.api/actions
2. Click: "Deploy to AWS EC2"
3. Click: "Run workflow"
4. Select branch: main
5. Click: "Run workflow"
```

---

## 🆘 **Troubleshooting**

### **Error: "Secret EC2_SSH_KEY not found"**

```
✗ No agregaste el secret
✓ Ir a Settings → Secrets → Agregar EC2_SSH_KEY
```

### **Error: "Permission denied (publickey)"**

```
✗ La SSH key en el secret está mal
✓ Verificar que copiaste TODO el contenido
✓ Incluir las líneas BEGIN y END
✓ Sin espacios extra al inicio/final
```

### **Error: "Health check failed"**

```
✗ La API no inició correctamente
✓ Ver logs en GitHub Actions
✓ SSH al EC2: sudo docker logs myproject.api
✓ Verificar .env en EC2
```

---

## 📝 **Archivos Creados:**

```
.github/workflows/
├── ci.yml       ← Tests automáticos
├── deploy.yml   ← Deploy automático
└── README.md    ← Esta guía
```

---

## ✅ **Checklist de Configuración:**

- [ ] Agregar Secret: EC2_SSH_KEY
- [ ] Agregar Secret: EC2_IP
- [ ] Agregar Secret: API_URL
- [ ] Hacer push de workflows
- [ ] Ver workflow corriendo en Actions
- [ ] Verificar que la API se actualizó

---

## 🎉 **Después de Configurar:**

```bash
# Tu flujo será:
git add .
git commit -m "feat: ..."
git push

# GitHub Actions:
# ✅ Tests
# ✅ Deploy
# ✅ Health check
# ✅ Notificación

# En 3 minutos: producción actualizada
```

---

**¡CI/CD Profesional Listo!** 🚀

