#!/bin/bash
# ============================================================
# Redeploy Rápido de Luppa a AWS
# ============================================================
# Usa este script cada vez que hagas cambios en el código

set -e

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

EC2_IP="54.157.235.159"
KEY_PATH="$HOME/.ssh/myproject.dev-key.pem"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Luppa Redeploy${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# ============================================================
# 1. SYNC CÓDIGO
# ============================================================
echo -e "${YELLOW}[1/4] Sincronizando código...${NC}"

rsync -avz --delete \
  --exclude='.venv' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='.pytest_cache' \
  --exclude='postgres_data' \
  --exclude='pgadmin_data' \
  --exclude='.git' \
  --exclude='.DS_Store' \
  --exclude='*.tfstate' \
  --exclude='.terraform' \
  --exclude='htmlcov' \
  --exclude='.env' \
  -e "ssh -i $KEY_PATH" \
  /Users/lucho/projects/myproject. \
  ubuntu@$EC2_IP:/opt/myproject. \
  | grep -E "(building|sending|total size)" || true

echo -e "${GREEN}✓ Código sincronizado${NC}"
echo ""

# ============================================================
# 2. REBUILD DOCKER IMAGE
# ============================================================
echo -e "${YELLOW}[2/4] Rebuilding Docker image...${NC}"

ssh -i "$KEY_PATH" ubuntu@$EC2_IP << 'EOF'
cd /opt/luppa
sudo docker build -t myproject.latest -q .
echo "✓ Image rebuilt"
EOF

echo ""

# ============================================================
# 3. REINICIAR CONTENEDOR
# ============================================================
echo -e "${YELLOW}[3/4] Reiniciando contenedor...${NC}"

ssh -i "$KEY_PATH" ubuntu@$EC2_IP << 'EOF'
# Stop y remove contenedor anterior
sudo docker stop myproject.api 2>/dev/null || true
sudo docker rm myproject.api 2>/dev/null || true

# Iniciar nuevo contenedor con código actualizado
sudo docker run -d \
  --name myproject.api \
  --restart always \
  -p 8000:8000 \
  --env-file /opt/myproject..env \
  --network host \
  --env PYTHONPATH=/app/src \
  myproject.latest

echo "✓ Contenedor reiniciado"
EOF

echo ""

# ============================================================
# 4. VERIFICAR
# ============================================================
echo -e "${YELLOW}[4/4] Verificando deployment...${NC}"

echo "Esperando que la API inicie (5 seg)..."
sleep 5

# Test health check
if curl -s https://myproject.pi.duckdns.org/api/v1/health | grep -q "healthy"; then
    echo -e "${GREEN}✅ API funcionando correctamente!${NC}"
else
    echo -e "${YELLOW}⚠️ API aún iniciando, ver logs:${NC}"
    echo "   ssh -i $KEY_PATH ubuntu@$EC2_IP 'sudo docker logs -f myproject.api'"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ Redeploy Completado${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "API: https://myproject.pi.duckdns.org"
echo "Docs: https://myproject.pi.duckdns.org/docs"
echo ""
echo "Comandos útiles:"
echo "  Ver logs:    ssh -i $KEY_PATH ubuntu@$EC2_IP 'sudo docker logs -f myproject.api'"
echo "  SSH:         ssh -i $KEY_PATH ubuntu@$EC2_IP"
echo ""

