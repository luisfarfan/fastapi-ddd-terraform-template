#!/bin/bash
# ============================================================
# Deploy Luppa to EC2
# ============================================================
# Este script automatiza el deploy de Luppa al EC2 en AWS

set -e

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# ============================================================
# CONFIGURACIÓN
# ============================================================
cd "$(dirname "$0")/../environments/dev"

EC2_IP=$(terraform output -raw ec2_public_ip)
KEY_PATH="$HOME/.ssh/myproject.dev-key.pem"
DB_ENDPOINT=$(terraform output -raw db_address)
DB_PASSWORD="LuppaDevSecure2025!"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deploying Luppa to AWS EC2${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "EC2 IP: $EC2_IP"
echo "DB Endpoint: $DB_ENDPOINT"
echo ""

# ============================================================
# 1. VERIFICAR QUE EL SETUP TERMINÓ
# ============================================================
echo -e "${YELLOW}[1/8] Verificando que el EC2 esté listo...${NC}"

ssh -i "$KEY_PATH" ubuntu@"$EC2_IP" \
  "tail -1 /var/log/user-data.log | grep -q 'setup completed' && echo '✅ EC2 setup completado' || echo '⚠️ EC2 aún configurándose (espera 5-10 min)'"

echo ""

# ============================================================
# 2. COPIAR PROYECTO AL EC2
# ============================================================
echo -e "${YELLOW}[2/8] Copiando proyecto al EC2...${NC}"

cd /Users/lucho/projects/luppa

rsync -avz --exclude-from='.dockerignore' \
  -e "ssh -i $KEY_PATH" \
  . ubuntu@"$EC2_IP":/opt/myproject.

echo -e "${GREEN}✓ Proyecto copiado${NC}"
echo ""

# ============================================================
# 3. BUILD DOCKER IMAGE
# ============================================================
echo -e "${YELLOW}[3/8] Building Docker image en EC2...${NC}"

ssh -i "$KEY_PATH" ubuntu@"$EC2_IP" << 'EOF'
cd /opt/luppa
sudo docker build -t myproject.latest .
echo "✅ Docker image built"
EOF

echo ""

# ============================================================
# 4. CREAR .ENV
# ============================================================
echo -e "${YELLOW}[4/8] Configurando variables de entorno...${NC}"

echo -e "${RED}⚠️  IMPORTANTE: Necesitas tu OpenAI API Key${NC}"
echo -e "${YELLOW}Por favor ingresa tu OpenAI API Key:${NC}"
read -p "API Key (sk-proj-...): " OPENAI_KEY

ssh -i "$KEY_PATH" ubuntu@"$EC2_IP" bash << EOF
cd /opt/luppa
cat > .env << 'ENVFILE'
# Database
DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@${DB_ENDPOINT}:5432/luppa

# Redis
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_TTL=3600

# OpenAI
OPENAI_API_KEY=${OPENAI_KEY}
OPENAI_MODEL=gpt-4o-mini
WHISPER_MODEL=whisper-1

# Security
SECRET_KEY=$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API
DEBUG=False
HOST=0.0.0.0
PORT=8000
RELOAD=False

# CORS
CORS_ORIGINS=["*"]
ENVFILE

echo "✅ .env creado"
EOF

echo ""

# ============================================================
# 5. HABILITAR EXTENSIÓN CITEXT
# ============================================================
echo -e "${YELLOW}[5/8] Habilitando extensión citext en PostgreSQL...${NC}"

ssh -i "$KEY_PATH" ubuntu@"$EC2_IP" << EOF
cd /opt/luppa
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  sh -c "PGPASSWORD=${DB_PASSWORD} psql -h ${DB_ENDPOINT} -U postgres -d myproject.-c 'CREATE EXTENSION IF NOT EXISTS citext;'" || echo "Extensión ya existe o error (no crítico)"
EOF

echo ""

# ============================================================
# 6. APLICAR MIGRACIONES
# ============================================================
echo -e "${YELLOW}[6/8] Aplicando migraciones de Alembic...${NC}"

ssh -i "$KEY_PATH" ubuntu@"$EC2_IP" << 'EOF'
cd /opt/luppa
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  poetry run alembic upgrade head

echo "✅ Migraciones aplicadas"
EOF

echo ""

# ============================================================
# 7. SEED DE DATOS
# ============================================================
echo -e "${YELLOW}[7/8] Seeding categorías y monedas...${NC}"

ssh -i "$KEY_PATH" ubuntu@"$EC2_IP" << 'EOF'
cd /opt/luppa

# Seed categorías
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  poetry run python scripts/seed_global_categories.py

# Seed monedas
sudo docker run --rm \
  --env-file .env \
  --network host \
  myproject.latest \
  poetry run python scripts/seed_currencies.py

echo "✅ Seeds completados"
EOF

echo ""

# ============================================================
# 8. INICIAR API
# ============================================================
echo -e "${YELLOW}[8/8] Iniciando Luppa API...${NC}"

ssh -i "$KEY_PATH" ubuntu@"$EC2_IP" << 'EOF'
cd /opt/luppa

# Detener contenedor anterior si existe
sudo docker rm -f myproject.api 2>/dev/null || true

# Iniciar nueva instancia
sudo docker run -d \
  --name myproject.api \
  --restart always \
  -p 8000:8000 \
  --env-file .env \
  myproject.latest

# Esperar 5 segundos
sleep 5

# Ver logs
sudo docker logs myproject.api | tail -20

echo ""
echo "✅ API iniciada"
EOF

echo ""

# ============================================================
# VERIFICACIÓN FINAL
# ============================================================
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Completado!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "API URL: http://$EC2_IP"
echo "Swagger UI: http://$EC2_IP/docs"
echo ""
echo -e "${YELLOW}Verificando...${NC}"
sleep 5

# Test health check
if curl -s "http://$EC2_IP/api/v1/health" | grep -q "ok"; then
    echo -e "${GREEN}✅ API respondiendo correctamente!${NC}"
else
    echo -e "${RED}⚠️ API aún no responde (puede tardar 1-2 min en iniciar)${NC}"
    echo "Ver logs: ssh -i $KEY_PATH ubuntu@$EC2_IP 'sudo docker logs -f myproject.api'"
fi

echo ""
echo -e "${GREEN}Comandos útiles:${NC}"
echo "  Ver logs:    ssh -i $KEY_PATH ubuntu@$EC2_IP 'sudo docker logs -f myproject.api'"
echo "  Reiniciar:   ssh -i $KEY_PATH ubuntu@$EC2_IP 'sudo docker restart myproject.api'"
echo "  SSH:         ssh -i $KEY_PATH ubuntu@$EC2_IP"
echo ""

