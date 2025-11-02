#!/bin/bash

# 🎯 Script para convertir este proyecto en un template reutilizable
# Reemplaza nombres específicos por placeholders genéricos

set -e

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🎯 Convirtiendo proyecto en template...${NC}"
echo ""

# Solicitar nombre del proyecto template (por defecto)
PROJECT_NAME="${1:-myproject}"
PROJECT_NAME_LOWER=$(echo "$PROJECT_NAME" | tr '[:upper:]' '[:lower:]')
PROJECT_NAME_TITLE=$(echo "$PROJECT_NAME" | sed 's/\b\(.\)/\u\1/g')
PROJECT_NAME_UPPER=$(echo "$PROJECT_NAME" | tr '[:upper:]' '[:upper:]')

echo -e "${YELLOW}Reemplazando:${NC}"
echo "  'myproject. → '${PROJECT_NAME_LOWER}'"
echo "  'Luppa' → '${PROJECT_NAME_TITLE}'"
echo "  'LUPPA' → '${PROJECT_NAME_UPPER}'"
echo ""

# Confirmar
read -p "¿Continuar? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "Operación cancelada."
    exit 0
fi

# Función para reemplazar en archivos
replace_in_file() {
    local file="$1"
    local from="$2"
    local to="$3"

    if [ -f "$file" ]; then
        # macOS usa sed -i '', Linux usa sed -i
        if [[ "$OSTYPE" == "darwin"* ]]; then
            sed -i '' "s|${from}|${to}|g" "$file" 2>/dev/null || true
        else
            sed -i "s|${from}|${to}|g" "$file" 2>/dev/null || true
        fi
    fi
}

# Función para reemplazar en nombres de archivos/directorios
replace_in_path() {
    local path="$1"
    local from="$2"
    local to="$3"

    if [ -d "$path" ] || [ -f "$path" ]; then
        new_path=$(echo "$path" | sed "s|${from}|${to}|g")
        if [ "$path" != "$new_path" ]; then
            mv "$path" "$new_path" 2>/dev/null || true
        fi
    fi
}

# 1. Reemplazar en archivos de configuración
echo -e "${YELLOW}📝 Reemplazando en archivos de configuración...${NC}"

# pyproject.toml
replace_in_file "pyproject.toml" "myproject. "${PROJECT_NAME_LOWER}"
replace_in_file "pyproject.toml" "Personal Finance API with AI" "FastAPI DDD Project Template"
replace_in_file "pyproject.toml" "Your Name <you@example.com>" "{{AUTHOR_NAME}} <{{AUTHOR_EMAIL}}>"

# README.md
replace_in_file "README.md" "myproject. "${PROJECT_NAME_LOWER}"
replace_in_file "README.md" "Luppa" "${PROJECT_NAME_TITLE}"
replace_in_file "README.md" "LUPPA" "${PROJECT_NAME_UPPER}"
replace_in_file "README.md" "luisfarfan/myproject.api" "{{GITHUB_USER}}/{{PROJECT_NAME}}"
replace_in_file "README.md" "https://myproject.pi.duckdns.org" "{{API_BASE_URL}}"

# src/myproject.core/config.py
replace_in_file "src/myproject.core/config.py" "Luppa API" "${PROJECT_NAME_TITLE} API"
replace_in_file "src/myproject.core/config.py" "Personal Finance API" "FastAPI DDD Template"
replace_in_file "src/myproject.core/config.py" "myproject. "${PROJECT_NAME_LOWER}"

# docker-compose.yml
replace_in_file "docker-compose.yml" "myproject. "${PROJECT_NAME_LOWER}"

# Terraform
if [ -d "terraform" ]; then
    find terraform -type f -name "*.tf" -o -name "*.tfvars" | while read file; do
        replace_in_file "$file" "myproject. "${PROJECT_NAME_LOWER}"
    done
fi

# Alembic
replace_in_file "alembic.ini" "myproject. "${PROJECT_NAME_LOWER}"

# Makefile - mantener comandos pero actualizar referencias
replace_in_file "Makefile" "myproject. "${PROJECT_NAME_LOWER}"

