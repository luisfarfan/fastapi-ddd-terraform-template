/**
 * Compute Module
 *
 * Crea la instancia EC2 para correr FastAPI:
 * - EC2 t2.micro (Free Tier)
 * - Elastic IP (IP pública fija)
 * - User Data (setup automático)
 */

# ============================================================
# DATA: Obtener la AMI más reciente de Ubuntu
# ============================================================
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical (Ubuntu oficial)

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd*/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# ============================================================
# EC2 INSTANCE - FastAPI Server
# ============================================================
resource "aws_instance" "fastapi" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = var.instance_type # t2.micro (Free Tier)

  # Networking
  subnet_id                   = var.public_subnet_ids[0] # Primera subnet pública
  vpc_security_group_ids      = [var.ec2_security_group_id]
  associate_public_ip_address = true

  # SSH Key (para conectarte)
  key_name = var.key_name

  # Script de inicialización (instala Docker, Nginx, Redis)
  user_data = file("${path.module}/user_data.sh")

  # Storage
  root_block_device {
    volume_type           = "gp3"
    volume_size           = 20 # GB (Free Tier: 30GB gratis)
    delete_on_termination = true
    encrypted             = true
  }

  # Metadata options (seguridad)
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required" # IMDSv2 (más seguro)
    http_put_response_hop_limit = 1
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-fastapi"
    Role = "api-server"
  }

  # Lifecycle
  lifecycle {
    create_before_destroy = false
    ignore_changes        = [ami] # No recrear si sale nueva AMI
  }
}

# ============================================================
# ELASTIC IP - IP Pública Fija
# ============================================================
# Para que la IP no cambie si reiniciamos el EC2
resource "aws_eip" "fastapi" {
  domain   = "vpc"
  instance = aws_instance.fastapi.id

  tags = {
    Name = "${var.project_name}-${var.environment}-fastapi-eip"
  }

  depends_on = [aws_instance.fastapi]
}

