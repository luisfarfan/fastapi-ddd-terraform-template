/**
 * Variables de Terraform
 *
 * Define parámetros configurables para la infraestructura.
 * Los valores por defecto están aquí, pero se pueden sobrescribir
 * en terraform.tfvars
 */

# ============================================================
# PROJECT INFORMATION
# ============================================================

variable "project_name" {
  description = "Nombre del proyecto (usado en tags y nombres de recursos)"
  type        = string
  default     = "myproject"
}

variable "environment" {
  description = "Ambiente de deployment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

# ============================================================
# AWS CONFIGURATION
# ============================================================

variable "aws_region" {
  description = "Región de AWS donde se crearán los recursos"
  type        = string
  default     = "us-east-1" # N. Virginia - tiene Free Tier completo

  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "La región debe tener formato válido (ej: us-east-1)."
  }
}

# ============================================================
# NETWORKING (usaremos esto en Paso 3)
# ============================================================

variable "vpc_cidr" {
  description = "CIDR block para la VPC"
  type        = string
  default     = "10.0.0.0/16" # Rango privado: 10.0.0.0 - 10.0.255.255
}

# ============================================================
# COMPUTE (usaremos esto en Paso 5)
# ============================================================

variable "ec2_instance_type" {
  description = "Tipo de instancia EC2 para FastAPI"
  type        = string
  default     = "t2.micro" # Free Tier: 750 horas/mes gratis por 12 meses
}

variable "ec2_key_name" {
  description = "Nombre del key pair para SSH (debe existir en AWS)"
  type        = string
  default     = "" # Lo configuramos después
}

# ============================================================
# DATABASE (usaremos esto en Paso 6)
# ============================================================

variable "db_instance_class" {
  description = "Tipo de instancia RDS"
  type        = string
  default     = "db.t3.micro" # Free Tier: 750 horas/mes gratis por 12 meses
}

variable "db_name" {
  description = "Nombre de la base de datos PostgreSQL"
  type        = string
  default     = "myproject"
}

variable "db_username" {
  description = "Usuario master de la base de datos"
  type        = string
  default     = "postgres"
  sensitive   = true # No se muestra en logs
}

variable "db_password" {
  description = "Contraseña master de la base de datos"
  type        = string
  sensitive   = true # No se muestra en logs
  default     = ""   # IMPORTANTE: Definir en terraform.tfvars
}

# ============================================================
# TAGS
# ============================================================

variable "common_tags" {
  description = "Tags adicionales para aplicar a todos los recursos"
  type        = map(string)
  default     = {}
}

