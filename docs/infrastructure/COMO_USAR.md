# 🚀 Cómo Usar Terraform para Desplegar Luppa en AWS

**Guía paso a paso para crear tu infraestructura.**

---

## 📋 **ANTES DE EMPEZAR**

### **Pre-requisitos:**
- ✅ Cuenta de AWS creada
- ✅ AWS CLI instalado y configurado (`aws configure`)
- ✅ Terraform instalado (`terraform --version`)

---

## 🎯 **PASO A PASO**

### **Paso 1: Crear Key Pair en AWS** 🔑

```bash
# Opción más fácil: AWS Console
# 1. Ir a: https://console.aws.amazon.com/ec2/
# 2. Sidebar → Key Pairs
# 3. Create key pair
#    - Name: myproject.dev-key
#    - Type: RSA
#    - Format: .pem
# 4. Guardar en: ~/.ssh/myproject.dev-key.pem
# 5. Ejecutar: chmod 400 ~/.ssh/myproject.dev-key.pem
```

### **Paso 2: Configurar terraform.tfvars** 📝

```bash
# Editar archivo
cd terraform/environments/dev
nano terraform.tfvars
```

**Descomentar y configurar estas líneas:**
```hcl
ec2_key_name = "myproject.dev-key"
db_password = "TuPasswordSeguro123!"  # Cambiar por uno seguro
```

**Guardar:** Ctrl+O, Enter, Ctrl+X

### **Paso 3: Inicializar Terraform** ⚙️

```bash
terraform init
```

**Verás:**
```
✓ Initializing modules...
✓ Initializing provider plugins...
✓ Terraform has been successfully initialized!
```

### **Paso 4: Ver el Plan** 👀

```bash
terraform plan
```

**Verás:**
```
Plan: 20 to add, 0 to change, 0 to destroy.
```

**Revisar que todo se vea bien:**
- VPC: 10.0.0.0/16 ✓
- EC2: t2.micro ✓
- RDS: db.t3.micro ✓

### **Paso 5: Crear la Infraestructura** 🏗️

```bash
terraform apply
```

**Te preguntará:**
```
Do you want to perform these actions?
  Terraform will perform the actions described above.
  Only 'yes' will be accepted to approve.

Enter a value:
```

**Escribe:** `yes` y presiona Enter

**Tiempo:** 10-15 minutos (RDS tarda más)

### **Paso 6: Ver los Resultados** 📊

```bash
# Ver todos los outputs
terraform output

# Ver IP del EC2
terraform output ec2_public_ip

# Ver endpoint de RDS
terraform output db_endpoint

# Ver instrucciones de conexión
terraform output -raw how_to_connect
```

---

## 🔌 **CONECTARTE AL EC2**

```bash
# Obtener IP
IP=$(terraform output -raw ec2_public_ip)

# Conectar por SSH
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@$IP

# Ya estás dentro del EC2! 🎉
```

### **Verificar que el setup automático funcionó:**

```bash
# Ver logs del setup
tail -f /var/log/user-data.log

# Debería terminar con:
# ✅ EC2 setup completed successfully!

# Verificar Docker
docker --version

# Verificar Nginx
sudo systemctl status nginx

# Verificar Redis
redis-cli ping
# Debe retornar: PONG
```

---

## 🚀 **DESPLEGAR LUPPA**

### **Desde tu laptop:**

```bash
# 1. Obtener IP del EC2
IP=$(cd terraform/environments/dev && terraform output -raw ec2_public_ip)

# 2. Copiar el proyecto al EC2
scp -r -i ~/.ssh/myproject.dev-key.pem \
  /Users/lucho/projects/myproject.\
  ubuntu@$IP:/opt/

# 3. SSH al EC2
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@$IP
```

### **Dentro del EC2:**

```bash
# 1. Ir al directorio
cd /opt/luppa

# 2. Crear .env
cat > .env << 'EOF'
DATABASE_URL=postgresql://postgres:TU_PASSWORD@RDS_ENDPOINT/luppa
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=sk-xxx
SECRET_KEY=tu-secret-key-aqui
EOF

# 3. Build Docker image
docker build -t myproject.latest .

# 4. Ejecutar migraciones
docker run --rm \
  --env-file .env \
  myproject.latest \
  poetry run alembic upgrade head

# 5. Seed categorías
docker run --rm \
  --env-file .env \
  myproject.latest \
  poetry run python scripts/seed_global_categories.py

# 6. Seed monedas
docker run --rm \
  --env-file .env \
  myproject.latest \
  poetry run python scripts/seed_currencies.py

# 7. Iniciar API
docker run -d \
  --name myproject.api \
  --restart always \
  -p 8000:8000 \
  --env-file .env \
  myproject.latest
```

