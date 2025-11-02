# 🗑️ Guía para Destruir la Infraestructura de AWS - Luppa

**⚠️ ADVERTENCIA: Esta acción es IRREVERSIBLE**

Al ejecutar estos comandos, se eliminará:
- ✅ Instancia EC2 y todos sus datos
- ✅ Base de datos RDS y todos los datos
- ✅ VPC, Subnets, Security Groups
- ✅ Elastic IPs
- ✅ Snapshots de RDS (opcional)

**NO SE PUEDE RECUPERAR NADA después de ejecutar `terraform destroy`**

---

## 📋 **Paso 1: Verificar Recursos Actuales**

Antes de destruir, revisa qué tienes desplegado:

```bash
cd terraform/environments/dev

# Ver estado actual
terraform state list

# Ver detalles de recursos
terraform show
```

**Recursos que deberías ver:**
- EC2 instance
- RDS database
- VPC, subnets, internet gateway
- Security groups
- Elastic IP

---

## 🔍 **Paso 2: Verificar en AWS Console (Opcional pero Recomendado)**

Abre AWS Console y verifica:

1. **EC2 Console:**
   - https://console.aws.amazon.com/ec2/v2/home?region=us-east-1#Instances:
   - Busca instancia `i-0297753c0aa4cde59` (o similar)
   - Verifica que es la correcta

2. **RDS Console:**
   - https://console.aws.amazon.com/rds/home?region=us-east-1#databases:
   - Busca `myproject.dev-db`
   - Verifica que es la correcta

3. **VPC Console:**
   - https://console.aws.amazon.com/vpc/home?region=us-east-1#vpcs:
   - Busca VPC con CIDR `10.0.0.0/16`

---

## 💾 **Paso 3: Backups (Opcional - Si Necesitas los Datos)**

Si tienes datos importantes en la base de datos:

### **Backup de Base de Datos:**

```bash
# Opción 1: Desde tu laptop (si tienes postgresql-client)
pg_dump -h myproject.dev-db.cmj0icaca1yc.us-east-1.rds.amazonaws.com \
  -U postgres \
  -d myproject.\
  > backup_$(date +%Y%m%d_%H%M%S).sql

# Opción 2: Crear snapshot en AWS (se guarda aunque destruyas RDS)
aws rds create-db-snapshot \
  --db-instance-identifier myproject.dev-db \
  --db-snapshot-identifier myproject.dev-backup-final

# Ver snapshots creados
aws rds describe-db-snapshots \
  --db-instance-identifier myproject.dev-db
```

**Nota:** Los snapshots de RDS se quedan en AWS y tienen costo mínimo (~$0.095/GB/mes).

---

## 🗑️ **Paso 4: Destruir Infraestructura con Terraform**

### **Método Seguro (Recomendado):**

```bash
cd terraform/environments/dev

# 1. Inicializar Terraform (si no lo has hecho)
terraform init

# 2. Ver qué se va a destruir (DRY RUN)
terraform plan -destroy

# Esto te mostrará algo como:
# Plan: 0 to add, 0 to change, 20 to destroy.
#
# Destroy: aws_instance.myproject.dev
# Destroy: aws_db_instance.myproject.dev
# Destroy: aws_vpc.main
# ... etc

# 3. Si estás seguro, ejecuta destroy
terraform destroy

# Te pedirá confirmación:
# Do you really want to destroy all resources?
#   Terraform will destroy all your managed infrastructure.
#   There is no undo. Only 'yes' will be accepted.
#
# Enter a value: yes

# 4. Espera 5-10 minutos mientras destruye todo
```

### **Qué pasa durante `terraform destroy`:**

1. **Detiene y elimina EC2** (~2 min)
   - Libera Elastic IP automáticamente
   - Elimina volúmenes EBS

2. **Elimina RDS** (~5-10 min)
   - Borra la base de datos
   - **NO borra snapshots automáticos** (si los creaste)
   - Si configuraste `skip_final_snapshot = true`, no crea snapshot final

3. **Elimina Networking** (~1 min)
   - VPC, Subnets, Internet Gateway
   - Route Tables

4. **Elimina Security Groups** (~1 min)
   - Se eliminan automáticamente cuando ya no están en uso

---

## ✅ **Paso 5: Verificar que Todo se Eliminó**

### **Con Terraform:**

```bash
# Verificar estado (debe estar vacío)
terraform state list
# Debe mostrar: (empty)

# O si el state fue eliminado:
terraform show
# No debe mostrar recursos
```

### **Con AWS CLI:**

```bash
# Verificar EC2 (no debe existir)
aws ec2 describe-instances \
  --instance-ids i-0297753c0aa4cde59 \
  --region us-east-1
# Debe dar error: "InvalidInstanceID.NotFound"

# Verificar RDS (no debe existir)
aws rds describe-db-instances \
  --db-instance-identifier myproject.dev-db \
  --region us-east-1
# Debe dar error: "DBInstanceNotFound"

# Verificar VPCs (buscar por tag)
aws ec2 describe-vpcs \
  --filters "Name=tag:Project,Values=myproject. \
  --region us-east-1
# No debe mostrar ninguna VPC
```

### **En AWS Console:**

1. **EC2 → Instances:** No debe aparecer la instancia
2. **RDS → Databases:** No debe aparecer la base de datos
3. **VPC → Your VPCs:** No debe aparecer la VPC de Luppa

---

## 🧹 **Paso 6: Limpiar Recursos Manuales (Si Existen)**

Algunos recursos pueden quedar fuera de Terraform:

### **1. Snapshots de RDS (Si los Creaste Manualmente):**