# 2. Renombrar directorio src/luppa
echo -e "${YELLOW}📁 Renombrando directorio src/myproject...${NC}"
if [ -d "src/myproject. ]; then
    mv "src/myproject. "src/${PROJECT_NAME_LOWER}"
fi

# 3. Actualizar imports en archivos Python
echo -e "${YELLOW}🐍 Actualizando imports en archivos Python...${NC}"
find "src/${PROJECT_NAME_LOWER}" -type f -name "*.py" | while read file; do
    replace_in_file "$file" "from myproject" "from ${PROJECT_NAME_LOWER}"
    replace_in_file "$file" "import myproject" "import ${PROJECT_NAME_LOWER}"
done

# Actualizar en otros lugares
find . -type f \( -name "*.py" -o -name "*.md" -o -name "*.sh" \) ! -path "./.git/*" ! -path "./htmlcov/*" ! -path "./.pytest_cache/*" | while read file; do
    replace_in_file "$file" "from myproject" "from ${PROJECT_NAME_LOWER}"
    replace_in_file "$file" "import myproject" "import ${PROJECT_NAME_LOWER}"
    replace_in_file "$file" "myproject." "${PROJECT_NAME_LOWER}."
done

# 4. Limpiar datos sensibles
echo -e "${YELLOW}🧹 Limpiando datos sensibles...${NC}"

# Eliminar terraform state (si existe y no está en .gitignore)
if [ -f "terraform/environments/dev/terraform.tfstate" ]; then
    echo "  Eliminando terraform.tfstate..."
    rm -f terraform/environments/dev/terraform.tfstate*
fi

# Eliminar .env (debe estar en .gitignore pero por si acaso)
if [ -f ".env" ]; then
    echo "  ⚠️  Encontrado .env (no debería estar en repo)"
    # No eliminar, solo advertir
fi

# Limpiar migraciones específicas (dejar solo estructura base)
echo "  Limpiando migraciones específicas..."
if [ -d "alembic/versions" ]; then
    # Mantener solo un ejemplo si existe
    find alembic/versions -name "*.py" -type f ! -name "__init__.py" ! -name "*example*" -delete 2>/dev/null || true
fi

# 5. Crear archivo de instrucciones
echo -e "${YELLOW}📄 Creando TEMPLATE_SETUP.md...${NC}"
cat > TEMPLATE_SETUP.md << EOF
# 🚀 Setup de Nuevo Proyecto desde Template

Este proyecto fue creado desde el template FastAPI DDD + Terraform.

## 📋 Pasos de Setup

### 1. Reemplazar Nombres del Template

El proyecto aún tiene placeholders que necesitas reemplazar:

\`\`\`bash
# Reemplazar {{PROJECT_NAME}} con tu nombre de proyecto
find . -type f ! -path "./.git/*" ! -path "./node_modules/*" ! -path "./htmlcov/*" \\
  -exec sed -i '' 's/{{PROJECT_NAME}}/TuProyecto/g' {} +

# Reemplazar {{GITHUB_USER}}
find . -type f ! -path "./.git/*" \\
  -exec sed -i '' 's/{{GITHUB_USER}}/tu-usuario/g' {} +
\`\`\`

### 2. Configurar Variables de Entorno

\`\`\`bash
cp .env.example .env
# Editar .env con tus valores
\`\`\`

### 3. Configurar Terraform

\`\`\`bash
cd terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars
# Editar terraform.tfvars con tus valores
\`\`\`

### 4. Instalar Dependencias

\`\`\`bash
poetry install
\`\`\`

### 5. Configurar Base de Datos Local

\`\`\`bash
make db-upgrade
make db-seed-categories  # Si aplica
\`\`\`

### 6. Iniciar Desarrollo

\`\`\`bash
make dev
\`\`\`

## 🎯 Próximos Pasos

1. Personalizar modelos de dominio
2. Configurar tus use cases
3. Actualizar documentación
4. Configurar CI/CD
5. Desplegar en AWS

---

**¡Listo para desarrollar!** 🚀
EOF

# 6. Crear script de setup automático
echo -e "${YELLOW}📝 Creando scripts/setup_new_project.sh...${NC}"
cat > scripts/setup_new_project.sh << 'SETUP_EOF'
#!/bin/bash

# Script para setup automático de nuevo proyecto desde template

set -e

if [ -z "$1" ]; then
    echo "Usage: ./scripts/setup_new_project.sh PROJECT_NAME [project-slug]"
    echo "Example: ./scripts/setup_new_project.sh MiProyecto mi-proyecto"
    exit 1
fi

PROJECT_NAME="$1"
PROJECT_SLUG="${2:-$(echo "$PROJECT_NAME" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g')}"

echo "Setting up: $PROJECT_NAME ($PROJECT_SLUG)..."

# Reemplazar placeholders
find . -type f ! -path "./.git/*" ! -path "./node_modules/*" ! -path "./htmlcov/*" \
  ! -path "./.pytest_cache/*" ! -path "./.mypy_cache/*" \
  -exec sed -i '' "s/{{PROJECT_NAME}}/$PROJECT_NAME/g" {} +

find . -type f ! -path "./.git/*" \
  -exec sed -i '' "s/{{PROJECT_NAME_LOWER}}/$PROJECT_SLUG/g" {} +

echo "✅ Setup completado!"
echo "Siguiente paso: cp .env.example .env"
SETUP_EOF

chmod +x scripts/setup_new_project.sh

# 7. Actualizar .gitignore si es necesario
if ! grep -q "terraform.tfstate" .gitignore 2>/dev/null; then
    echo "" >> .gitignore
    echo "# Terraform" >> .gitignore
    echo "terraform.tfstate" >> .gitignore
    echo "terraform.tfstate.backup" >> .gitignore
fi

echo ""
echo -e "${GREEN}✅ Template creado exitosamente!${NC}"
echo ""
echo "Cambios realizados:"
echo "  ✅ Nombres reemplazados"
echo "  ✅ Imports actualizados"
echo "  ✅ Datos sensibles limpiados"
echo "  ✅ TEMPLATE_SETUP.md creado"
echo ""
echo -e "${YELLOW}⚠️  IMPORTANTE:${NC}"
echo "  1. Revisa los cambios: git diff"
echo "  2. Verifica que no hay datos sensibles: git status"
echo "  3. Commit en branch template: git commit -m 'feat: Create template version'"
echo ""
echo -e "${BLUE}Próximo paso:${NC}"
echo "  git add ."
echo "  git commit -m 'feat: Convert to reusable template'"
echo "  git push origin template"

