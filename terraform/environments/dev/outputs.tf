/**
 * Outputs de Terraform
 *
 * Define qué información queremos ver después de aplicar la infraestructura.
 * Estos valores se muestran al final de 'terraform apply' y se pueden
 * consultar con 'terraform output'.
 */

# ============================================================
# INFORMACIÓN GENERAL
# ============================================================

output "environment" {
  description = "Ambiente actual"
  value       = var.environment
}

output "aws_region" {
  description = "Región de AWS donde se desplegó"
  value       = var.aws_region
}

# ============================================================
# NETWORKING OUTPUTS
# ============================================================

output "vpc_id" {
  description = "ID de la VPC"
  value       = module.networking.vpc_id
}

output "public_subnet_ids" {
  description = "IDs de las subnets públicas"
  value       = module.networking.public_subnet_ids
}

output "private_subnet_ids" {
  description = "IDs de las subnets privadas"
  value       = module.networking.private_subnet_ids
}

# ============================================================
# COMPUTE OUTPUTS
# ============================================================

output "ec2_public_ip" {
  description = "IP pública del EC2 (Elastic IP)"
  value       = module.compute.instance_public_ip
}

output "ec2_private_ip" {
  description = "IP privada del EC2"
  value       = module.compute.instance_private_ip
}

output "ec2_instance_id" {
  description = "ID de la instancia EC2"
  value       = module.compute.instance_id
}

# ============================================================
# DATABASE OUTPUTS
# ============================================================

output "db_endpoint" {
  description = "Endpoint de conexión a PostgreSQL"
  value       = module.database.db_endpoint
}

output "db_address" {
  description = "Hostname del RDS"
  value       = module.database.db_address
}

output "db_connection_string" {
  description = "String de conexión completo (SENSIBLE)"
  value       = module.database.connection_string
  sensitive   = true
}

# ============================================================
# INFORMACIÓN ÚTIL PARA CONECTAR
# ============================================================

output "how_to_connect" {
  description = "Instrucciones para conectar a la infraestructura"
  sensitive   = true
  value       = <<-EOT

  📝 CÓMO CONECTARTE:

  1. SSH al EC2:
     ssh -i ~/.ssh/${var.ec2_key_name}.pem ubuntu@${module.compute.instance_public_ip}

  2. Ver logs del setup:
     tail -f /var/log/user-data.log

  3. Verificar servicios:
     sudo systemctl status docker
     sudo systemctl status nginx
     sudo systemctl status redis-server

  4. Conectar a PostgreSQL desde EC2:
     DATABASE_URL=postgresql://${var.db_username}:****@${module.database.db_address}:5432/${var.db_name}

  5. Acceder a la API:
     http://${module.compute.instance_public_ip}
     http://${module.compute.instance_public_ip}/docs

  EOT
}