```bash
# Listar snapshots manuales
aws rds describe-db-snapshots \
  --snapshot-type manual \
  --region us-east-1 \
  --query 'DBSnapshots[?contains(DBSnapshotIdentifier, `myproject.)].{ID:DBSnapshotIdentifier,Status:Status,Created:SnapshotCreateTime}'

# Eliminar snapshot específico (si quieres)
aws rds delete-db-snapshot \
  --db-snapshot-identifier myproject.dev-backup-final \
  --region us-east-1
```

**Nota:** Los snapshots automáticos se eliminan automáticamente cuando eliminas la instancia RDS.

### **2. Elastic IPs Huérfanos:**

```bash
# Listar Elastic IPs no asociados
aws ec2 describe-addresses \
  --region us-east-1 \
  --query 'Addresses[?AssociationId==null].{IP:PublicIp,AllocationId:AllocationId}'

# Si encuentras alguno relacionado con Luppa:
aws ec2 release-address \
  --allocation-id eipalloc-xxxxx \
  --region us-east-1
```

### **3. Security Groups Huérfanos (Raro, pero Verifica):**

```bash
# Buscar security groups de Luppa
aws ec2 describe-security-groups \
  --filters "Name=tag:Project,Values=myproject. \
  --region us-east-1

# Si encuentras alguno huérfano, elimínalo manualmente desde la consola
```

---

## 🌐 **Paso 7: Limpiar DuckDNS (Opcional)**

Si ya no vas a usar el dominio:

```bash
# 1. Ir a: https://www.duckdns.org/
# 2. Login con tu cuenta
# 3. Eliminar el dominio "myproject.pi" manualmente

# O simplemente deja que expire (se elimina automáticamente después de no renovarlo)
```

**Nota:** DuckDNS NO es parte de AWS, es un servicio externo gratuito.

---

## 💰 **Paso 8: Verificar Costos**

### **Verificar que No Hay Recursos Activos:**

```bash
# Ver recursos que pueden generar costo
aws ec2 describe-instances \
  --region us-east-1 \
  --query 'Reservations[*].Instances[*].{ID:InstanceId,Type:InstanceType,State:State.Name,Name:Tags[?Key==`Name`].Value|[0]}'

# Debe estar vacío (solo recursos de otras apps si los tienes)

# Verificar RDS
aws rds describe-db-instances \
  --region us-east-1 \
  --query 'DBInstances[*].{ID:DBInstanceIdentifier,Status:DBInstanceStatus,Type:DBInstanceClass}'

# Verificar snapshots de RDS (pueden generar costo mínimo)
aws rds describe-db-snapshots \
  --region us-east-1 \
  --query 'DBSnapshots[*].{ID:DBSnapshotIdentifier,Size:AllocatedStorage,Status:Status}'
```

### **Ver Facturación en AWS Console:**

1. Ir a: https://console.aws.amazon.com/billing/home
2. Ver "Current Month" → Debe estar en $0 o muy bajo
3. Esperar 24-48 horas para que se actualicen los costos finales

---

## 🎯 **Resumen de Comandos Rápidos**

```bash
# 1. Ir al directorio de Terraform
cd terraform/environments/dev

# 2. Ver qué se va a destruir
terraform plan -destroy

# 3. Destruir todo
terraform destroy

# 4. Verificar
terraform state list  # Debe estar vacío
```

**Tiempo total:** ~10-15 minutos

---

## ⚠️ **Problemas Comunes**

### **Error: "Resource is in use"**

Si RDS no se puede eliminar porque está "in use":

```bash
# Forzar eliminación (cuidado!)
aws rds delete-db-instance \
  --db-instance-identifier myproject.dev-db \
  --skip-final-snapshot \
  --region us-east-1
```

### **Error: "VPC has dependencies"**

Si la VPC no se puede eliminar:

```bash
# Terraform debería manejarlo automáticamente
# Si falla, verifica manualmente en AWS Console:
# - ¿Hay Network Interfaces? Elimínalas
# - ¿Hay Subnets? Terraform las debería eliminar primero
# - ¿Hay Internet Gateway? Terraform lo debería manejar
```

### **Elastic IP No Liberado:**

```bash
# Listar y liberar
aws ec2 describe-addresses --region us-east-1
aws ec2 release-address --allocation-id eipalloc-xxxxx --region us-east-1
```

---

## ✅ **Checklist Final**

- [ ] Ejecuté `terraform plan -destroy` y revisé los recursos
- [ ] Hice backup de la base de datos (si era necesario)
- [ ] Ejecuté `terraform destroy` y confirmé
- [ ] Verifiqué con `terraform state list` que está vacío
- [ ] Verifiqué en AWS Console que no hay recursos
- [ ] Revisé facturación para confirmar que no hay costos
- [ ] Limpié snapshots manuales (si los creé)
- [ ] Limpié DuckDNS (opcional)

---

## 🎉 **¡Listo!**

Tu infraestructura de AWS ha sido completamente eliminada.

**Costos futuros:** $0

**Si quieres volver a desplegar:** Simplemente ejecuta `terraform apply` de nuevo (creará todo desde cero).

---

## 📝 **Notas Finales**

1. **Los datos NO se pueden recuperar** después de `terraform destroy`
2. **Los snapshots de RDS se quedan** (tienen costo mínimo si los creaste)
3. **DuckDNS es externo** y no se elimina automáticamente
4. **Elastic IPs se liberan** automáticamente con Terraform

---

**Fecha de creación:** 2025-01-XX
**Última actualización:** 2025-01-XX

