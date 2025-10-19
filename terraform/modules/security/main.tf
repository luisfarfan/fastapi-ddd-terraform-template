/**
 * Security Module
 *
 * Crea Security Groups (firewall) para controlar el tráfico:
 * - Security Group para EC2 (FastAPI)
 * - Security Group para RDS (PostgreSQL)
 */

# ============================================================
# SECURITY GROUP - EC2 (FastAPI)
# ============================================================
# Controla qué tráfico puede entrar/salir del EC2

resource "aws_security_group" "ec2" {
  name        = "${var.project_name}-${var.environment}-ec2-sg"
  description = "Security group for EC2 FastAPI instance"
  vpc_id      = var.vpc_id

  # REGLA INGRESS: Puerto 80 (HTTP) desde internet
  ingress {
    description = "HTTP from anywhere"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] # Todo internet
  }

  # REGLA INGRESS: Puerto 443 (HTTPS) desde internet
  ingress {
    description = "HTTPS from anywhere"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # REGLA INGRESS: Puerto 22 (SSH) solo desde tu IP
  # IMPORTANTE: Cambiar 0.0.0.0/0 por tu IP pública para más seguridad
  ingress {
    description = "SSH from anywhere (CAMBIAR A TU IP)"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] # TODO: Cambiar por var.allowed_ssh_cidr
  }

  # REGLA EGRESS: Permitir TODO el tráfico saliente
  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1" # Todos los protocolos
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-ec2-sg"
  }
}

# ============================================================
# SECURITY GROUP - RDS (PostgreSQL)
# ============================================================
# Solo permite conexiones desde EC2

resource "aws_security_group" "rds" {
  name        = "${var.project_name}-${var.environment}-rds-sg"
  description = "Security group for RDS PostgreSQL"
  vpc_id      = var.vpc_id

  # REGLA INGRESS: Puerto 5432 (PostgreSQL) solo desde EC2
  ingress {
    description     = "PostgreSQL from EC2"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.ec2.id] # Solo desde EC2 SG
  }

  # REGLA EGRESS: Permitir tráfico saliente
  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-rds-sg"
  }
}

# ============================================================
# SECURITY GROUP - Redis (ElastiCache)
# ============================================================
# Solo permite conexiones desde EC2

resource "aws_security_group" "redis" {
  name        = "${var.project_name}-${var.environment}-redis-sg"
  description = "Security group for Redis"
  vpc_id      = var.vpc_id

  # REGLA INGRESS: Puerto 6379 (Redis) solo desde EC2
  ingress {
    description     = "Redis from EC2"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.ec2.id]
  }

  # REGLA EGRESS: Permitir tráfico saliente
  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-redis-sg"
  }
}