### **Verificar:**

```bash
# Logs de la API
docker logs -f myproject.api

# Testear API
curl http://localhost:8000/api/v1/health

# Desde tu laptop
curl http://$IP/api/v1/health
curl http://$IP/docs  # Swagger UI
```

---

## 🔄 **Comandos Útiles**

### **Terraform:**
```bash
# Ver estado actual
terraform show

# Ver solo outputs
terraform output

# Destruir todo (cuando quieras limpiar)
terraform destroy

# Actualizar un solo módulo
terraform apply -target=module.compute
```

### **Docker en EC2:**
```bash
# Ver contenedores
docker ps

# Logs
docker logs myproject.api

# Reiniciar
docker restart myproject.api

# Detener
docker stop myproject.api

# Eliminar
docker rm -f myproject.api

# Rebuild
docker build -t myproject.latest .
docker rm -f myproject.api
docker run -d --name myproject.api -p 8000:8000 --env-file .env myproject.latest
```

### **Base de Datos:**
```bash
# Conectar desde EC2
DB_ENDPOINT=$(cd terraform/environments/dev && terraform output -raw db_address)

docker run -it --rm postgres:16 psql \
  -h $DB_ENDPOINT \
  -U postgres \
  -d luppa
```

---

## 💰 **Costos**

### **Estimación mensual:**
```
Primeros 12 meses: ~$1-3/mes (Free Tier)
Después: ~$27/mes
```

### **Ver costos reales:**
- AWS Console → Billing Dashboard
- Ver por servicio (EC2, RDS, etc)

---

## 🆘 **Troubleshooting**

### **EC2 no responde:**
```bash
# 1. Verificar que esté running
aws ec2 describe-instances \
  --filters "Name=tag:Name,Values=myproject.dev-fastapi" \
  --query 'Reservations[*].Instances[*].[State.Name]'

# 2. Ver logs en CloudWatch
# AWS Console → CloudWatch → Log Groups
```

### **No puedo hacer SSH:**
```bash
# 1. Verificar permisos del key
ls -la ~/.ssh/myproject.dev-key.pem
# Debe ser: -r-------- (400)

# 2. Verificar Security Group
# AWS Console → EC2 → Security Groups
# Debe tener puerto 22 abierto
```

### **RDS no conecta desde EC2:**
```bash
# 1. Verificar Security Group de RDS
# Debe permitir puerto 5432 desde EC2 SG

# 2. Test de conectividad
nc -zv DB_ENDPOINT 5432
```

---

## 📚 **Documentación**

- **README.md** - Guía general de Terraform
- **CHECKLIST.md** - Pre-requisitos antes de apply
- **PROGRESO.md** - Estado actual de implementación
- **RESUMEN_FINAL.md** - Resumen ejecutivo
- **COMO_USAR.md** - Esta guía paso a paso

---

## 🎯 **Próximos Pasos Recomendados**

### **Después del primer deploy exitoso:**

1. **Configurar dominio:**
   - Registrar dominio (ej: myproject.app)
   - Route 53 → Create hosted zone
   - Apuntar dominio al EC2 public IP

2. **Configurar SSL (HTTPS):**
   - Instalar certbot en EC2
   - Obtener certificado Let's Encrypt (gratis)
   - Configurar Nginx para HTTPS

3. **Monitoreo:**
   - CloudWatch Alarms para CPU/Memoria
   - SNS para alertas por email
   - Logs centralizados

4. **CI/CD:**
   - GitHub Actions para deploy automático
   - Build Docker image → Push a ECR → Deploy a EC2

5. **Backups:**
   - Configurar snapshots de EC2
   - Verificar backups de RDS (ya configurado)

---

**¿Todo claro? ¡Estás listo para crear tu infra en AWS!** 🚀

Ejecuta:
```bash
cd terraform/environments/dev
terraform apply
```

