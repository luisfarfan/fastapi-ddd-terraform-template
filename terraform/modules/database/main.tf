/**
 * Database Module
 *
 * Crea PostgreSQL en RDS:
 * - RDS Instance (db.t3.micro - Free Tier)
 * - DB Subnet Group (para subnets privadas)
 * - Parameter Group (configuración de PostgreSQL)
 */

# ============================================================
# DB SUBNET GROUP
# ============================================================
# Grupo de subnets donde RDS puede crear la base de datos
# IMPORTANTE: RDS Multi-AZ requiere mínimo 2 subnets en diferentes zonas
resource "aws_db_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-db-subnet-group"
  subnet_ids = var.private_subnet_ids

  tags = {
    Name = "${var.project_name}-${var.environment}-db-subnet-group"
  }
}

# ============================================================
# PARAMETER GROUP
# ============================================================
# Configuración personalizada para PostgreSQL
resource "aws_db_parameter_group" "postgres" {
  name   = "${var.project_name}-${var.environment}-postgres-params"
  family = "postgres16" # PostgreSQL 16

  # Habilitar extensión citext (para emails case-insensitive)
  # NOTA: Se activa con CREATE EXTENSION después

  # Optimizaciones básicas
  parameter {
    name  = "shared_preload_libraries"
    value = "pg_stat_statements"
  }

  parameter {
    name  = "log_statement"
    value = "all" # Log todas las queries (útil para dev)
  }

  parameter {
    name  = "log_min_duration_statement"
    value = "1000" # Log queries que toman más de 1s
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-postgres-params"
  }
}

# ============================================================
# RDS INSTANCE - PostgreSQL
# ============================================================
resource "aws_db_instance" "postgres" {
  # Identificación
  identifier = "${var.project_name}-${var.environment}-db"

  # Engine
  engine         = "postgres"
  engine_version = "16.6"             # PostgreSQL 16 (más reciente)
  instance_class = var.instance_class # db.t3.micro (Free Tier)

  # Storage
  allocated_storage     = 20  # GB (Free Tier: 20GB gratis)
  max_allocated_storage = 100 # Auto-scaling hasta 100GB
  storage_type          = "gp3"
  storage_encrypted     = true

  # Database
  db_name  = var.db_name
  username = var.db_username
  password = var.db_password # IMPORTANTE: Definir en terraform.tfvars
  port     = 5432

  # Networking
  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [var.rds_security_group_id]
  publicly_accessible    = false # Solo accesible desde VPC (más seguro)

  # Parameter Group
  parameter_group_name = aws_db_parameter_group.postgres.name

  # Backups
  backup_retention_period = 7             # Días de retención (7 días gratis)
  backup_window           = "03:00-04:00" # UTC (11pm-12am Lima)
  maintenance_window      = "sun:04:00-sun:05:00"

  # Snapshots
  skip_final_snapshot       = var.skip_final_snapshot # true para dev
  final_snapshot_identifier = "${var.project_name}-${var.environment}-final-snapshot-${formatdate("YYYY-MM-DD-hhmm", timestamp())}"

  # Availability
  multi_az = false # Single-AZ para dev (Multi-AZ duplica costo)

  # Monitoring
  enabled_cloudwatch_logs_exports = ["postgresql", "upgrade"]
  monitoring_interval             = 60 # Segundos (0 para deshabilitar)

  # Performance Insights (Free Tier: 7 días gratis)
  performance_insights_enabled          = true
  performance_insights_retention_period = 7

  # Deletion protection
  deletion_protection = var.deletion_protection # false para dev

  # Auto minor version upgrades
  auto_minor_version_upgrade = true

  tags = {
    Name = "${var.project_name}-${var.environment}-postgres"
  }

  lifecycle {
    ignore_changes = [
      password, # No recrear si cambia password
    ]
  }
}

