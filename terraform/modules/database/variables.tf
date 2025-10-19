/**
 * Variables del Módulo Database
 */

variable "project_name" {
  description = "Nombre del proyecto"
  type        = string
}

variable "environment" {
  description = "Ambiente (dev, staging, prod)"
  type        = string
}

variable "instance_class" {
  description = "Tipo de instancia RDS"
  type        = string
  default     = "db.t3.micro" # Free Tier
}

variable "db_name" {
  description = "Nombre de la base de datos"
  type        = string
}

variable "db_username" {
  description = "Usuario master de la base de datos"
  type        = string
  sensitive   = true
}

variable "db_password" {
  description = "Contraseña master de la base de datos"
  type        = string
  sensitive   = true
}

variable "private_subnet_ids" {
  description = "IDs de las subnets privadas para RDS"
  type        = list(string)
}

variable "rds_security_group_id" {
  description = "ID del Security Group para RDS"
  type        = string
}

variable "skip_final_snapshot" {
  description = "Skip final snapshot al destruir (true para dev)"
  type        = bool
  default     = true
}

variable "deletion_protection" {
  description = "Habilitar protección contra eliminación"
  type        = bool
  default     = false
}

