# ============================================================
# Dockerfile para Luppa FastAPI
# ============================================================
# Multi-stage build para optimizar tamaño de imagen

# ============================================================
# Stage 1: Builder
# ============================================================
FROM python:3.12-slim AS builder

WORKDIR /app

# Instalar Poetry
RUN pip install --no-cache-dir poetry==1.8.0

# Copiar archivos de dependencias
COPY pyproject.toml poetry.lock ./

# Configurar Poetry para no crear virtualenv
RUN poetry config virtualenvs.create false

# Instalar dependencias (solo production)
RUN poetry install --no-dev --no-interaction --no-ansi

# ============================================================
# Stage 2: Runtime
# ============================================================
FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias del sistema necesarias
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar dependencias instaladas desde builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copiar código de la aplicación
COPY pyproject.toml poetry.lock ./
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./
COPY scripts/ ./scripts/

# Crear usuario no-root para seguridad
RUN useradd -m -u 1000 luppa && \
    chown -R luppa:luppa /app

# Cambiar a usuario no-root
USER luppa

# Exponer puerto
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Comando de inicio
CMD ["uvicorn", "luppa.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

