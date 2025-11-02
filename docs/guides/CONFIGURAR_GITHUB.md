# 🔑 Configuración de GitHub - Cuenta Personal

**Para:** Múltiples cuentas de GitHub sin conflictos

---

## ✅ **Lo que Se Configuró:**

### **1. SSH Key Personal:**
```
Ubicación:  ~/.ssh/github_personal
Tipo:       ed25519 (más seguro que RSA)
Email:      lucho.farfan9@gmail.com
```

### **2. SSH Config:**
```
Host github.com-personal
    HostName github.com
    User git
    IdentityFile ~/.ssh/github_personal
    IdentitiesOnly yes
```

**¿Qué hace?**
- Crea un alias `github.com-personal`
- Usa tu SSH key personal automáticamente
- NO afecta tus cuentas de trabajo

### **3. Git Config Local (solo para myproject.:**
```
user.name:   Lucho Farfan
user.email:  lucho.farfan9@gmail.com
```

**¿Qué hace?**
- Estos datos se usan SOLO en el proyecto luppa
- Tus otros proyectos (trabajo) NO se afectan
- Los commits llevarán tu email personal

---

## 🚀 **Cómo Usar:**

### **Paso 1: Agregar SSH Key a GitHub**

1. Ir a: https://github.com/settings/keys
2. Click "New SSH key"
3. Pegar esta clave pública:
```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIIJaU7Upa8tNUCnslh1qO4aimj0LOCLjqwgi7vUglKcW lucho.farfan9@gmail.com
```

### **Paso 2: Probar Conexión**

```bash
ssh -T git@github.com-personal
# Debería decir: Hi TU_USUARIO! You've successfully authenticated...
```

### **Paso 3: Crear Repositorio en GitHub**

1. Ir a: https://github.com/new
2. Repository name: `myproject.
3. Description: "Backend API for Luppa - Personal Finance App"
4. Private o Public (tú decides)
5. **NO** marcar "Initialize with README" (ya lo tienes)
6. Click "Create repository"

### **Paso 4: Conectar Local con GitHub**

```bash
cd /Users/lucho/projects/luppa

# Agregar remote usando el alias especial
git remote add origin git@github.com-personal:TU_USUARIO/myproject.git

# Verificar
git remote -v
```

### **Paso 5: Hacer Push**

```bash
# Primera vez
git push -u origin main

# Siguientes veces
git push
```

---

## 🎯 **Flujo Completo:**

### **Para Luppa (Cuenta Personal):**

```bash
cd /Users/lucho/projects/luppa

# Git automáticamente usa:
# - SSH key: ~/.ssh/github_personal
# - Email: lucho.farfan9@gmail.com
# - Remote: git@github.com-personal:...

git add .
git commit -m "feat: initial commit"
git push
```

### **Para Proyectos de Trabajo:**

```bash
cd /ruta/proyecto-trabajo

# Git usa:
# - SSH key: ~/.ssh/id_rsa (o la que tengas)
# - Email: tu-email-trabajo@company.com
# - Remote: git@github.com:company/proyecto

git add .
git commit -m "..."
git push

# ✅ NO se afecta, sigue usando tu cuenta de trabajo
```

---

## 🔄 **Ventajas de Esta Configuración:**

```
✅ Cuentas separadas (personal vs trabajo)
✅ SSH keys diferentes
✅ Emails diferentes por proyecto
✅ NO hay conflictos
✅ Cambio automático según el directorio
✅ No necesitas cambiar nada manualmente
```

---

## 🆘 **Troubleshooting:**

### **Error: "Permission denied (publickey)"**

```bash
# Verificar que la key esté en el ssh-agent
ssh-add -l | grep github_personal

# Si no está, agregarla
ssh-add ~/.ssh/github_personal
```

### **Error: "Could not resolve hostname github.com-personal"**

```bash
# Verificar SSH config
cat ~/.ssh/config | grep -A5 "github.com-personal"
```

### **Commits con email incorrecto:**

```bash
# Verificar config local del proyecto
cd /Users/lucho/projects/luppa
git config --local user.email

# Debería mostrar: lucho.farfan9@gmail.com
```

---

## 📚 **Comandos de Referencia:**

### **Ver configuración:**

```bash
# Global (trabajo)
git config --global user.email

# Local (myproject.
cd /Users/lucho/projects/luppa
git config --local user.email

# Ver todas las configs
git config --list --show-origin
```

### **SSH Keys disponibles:**

```bash
ls -la ~/.ssh/ | grep github
# Debería mostrar:
# github_personal (tu cuenta personal)
# github_personal.pub
# (y quizás otros para trabajo)
```

---

**Siguiente paso:**

1. Agregar la SSH key a GitHub (link arriba)
2. Crear repositorio en GitHub
3. Decirme tu usuario de GitHub
4. Te ayudo a hacer el push

**¿Ya agregaste la SSH key a GitHub?** 🔑

