# 🎉 Infraestructura AWS Creada - Luppa

**Fecha:** 19 de Octubre, 2025
**Status:** ✅ DESPLEGADO EN AWS

---

## 📊 **Información de la Infraestructura**

### **EC2 - FastAPI Server**
```
IP Pública:      54.157.235.159
IP Privada:      10.0.1.153
Instance ID:     i-0297753c0aa4cde59
Tipo:            t2.micro (1 vCPU, 1GB RAM)
Sistema:         Ubuntu 22.04 LTS
Región:          us-east-1a (N. Virginia)
```

### **RDS - PostgreSQL**
```
Endpoint:        myproject.dev-db.cmj0icaca1yc.us-east-1.rds.amazonaws.com:5432
Database:        luppa
Usuario:         postgres
Password:        LuppaDevSecure2025!
Engine:          PostgreSQL 16.6
Tipo:            db.t3.micro (2 vCPU, 1GB RAM)
Storage:         20GB gp3 (auto-scale hasta 100GB)
Backups:         7 días
Performance:     Insights habilitado
```

### **Networking**
```
VPC ID:          vpc-0634c609d5c85bda8
CIDR:            10.0.0.0/16
Subnets Públicas:
  - subnet-0a50dd0c7d327e11e (10.0.1.0/24 - us-east-1a)
  - subnet-0d9d8c4e028cfeb52 (10.0.2.0/24 - us-east-1b)

Subnets Privadas:
  - subnet-020326b2908230621 (10.0.11.0/24 - us-east-1a)
  - subnet-06b4b94fc7de1bf60 (10.0.12.0/24 - us-east-1b)
```

### **Security Groups**
```
EC2 SG:   sg-0cce80b7db578341f
  - Ingress: 80 (HTTP), 443 (HTTPS), 22 (SSH)
  - Egress: All

RDS SG:   sg-0d03936d5ac85fbec
  - Ingress: 5432 (PostgreSQL) solo desde EC2
  - Egress: All

Redis SG: sg-00fc9b7ed464ce9a0
  - Ingress: 6379 solo desde EC2
  - Egress: All
```

---

## 🔌 **Cómo Conectarte**

### **1. SSH al EC2:**
```bash
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159
```

### **2. Ver el progreso del setup automático:**
```bash
# Dentro del EC2
tail -f /var/log/user-data.log

# Debería terminar con:
# ✅ EC2 setup completed successfully!
```

### **3. Verificar servicios:**
```bash
# Docker
docker --version
sudo systemctl status docker

# Nginx
sudo systemctl status nginx
curl localhost:80  # Debería responder

# Redis
redis-cli ping  # Debería retornar: PONG
```

---

## 🚀 **Desplegar Luppa en AWS**

### **Paso 1: Copiar el proyecto al EC2**
```bash
# Desde tu laptop
cd /Users/lucho/projects/luppa

# Copiar todo el proyecto
scp -r -i ~/.ssh/myproject.dev-key.pem . ubuntu@54.157.235.159:/opt/myproject.
```

### **Paso 2: Crear Dockerfile** (si no existe)
```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Copiar archivos
COPY pyproject.toml poetry.lock ./
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./
COPY scripts/ ./scripts/

# Instalar dependencias
RUN pip install poetry && \
    poetry config virtualenvs.create false && \
    poetry install --no-dev --no-interaction --no-ansi

# Exponer puerto
EXPOSE 8000

# Comando de inicio
CMD ["uvicorn", "myproject.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### **Paso 3: SSH y Build**
```bash
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159

# Dentro del EC2
cd /opt/luppa

# Build image
sudo docker build -t myproject.latest .
```

### **Paso 4: Crear .env**
```bash
cat > /opt/myproject..env << 'EOF'
# Database
DATABASE_URL=postgresql://postgres:LuppaDevSecure2025!@myproject.dev-db.cmj0icaca1yc.us-east-1.rds.amazonaws.com:5432/luppa

# Redis (local)
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_TTL=3600

# OpenAI
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4o-mini

# Security
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API
DEBUG=False
HOST=0.0.0.0
PORT=8000
EOF
```

### **Paso 5: Ejecutar Migraciones**
```bash
# Habilitar extensión citext
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  sh -c "apt-get update && apt-get install -y postgresql-client && psql postgresql://postgres:LuppaDevSecure2025!@myproject.dev-db.cmj0icaca1yc.us-east-1.rds.amazonaws.com:5432/myproject.-c 'CREATE EXTENSION IF NOT EXISTS citext;'"

