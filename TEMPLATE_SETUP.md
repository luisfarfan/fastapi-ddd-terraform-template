# 🚀 Setup de Nuevo Proyecto desde Template

Este proyecto fue creado desde el template FastAPI DDD + Terraform.

## 📋 Pasos de Setup

### 1. Reemplazar Nombres del Template

El proyecto aún tiene placeholders que necesitas reemplazar:

```bash
# Reemplazar {{PROJECT_NAME}} con tu nombre de proyecto
find . -type f ! -path "./.git/*" ! -path "./node_modules/*" ! -path "./htmlcov/*" \
  -exec sed -i '' 's/{{PROJECT_NAME}}/TuProyecto/g' {} +

# Reemplazar {{GITHUB_USER}}
find . -type f ! -path "./.git/*" \
  -exec sed -i '' 's/{{GITHUB_USER}}/tu-usuario/g' {} +
```

### 2. Configurar Variables de Entorno

```bash
cp .env.example .env
# Editar .env con tus valores
```

### 3. Configurar Terraform

```bash
cd terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars
# Editar terraform.tfvars con tus valores
```

### 4. Instalar Dependencias

```bash
poetry install
```

### 5. Configurar Base de Datos Local

```bash
make db-upgrade
make db-seed-categories  # Si aplica
```

### 6. Iniciar Desarrollo

```bash
make dev
```

## 🎯 Próximos Pasos

1. Personalizar modelos de dominio
2. Configurar tus use cases
3. Actualizar documentación
4. Configurar CI/CD
5. Desplegar en AWS

---

**¡Listo para desarrollar!** 🚀
