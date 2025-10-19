# 🏗️ Luppa Infrastructure - Terraform

Infraestructura como Código (IaC) para desplegar Luppa en AWS.

---

## 📋 **Requisitos Previos**

### **1. Instalar Terraform**

```bash
# macOS
brew tap hashicorp/tap
brew install hashicorp/tap/terraform

# Verificar instalación
terraform --version
```

### **2. Configurar AWS CLI**

```bash
# Instalar AWS CLI
brew install awscli

# Configurar credenciales
aws configure
# AWS Access Key ID: [tu-access-key]
# AWS Secret Access Key: [tu-secret-key]
# Default region: us-east-1
# Default output format: json

# Verificar
aws sts get-caller-identity
```

---

## 🚀 **Uso Básico**

### **Paso 1: Inicializar Terraform**

```bash
cd terraform/environments/dev
terraform init
```

**¿Qué hace?**
- Descarga el provider de AWS
- Prepara el directorio de trabajo
- Configura el backend (por ahora local)

### **Paso 2: Ver el Plan**

```bash
terraform plan
```

**¿Qué hace?**
- Muestra QUÉ va a crear/modificar/destruir
- NO hace cambios reales
- Como un "preview" o "dry-run"

### **Paso 3: Aplicar Cambios**

```bash
terraform apply
```

**¿Qué hace?**
- Crea los recursos en AWS
- Te pide confirmación (escribe "yes")
- Guarda el estado en `terraform.tfstate`

### **Paso 4: Ver Outputs**

```bash
terraform output
```

**¿Qué hace?**
- Muestra información importante (IPs, endpoints, etc)

### **Paso 5: Destruir Todo** (cuando quieras limpiar)

```bash
terraform destroy
```

**¿Qué hace?**
- Elimina TODOS los recursos creados
- Te pide confirmación
- Útil para testing

---

## 📁 **Estructura de Archivos**

```
terraform/
├── README.md                    ← Estás aquí
└── environments/
    └── dev/
        ├── main.tf              ← Configuración principal
        ├── variables.tf         ← Variables (parametrización)
        ├── outputs.tf           ← Outputs (resultados)
        └── terraform.tfvars     ← Valores para DEV
```

---

## 🎯 **Plan de Implementación**

### **✅ Paso 1: Estructura Básica** (COMPLETADO)
- [x] Archivos main.tf, variables.tf, outputs.tf
- [x] Provider AWS configurado
- [x] Variables básicas definidas

### **⏳ Paso 2: Backend S3** (SIGUIENTE)
- [ ] Crear bucket S3 para state
- [ ] Configurar DynamoDB para locking
- [ ] Migrar state a S3

### **⏳ Paso 3: Networking**
- [ ] VPC
- [ ] Subnets (públicas y privadas)
- [ ] Internet Gateway
- [ ] Route Tables

### **⏳ Paso 4: Security Groups**
- [ ] SG para EC2 (puerto 80, 443, 22)
- [ ] SG para RDS (puerto 5432)

### **⏳ Paso 5: EC2**
- [ ] Instancia t2.micro para FastAPI
- [ ] User Data para setup automático
- [ ] Elastic IP (opcional)

### **⏳ Paso 6: RDS**
- [ ] PostgreSQL db.t3.micro
- [ ] Subnet Group
- [ ] Backups automáticos

### **⏳ Paso 7: Testing**
- [ ] Verificar conectividad
- [ ] Deploy de Luppa
- [ ] Tests end-to-end

---

## 💰 **Costos Estimados**

### **Con Free Tier (primeros 12 meses):**
```
EC2 t2.micro:    $0    (750 hrs/mes gratis)
RDS t3.micro:    $0    (750 hrs/mes gratis)
Storage (30GB):  $0    (gratis)
Data Transfer:   $0    (15GB gratis/mes)
-----------------------------------------
TOTAL:          ~$1-3/mes (solo data transfer)
```

### **Después del Free Tier:**
```
EC2 t2.micro:    $8.50/mes
RDS t3.micro:   $15.00/mes
Storage:         $3.00/mes
-----------------------------------------
TOTAL:          ~$27/mes
```

---

## 🔒 **Seguridad**

### **Variables Sensibles:**

**NUNCA commitear:**
- `terraform.tfstate` (puede contener passwords)
- `terraform.tfvars` con passwords reales
- `.terraform/` (archivos temporales)

**Agregar a .gitignore:**
```
# Terraform
.terraform/
*.tfstate
*.tfstate.backup
*.tfvars
!terraform.tfvars.example
```

### **Mejores Prácticas:**

1. ✅ Usar variables sensibles para passwords
2. ✅ Guardar state en S3 con encriptación
3. ✅ Usar AWS Secrets Manager para credenciales
4. ✅ Nunca hardcodear passwords en código

---

## 🆘 **Troubleshooting**

### **Error: "No valid credential sources found"**
```bash
# Solución: Configurar AWS CLI
aws configure
```

### **Error: "terraform.tfstate.lock.info: permission denied"**
```bash
# Solución: Eliminar lock file
rm -f .terraform.tfstate.lock.info
```

### **Error: "Resource already exists"**
```bash
# Solución: Importar recurso existente
terraform import aws_vpc.main vpc-xxxxx
```

---

## 📚 **Recursos de Aprendizaje**

- [Terraform AWS Provider Docs](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS Free Tier](https://aws.amazon.com/free/)
- [Terraform Best Practices](https://www.terraform-best-practices.com/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)

---

## 🎯 **Siguiente Paso**

Lee el archivo `main.tf` para entender qué vamos a crear.

Luego ejecuta:
```bash
cd terraform/environments/dev
terraform init
terraform plan
```

¡Listo para el Paso 2! 🚀

