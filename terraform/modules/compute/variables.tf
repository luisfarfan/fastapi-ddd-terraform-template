/**
 * Variables del Módulo Compute
 */

variable "project_name" {
  description = "Nombre del proyecto"
  type        = string
}

variable "environment" {
  description = "Ambiente (dev, staging, prod)"
  type        = string
}

variable "instance_type" {
  description = "Tipo de instancia EC2"
  type        = string
  default     = "t2.micro" # Free Tier
}

variable "key_name" {
  description = "Nombre del key pair para SSH (debe existir en AWS)"
  type        = string
}

variable "public_subnet_ids" {
  description = "IDs de las subnets públicas"
  type        = list(string)
}

variable "ec2_security_group_id" {
  description = "ID del Security Group para EC2"
  type        = string
}

