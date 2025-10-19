/**
 * Outputs del Módulo de Security
 */

output "ec2_security_group_id" {
  description = "ID del Security Group para EC2"
  value       = aws_security_group.ec2.id
}

output "rds_security_group_id" {
  description = "ID del Security Group para RDS"
  value       = aws_security_group.rds.id
}

output "redis_security_group_id" {
  description = "ID del Security Group para Redis"
  value       = aws_security_group.redis.id
}

