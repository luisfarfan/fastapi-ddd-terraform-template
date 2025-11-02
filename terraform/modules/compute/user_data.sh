#!/bin/bash
# ============================================================
# EC2 User Data Script
# ============================================================
# Este script se ejecuta automáticamente cuando el EC2 inicia por primera vez.
# Instala Docker, Nginx, y prepara el servidor para FastAPI.

set -e  # Exit on error

# Logs
exec > >(tee /var/log/user-data.log)
exec 2>&1

echo "========================================="
echo "Starting EC2 setup for Luppa FastAPI"
echo "========================================="

# ============================================================
# 1. UPDATE SYSTEM
# ============================================================
echo "[1/7] Updating system packages..."
apt-get update -y
apt-get upgrade -y

# ============================================================
# 2. INSTALL DOCKER
# ============================================================
echo "[2/7] Installing Docker..."
apt-get install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
mkdir -m 0755 -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Start Docker
systemctl start docker
systemctl enable docker

echo "✓ Docker installed successfully"

# ============================================================
# 3. INSTALL NGINX
# ============================================================
echo "[3/7] Installing Nginx..."
apt-get install -y nginx

systemctl start nginx
systemctl enable nginx

echo "✓ Nginx installed successfully"

# ============================================================
# 4. INSTALL REDIS (local)
# ============================================================
echo "[4/7] Installing Redis..."
apt-get install -y redis-server

# Configure Redis to listen on localhost only
sed -i 's/bind 127.0.0.1 ::1/bind 127.0.0.1/' /etc/redis/redis.conf

systemctl start redis-server
systemctl enable redis-server

echo "✓ Redis installed successfully"

# ============================================================
# 5. CREATE APP DIRECTORY
# ============================================================
echo "[5/7] Creating application directory..."
mkdir -p /opt/luppa
cd /opt/luppa

# ============================================================
# 6. CONFIGURE NGINX
# ============================================================
echo "[6/7] Configuring Nginx as reverse proxy..."
cat > /etc/nginx/sites-available/myproject.<< 'EOF'
server {
    listen 80;
    server_name _;

    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support (si lo necesitas después)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8000/api/v1/health;
        access_log off;
    }
}
EOF

# Enable site
ln -sf /etc/nginx/sites-available/myproject./etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Test and reload Nginx
nginx -t
systemctl reload nginx

echo "✓ Nginx configured successfully"

# ============================================================
# 7. CREATE SYSTEMD SERVICE (para auto-start de FastAPI)
# ============================================================
echo "[7/7] Creating systemd service..."
cat > /etc/systemd/system/myproject.service << 'EOF'
[Unit]
Description=Luppa FastAPI Application
After=docker.service
Requires=docker.service

[Service]
Type=simple
WorkingDirectory=/opt/luppa
Restart=always
RestartSec=10

# Este comando lo actualizaremos cuando hagamos el deploy
ExecStart=/usr/bin/docker run --name myproject.api -p 8000:8000 myproject.latest

[Install]
WantedBy=multi-user.target
EOF

# NO iniciamos el servicio aún (no hay imagen Docker todavía)
systemctl daemon-reload

echo "✓ Systemd service created"

# ============================================================
# FINISH
# ============================================================
echo "========================================="
echo "✅ EC2 setup completed successfully!"
echo "========================================="
echo ""
echo "Installed:"
echo "  - Docker $(docker --version)"
echo "  - Nginx $(nginx -v 2>&1)"
echo "  - Redis $(redis-server --version)"
echo ""
echo "Next steps:"
echo "  1. Build and push Docker image to ECR"
echo "  2. Pull image on EC2"
echo "  3. Start myproject.service"
echo ""

