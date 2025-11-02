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
