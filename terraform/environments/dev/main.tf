/**
 * Luppa Infrastructure - Development Environment
 *
 * Este archivo define la infraestructura básica de AWS para el ambiente de desarrollo.
 * Usamos el Free Tier de AWS para minimizar costos.
 */

# ============================================================
# TERRAFORM CONFIGURATION
# ============================================================
# Versión mínima de Terraform y providers requeridos
terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0" # Usa la versión 5.x más reciente
    }
  }

  # NOTA: El backend S3 lo configuramos en el Paso 2
  # Por ahora Terraform guarda el estado local (terraform.tfstate)
}

# ============================================================
# AWS PROVIDER
# ============================================================
# Configura la conexión a AWS
provider "aws" {
  region = var.aws_region

  # Tags por defecto para TODOS los recursos
  # Útil para identificar y organizar
  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
      Owner       = "Luppa Team"
    }
  }
}

# ============================================================
# DATA SOURCES
# ============================================================
# Obtener información de AWS sin crearla (consultas)

# Zonas de disponibilidad disponibles en la región
data "aws_availability_zones" "available" {
  state = "available"
}

# ============================================================
# NETWORKING MODULE
# ============================================================
# Crea VPC, Subnets, Internet Gateway, Route Tables
module "networking" {
  source = "../../modules/networking"

  project_name = var.project_name
  environment  = var.environment
  vpc_cidr     = var.vpc_cidr
}

# ============================================================
# SECURITY MODULE
# ============================================================
# Crea Security Groups (firewall) para EC2, RDS y Redis
module "security" {
  source = "../../modules/security"

  project_name = var.project_name
  environment  = var.environment
  vpc_id       = module.networking.vpc_id
}

# ============================================================
# COMPUTE MODULE
# ============================================================
# Crea EC2 para FastAPI + Elastic IP
module "compute" {
  source = "../../modules/compute"

  project_name          = var.project_name
  environment           = var.environment
  instance_type         = var.ec2_instance_type
  key_name              = var.ec2_key_name
  public_subnet_ids     = module.networking.public_subnet_ids
  ec2_security_group_id = module.security.ec2_security_group_id
}

# ============================================================
# DATABASE MODULE
# ============================================================
# Crea RDS PostgreSQL
module "database" {
  source = "../../modules/database"

  project_name          = var.project_name
  environment           = var.environment
  instance_class        = var.db_instance_class
  db_name               = var.db_name
  db_username           = var.db_username
  db_password           = var.db_password
  private_subnet_ids    = module.networking.private_subnet_ids
  rds_security_group_id = module.security.rds_security_group_id
  skip_final_snapshot   = true  # true para dev
  deletion_protection   = false # false para dev
}

