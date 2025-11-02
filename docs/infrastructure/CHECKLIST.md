# ✅ Checklist Antes de `terraform apply`

**IMPORTANTE:** Completa estos pasos antes de crear la infraestructura en AWS.

---

## 🔑 **PRE-REQUISITOS OBLIGATORIOS**

### **1. Crear Key Pair en AWS** 🔐

```bash
# Opción A: Desde AWS Console (Recomendado)
# 1. Ir a: https://console.aws.amazon.com/ec2/
# 2. Sidebar → Network & Security → Key Pairs
# 3. Click "Create key pair"
# 4. Name: myproject.dev-key
# 5. Key pair type: RSA
# 6. Private key format: .pem
# 7. Click "Create key pair"
# 8. Guardar archivo en ~/.ssh/myproject.dev-key.pem

# Opción B: Desde AWS CLI
aws ec2 create-key-pair \
  --key-name myproject.dev-key \
  --query 'KeyMaterial' \
  --output text > ~/.ssh/myproject.dev-key.pem

# Dar permisos correctos
chmod 400 ~/.ssh/myproject.dev-key.pem
```

**Verificar:**
```bash
ls -la ~/.ssh/myproject.dev-key.pem
# Debe mostrar: -r-------- (solo lectura para ti)
```

**Status:** [ ] Completado

---

### **2. Configurar terraform.tfvars** 📝

```bash
# Editar el archivo
nano terraform/environments/dev/terraform.tfvars
```

**Descomentar y configurar:**
```hcl
# Descomenta esta línea:
ec2_key_name = "myproject.dev-key"

# Descomenta y define un password SEGURO:
db_password = "TuPasswordSuperSeguro123!"
```

**IMPORTANTE:**
- ✅ Password mínimo 8 caracteres
- ✅ Incluir mayúsculas, minúsculas, números
- ✅ No usar caracteres especiales raros (/ @ " \)
- ✅ Este archivo NO se commitea (está en .gitignore)

**Status:** [ ] Completado

---

### **3. Verificar Credenciales AWS** 🔐

```bash
# Verificar que AWS CLI esté configurado
aws sts get-caller-identity
```

**Debe mostrar:**
```json
{
    "UserId": "AIDAXXXXXXXXXXXXXXXX",
    "Account": "123456789012",
    "Arn": "arn:aws:iam::123456789012:user/tu-usuario"
}
```

**Status:** [ ] Completado

---

## 🎯 **OPCIONAL (Recomendado)**

### **4. Restringir SSH a Tu IP** 🔒

```bash
# Obtener tu IP pública
curl ifconfig.me

# Ejemplo: 191.98.123.45
```

**Agregar a terraform.tfvars:**
```hcl
# Reemplaza 0.0.0.0/0 con tu IP
allowed_ssh_cidr = ["191.98.123.45/32"]
```

**Ventaja:** Solo TÚ puedes conectarte por SSH (más seguro)

**Status:** [ ] Completado (opcional)

---

### **5. Revisar Región y Costos** 💰

```bash
# Ver región actual
grep aws_region terraform.tfvars
# Debe mostrar: aws_region = "us-east-1"
```

**Regiones con Free Tier completo:**
- ✅ us-east-1 (N. Virginia) - Recomendado
- ✅ us-west-2 (Oregon)
- ✅ eu-west-1 (Irlanda)

**Status:** [ ] Verificado

---

## 🚀 **EJECUTAR TERRAFORM**

### **Una vez completado el checklist:**

```bash
# 1. Ir al directorio
cd terraform/environments/dev

# 2. Inicializar (si no lo hiciste)
terraform init

# 3. Ver el plan (qué va a crear)
terraform plan

# 4. Aplicar (CREAR RECURSOS EN AWS)
terraform apply

# Te pedirá confirmación:
# Do you want to perform these actions? (yes/no)
# Escribe: yes

# ⏱️ Tiempo estimado: 10-15 minutos
```

---

## 📊 **Recursos que Se Crearán**

```
Networking:        12 recursos
Security Groups:    3 recursos
EC2:                2 recursos (instancia + Elastic IP)
RDS:                3 recursos (instancia + subnet group + parameter group)
───────────────────────────────
TOTAL:             20 recursos

💰 Costo: $0-3/mes (Free Tier)
⏱️ Tiempo de creación: ~10-15 min
```

---

## 🆘 **Errores Comunes**

### **Error: "Invalid key pair name"**
```
✗ No creaste el key pair
✓ Crear en AWS Console o con AWS CLI (paso 1)
```

### **Error: "db_password is required"**
```
✗ No definiste password en terraform.tfvars
✓ Descomentar y poner password (paso 2)
```

### **Error: "AccessDenied"**
```
✗ Credenciales AWS no configuradas o sin permisos
✓ Ejecutar: aws configure
✓ Verificar permisos IAM
```

---

## 📝 **Después de `terraform apply`**

### **Ver información de conexión:**
```bash
# Ver todos los outputs
terraform output

# Ver IP del EC2
terraform output ec2_public_ip

# Ver instrucciones de conexión (SENSIBLE)
terraform output -raw how_to_connect
```

### **Conectar por SSH:**
```bash
# Obtener IP
IP=$(terraform output -raw ec2_public_ip)

# Conectar
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@$IP
```

### **Verificar que el setup funcionó:**
```bash
# Dentro del EC2
tail -f /var/log/user-data.log

# Verificar servicios
sudo systemctl status docker
sudo systemctl status nginx
sudo systemctl status redis-server
```

---

## 🔄 **Comandos Útiles**

```bash
# Ver estado actual
terraform show

# Ver plan sin aplicar
terraform plan

# Aplicar cambios
terraform apply

# Destruir todo (cuando quieras limpiar)
terraform destroy

# Formatear código
terraform fmt -recursive

# Ver outputs
terraform output

# Validar sintaxis
terraform validate
```

---

## ✅ **Checklist Final**

Antes de ejecutar `terraform apply`, verifica:

- [ ] ✅ AWS CLI configurado (`aws sts get-caller-identity`)
- [ ] ✅ Key pair creado en AWS (`myproject.dev-key`)
- [ ] ✅ Key pair descargado (`~/.ssh/myproject.dev-key.pem`)
- [ ] ✅ Permisos del key pair correctos (`chmod 400`)
- [ ] ✅ Password definido en `terraform.tfvars`
- [ ] ✅ Key name definido en `terraform.tfvars`
- [ ] ✅ `terraform init` ejecutado
- [ ] ✅ `terraform validate` sin errores
- [ ] ✅ `terraform plan` revisado

**Todo OK? → `terraform apply`** 🚀

---

**Fecha:** 19 de Octubre, 2025
**Versión:** 1.0.0

