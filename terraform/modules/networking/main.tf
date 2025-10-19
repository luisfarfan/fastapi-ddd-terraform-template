/**
 * Networking Module
 *
 * Crea la infraestructura de red:
 * - VPC (Virtual Private Cloud)
 * - Subnets públicas (para EC2)
 * - Subnets privadas (para RDS)
 * - Internet Gateway (conexión a internet)
 * - Route Tables (tablas de enrutamiento)
 */

# ============================================================
# VPC - Red Virtual Privada
# ============================================================
resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true # Permite nombres DNS (importante para RDS)
  enable_dns_support   = true # Soporte DNS

  tags = {
    Name = "${var.project_name}-${var.environment}-vpc"
  }
}

# ============================================================
# INTERNET GATEWAY - Puerta a Internet
# ============================================================
# Permite que recursos en subnets públicas accedan a internet
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-igw"
  }
}

# ============================================================
# SUBNETS PÚBLICAS - Para EC2
# ============================================================
# Creamos 2 subnets en diferentes zonas (alta disponibilidad)
resource "aws_subnet" "public" {
  count = 2 # Crea 2 subnets

  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.${count.index + 1}.0/24" # 10.0.1.0/24, 10.0.2.0/24
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true # Asigna IP pública automáticamente

  tags = {
    Name = "${var.project_name}-${var.environment}-public-subnet-${count.index + 1}"
    Type = "public"
  }
}

# ============================================================
# SUBNETS PRIVADAS - Para RDS
# ============================================================
# También 2 subnets (RDS Multi-AZ requiere mínimo 2)
resource "aws_subnet" "private" {
  count = 2

  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.${count.index + 11}.0/24" # 10.0.11.0/24, 10.0.12.0/24
  availability_zone = data.aws_availability_zones.available.names[count.index]

  tags = {
    Name = "${var.project_name}-${var.environment}-private-subnet-${count.index + 1}"
    Type = "private"
  }
}

# ============================================================
# ROUTE TABLE - Tabla de Rutas para Subnet Pública
# ============================================================
# Define cómo se enrutan los paquetes
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  # Ruta: Todo el tráfico (0.0.0.0/0) va al Internet Gateway
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-public-rt"
  }
}

# ============================================================
# ASOCIAR SUBNETS PÚBLICAS CON ROUTE TABLE
# ============================================================
# Conecta las subnets públicas con la tabla de rutas
resource "aws_route_table_association" "public" {
  count = 2

  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

# ============================================================
# ROUTE TABLE - Para Subnets Privadas
# ============================================================
# Sin ruta a internet (más seguro para BD)
resource "aws_route_table" "private" {
  vpc_id = aws_vpc.main.id

  # Sin rutas a internet, solo tráfico local

  tags = {
    Name = "${var.project_name}-${var.environment}-private-rt"
  }
}

# ============================================================
# ASOCIAR SUBNETS PRIVADAS CON ROUTE TABLE
# ============================================================
resource "aws_route_table_association" "private" {
  count = 2

  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private.id
}

# ============================================================
# DATA SOURCES
# ============================================================
# Obtiene las zonas de disponibilidad de la región
data "aws_availability_zones" "available" {
  state = "available"
}

