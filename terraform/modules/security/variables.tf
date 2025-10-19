/**
 * Variables del Módulo de Security
 */

variable "project_name" {
  description = "Nombre del proyecto"
  type        = string
}

variable "environment" {
  description = "Ambiente (dev, staging, prod)"
  type        = string
}

variable "vpc_id" {
  description = "ID de la VPC donde crear los security groups"
  type        = string
}

variable "allowed_ssh_cidr" {
  description = "CIDR blocks permitidos para SSH (tu IP pública)"
  type        = list(string)
  default     = ["0.0.0.0/0"] # Por defecto todo internet (cambiar en prod)
}

