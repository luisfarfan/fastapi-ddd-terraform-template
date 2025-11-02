#!/bin/bash

# 🗑️ Script para Destruir Toda la Infraestructura de Luppa en AWS
# ⚠️ ADVERTENCIA: Esta acción es IRREVERSIBLE

set -e  # Salir si hay error

# Colores
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

echo -e "${RED}⚠️  ADVERTENCIA: Esta acción eliminará TODA la infraestructura de AWS${NC}"
echo -e "${YELLOW}Esto incluye:${NC}"
echo "  - Instancia EC2 (y todos sus datos)"
echo "  - Base de datos RDS (y TODOS los datos)"
echo "  - VPC, Subnets, Security Groups"
echo "  - Elastic IPs"
echo ""
echo -e "${RED}NO SE PUEDE RECUPERAR NADA después de ejecutar esto.${NC}"
echo ""

# Confirmación
read -p "¿Estás SEGURO que quieres continuar? (escribe 'yes' para confirmar): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Operación cancelada."
    exit 0
fi

# Ir al directorio de Terraform
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
TERRAFORM_DIR="$(dirname "$SCRIPT_DIR")/environments/dev"

if [ ! -d "$TERRAFORM_DIR" ]; then
    echo -e "${RED}Error: No se encontró el directorio de Terraform${NC}"
    exit 1
fi

cd "$TERRAFORM_DIR"

echo ""
echo -e "${YELLOW}📋 Paso 1: Verificando recursos actuales...${NC}"
terraform state list

echo ""
echo -e "${YELLOW}📋 Paso 2: Ejecutando plan de destrucción (dry-run)...${NC}"
terraform plan -destroy

echo ""
read -p "¿Continuar con la destrucción? (escribe 'yes' para confirmar): " confirm2

if [ "$confirm2" != "yes" ]; then
    echo "Operación cancelada."
    exit 0
fi

echo ""
echo -e "${RED}🗑️  Paso 3: Destruyendo infraestructura...${NC}"
echo -e "${YELLOW}Esto tomará aproximadamente 10-15 minutos...${NC}"
echo ""

terraform destroy -auto-approve

echo ""
echo -e "${GREEN}✅ Destrucción completada!${NC}"
echo ""

# Verificar
echo -e "${YELLOW}📋 Verificando que todo se eliminó...${NC}"
if terraform state list 2>&1 | grep -q "No state file"; then
    echo -e "${GREEN}✅ Estado vacío - Todo eliminado correctamente${NC}"
else
    RESOURCES=$(terraform state list 2>/dev/null | wc -l | tr -d ' ')
    if [ "$RESOURCES" -eq 0 ]; then
        echo -e "${GREEN}✅ Estado vacío - Todo eliminado correctamente${NC}"
    else
        echo -e "${YELLOW}⚠️  Aún hay $RESOURCES recursos en el estado${NC}"
        echo "Ejecuta: terraform state list"
    fi
fi

echo ""
echo -e "${GREEN}🎉 ¡Listo! Tu infraestructura ha sido completamente eliminada.${NC}"
echo ""
echo "Próximos pasos recomendados:"
echo "  1. Verifica en AWS Console que no hay recursos activos"
echo "  2. Revisa la facturación en 24-48 horas"
echo "  3. Limpia DuckDNS si ya no lo usarás"
echo ""

