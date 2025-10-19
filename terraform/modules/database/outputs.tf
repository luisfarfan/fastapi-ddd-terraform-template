/**
 * Outputs del Módulo Database
 */

output "db_instance_id" {
  description = "ID de la instancia RDS"
  value       = aws_db_instance.postgres.id
}

output "db_endpoint" {
  description = "Endpoint de conexión (hostname:port)"
  value       = aws_db_instance.postgres.endpoint
}

output "db_address" {
  description = "Hostname del RDS"
  value       = aws_db_instance.postgres.address
}

output "db_port" {
  description = "Puerto de PostgreSQL"
  value       = aws_db_instance.postgres.port
}

output "db_name" {
  description = "Nombre de la base de datos"
  value       = aws_db_instance.postgres.db_name
}

output "db_arn" {
  description = "ARN de la instancia RDS"
  value       = aws_db_instance.postgres.arn
}

output "connection_string" {
  description = "String de conexión para la aplicación"
  value       = "postgresql://${var.db_username}:${var.db_password}@${aws_db_instance.postgres.endpoint}/${var.db_name}"
  sensitive   = true
}

