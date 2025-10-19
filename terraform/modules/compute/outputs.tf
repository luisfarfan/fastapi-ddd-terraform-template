/**
 * Outputs del Módulo Compute
 */

output "instance_id" {
  description = "ID de la instancia EC2"
  value       = aws_instance.fastapi.id
}

output "instance_public_ip" {
  description = "IP pública del EC2 (Elastic IP)"
  value       = aws_eip.fastapi.public_ip
}

output "instance_private_ip" {
  description = "IP privada del EC2"
  value       = aws_instance.fastapi.private_ip
}

output "instance_public_dns" {
  description = "DNS público del EC2"
  value       = aws_instance.fastapi.public_dns
}

output "ami_id" {
  description = "ID de la AMI usada (Ubuntu)"
  value       = data.aws_ami.ubuntu.id
}