# Aplicar migraciones
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  poetry run alembic upgrade head
```

### **Paso 6: Seed de Datos**
```bash
# Categorías globales
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  poetry run python scripts/seed_global_categories.py

# Monedas
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  poetry run python scripts/seed_currencies.py
```

### **Paso 7: Iniciar API**
```bash
sudo docker run -d \
  --name myproject.api \
  --restart always \
  -p 8000:8000 \
  --env-file .env \
  myproject.latest

# Ver logs
sudo docker logs -f myproject.api
```

### **Paso 8: Verificar**
```bash
# Desde el EC2
curl http://localhost:8000/api/v1/health

# Desde tu laptop
curl http://54.157.235.159/api/v1/health
curl http://54.157.235.159/docs
```

---

## 💰 **Costos Actuales**

```
EC2 t2.micro:     $0/mes (Free Tier - 750 hrs/mes)
RDS db.t3.micro:  $0/mes (Free Tier - 750 hrs/mes)
EBS 20GB:         $0/mes (30GB gratis)
Elastic IP:       $0/mes (asociado a instancia)
VPC/Subnets:      $0/mes (gratis)
Data Transfer:    ~$1-2/mes (15GB gratis, después $0.09/GB)
──────────────────────────────────────────────────
TOTAL:            ~$1-3/mes

Válido por: 12 meses
Después:    ~$27/mes
```

---

## 🔐 **Credenciales**

### **SSH:**
```
Key pair:  myproject.dev-key
Ubicación: ~/.ssh/myproject.dev-key.pem
Comando:   ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159
```

### **PostgreSQL:**
```
Host:      myproject.dev-db.cmj0icaca1yc.us-east-1.rds.amazonaws.com
Port:      5432
Database:  luppa
Username:  postgres
Password:  LuppaDevSecure2025!
```

**Connection String:**
```
postgresql://postgres:LuppaDevSecure2025!@myproject.dev-db.cmj0icaca1yc.us-east-1.rds.amazonaws.com:5432/luppa
```

---

## 🎯 **URLs de Acceso**

### **API:**
```
Health Check:  http://54.157.235.159/api/v1/health
Swagger UI:    http://54.157.235.159/docs
ReDoc:         http://54.157.235.159/redoc
```

### **AWS Console:**
```
EC2:  https://console.aws.amazon.com/ec2/v2/home?region=us-east-1#Instances:instanceId=i-0297753c0aa4cde59
RDS:  https://console.aws.amazon.com/rds/home?region=us-east-1#database:id=myproject.dev-db
VPC:  https://console.aws.amazon.com/vpc/home?region=us-east-1#vpcs:VpcId=vpc-0634c609d5c85bda8
```

---

## 📝 **Comandos Útiles**

### **Ver outputs:**
```bash
cd terraform/environments/dev
terraform output
terraform output ec2_public_ip
terraform output db_endpoint
```

### **Actualizar infraestructura:**
```bash
# Editar archivos .tf
terraform plan
terraform apply
```

### **Destruir todo (cuando termines):**
```bash
terraform destroy
# Confirmará antes de destruir
```

---

## 🆘 **Troubleshooting**

### **EC2 aún no responde:**
```bash
# El user_data tarda 5-10 min en ejecutarse
# Conectar y ver logs:
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159
tail -f /var/log/user-data.log
```

### **No puedo hacer SSH:**
```bash
# Verificar permisos del key
ls -la ~/.ssh/myproject.dev-key.pem
# Debe ser: -r-------- (400)

chmod 400 ~/.ssh/myproject.dev-key.pem
```

### **RDS no conecta:**
```bash
# Debe estar en "available"
aws rds describe-db-instances \
  --db-instance-identifier myproject.dev-db \
  --query 'DBInstances[0].DBInstanceStatus'
```

---

## 📊 **Estado de Recursos**

```bash
# EC2
aws ec2 describe-instances \
  --instance-ids i-0297753c0aa4cde59 \
  --query 'Reservations[0].Instances[0].State.Name'

# RDS
aws rds describe-db-instances \
  --db-instance-identifier myproject.dev-db \
  --query 'DBInstances[0].DBInstanceStatus'
```

---

**Próximo paso:** Conectarte por SSH y desplegar Luppa! 🚀

Ejecuta:
```bash
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159
```

