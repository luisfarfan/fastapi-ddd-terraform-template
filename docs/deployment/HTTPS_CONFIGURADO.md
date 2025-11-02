# 🔒 HTTPS Configurado - Luppa API

**Fecha:** 19 de Octubre, 2025
**Status:** ✅ SSL ACTIVO

---

## 🌐 **Tu API con HTTPS:**

```
URL Principal:    https://myproject.pi.duckdns.org
Swagger UI:       https://myproject.pi.duckdns.org/docs
Health Check:     https://myproject.pi.duckdns.org/api/v1/health

Redirección HTTP → HTTPS: ✅ Automática
```

---

## 📱 **Configuración para Flutter:**

### **Base URL en tu App:**

```dart
// lib/config/api_config.dart
class ApiConfig {
  static const String baseUrl = 'https://myproject.pi.duckdns.org';
  static const String apiVersion = 'v1';

  static String get apiBaseUrl => '$baseUrl/api/$apiVersion';
}

// Usar en tus servicios:
final response = await http.get(
  Uri.parse('${ApiConfig.apiBaseUrl}/health'),
);
```

### **NO necesitas configuración especial:**

```dart
// ✅ HTTPS funciona directamente
// ❌ NO necesitas usesCleartextTraffic
// ❌ NO necesitas NSAllowsArbitraryLoads
// ✅ Funciona en iOS sin problemas
// ✅ Funciona en Android sin problemas
```

---

## 🔒 **Detalles del Certificado SSL:**

```
Emisor:         Let's Encrypt
Dominio:        myproject.pi.duckdns.org
Válido desde:   19 de Octubre, 2025
Expira:         17 de Enero, 2026 (90 días)
Renovación:     Automática (certbot timer)
Tipo:           TLS 1.2/1.3
Costo:          $0 (GRATIS)
```

---

## 🔄 **Renovación Automática:**

### **Certbot configuró un timer automático:**

```bash
# Ver estado del timer
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159
sudo systemctl status certbot.timer

# Debe mostrar:
# Active: active (waiting)
# Next renew: ~60 días
```

### **Se renueva automáticamente cada 90 días:**
- ✅ No requiere acción manual
- ✅ Timer de systemd lo hace automáticamente
- ✅ Verifica 2 veces al día
- ✅ Renueva cuando faltan 30 días

---

## 🦆 **Sobre DuckDNS:**

### **Renovación del Subdominio:**

```
Frecuencia:  Cada 30 días
Cómo:        Login en duckdns.org → Click "update" (10 segundos)
Gratis:      Sí, para siempre
```

### **Auto-actualización (Opcional):**

Si quieres automatizar la renovación de DuckDNS:

```bash
# Crear cron job para actualizar IP cada día
# (Por si AWS cambia tu IP)
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159

# Agregar a crontab
echo "0 */12 * * * curl 'https://www.duckdns.org/update?domains=myproject.pi&token=ebf01e24-27d8-4fb2-823d-584e3cbf2a1a&ip=' >/dev/null 2>&1" | crontab -
```

Esto actualiza DuckDNS cada 12 horas automáticamente.

---

## 🎯 **URLs Finales:**

### **Para tu App Flutter:**

```dart
// Producción/Testing
static const String baseUrl = 'https://myproject.pi.duckdns.org';

// Endpoints:
- https://myproject.pi.duckdns.org/api/v1/auth/register
- https://myproject.pi.duckdns.org/api/v1/auth/login
- https://myproject.pi.duckdns.org/api/v1/expenses/from-text
- https://myproject.pi.duckdns.org/api/v1/expenses
- https://myproject.pi.duckdns.org/api/v1/expenses/stats
```

### **Para Testing en Navegador:**

```
Swagger UI:  https://myproject.pi.duckdns.org/docs
ReDoc:       https://myproject.pi.duckdns.org/redoc
```

---

## 📊 **Comparación HTTP vs HTTPS:**

| Característica | HTTP (Antes) | HTTPS (Ahora) |
|----------------|--------------|---------------|
| **URL** | http://54.157.235.159 | https://myproject.pi.duckdns.org |
| **iOS** | ❌ Bloqueado | ✅ Funciona |
| **Android** | ⚠️ Requiere config | ✅ Funciona |
| **Seguridad** | ❌ Sin encriptar | ✅ Encriptado |
| **Passwords** | ❌ Viajan en texto plano | ✅ Encriptados |
| **Producción** | ❌ No apto | ✅ Production-ready |
| **Costo** | $0 | $0 |

---

## 🔐 **Seguridad Implementada:**

```
✅ TLS 1.2/1.3 (encriptación moderna)
✅ Certificado válido (Let's Encrypt)
✅ Redirección HTTP → HTTPS automática
✅ Headers de seguridad configurados
✅ Renovación automática del certificado
✅ Funciona en todos los navegadores
✅ Funciona en iOS + Android nativamente
```

---

## 🆘 **Troubleshooting:**

### **HTTPS no carga:**

```bash
# Verificar Nginx
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159
sudo systemctl status nginx

# Ver logs
sudo tail -f /var/log/nginx/error.log
```

### **Certificado expiró:**

```bash
# Renovar manualmente
ssh -i ~/.ssh/myproject.dev-key.pem ubuntu@54.157.235.159
sudo certbot renew
```

### **DuckDNS dejó de apuntar:**

```bash
# Actualizar IP manualmente
curl "https://www.duckdns.org/update?domains=myproject.pi&token=ebf01e24-27d8-4fb2-823d-584e3cbf2a1a&ip=54.157.235.159"
```

---

## 📝 **Recordatorios:**

### **Cada 30 días:**
- [ ] Renovar DuckDNS (login → click update)
- Solo toma 10 segundos
- Puedes poner recordatorio en calendario

### **Automático (ya configurado):**
- [x] SSL se renueva solo cada 90 días
- [x] Nginx configurado
- [x] HTTPS funcionando

---

## 💰 **Costos Totales:**

```
AWS EC2:              $0/mes (Free Tier)
AWS RDS:              $0/mes (Free Tier)
DuckDNS:              $0/mes (GRATIS)
Let's Encrypt SSL:    $0/mes (GRATIS)
Data Transfer:        ~$1-2/mes
────────────────────────────────────
TOTAL:                ~$1-3/mes
```

**Para 10-20 usuarios: PERFECTO** 🎯

---

## 🚀 **Listo para Usar:**

### **En Flutter:**

```dart
import 'package:http/http.dart' as http;

// Funciona directamente, sin configuración especial
final response = await http.get(
  Uri.parse('https://myproject.pi.duckdns.org/api/v1/health'),
);

// En iOS: ✅ Funciona
// En Android: ✅ Funciona
```

---

## 🎯 **Próximos Pasos:**

1. ✅ Abrir Swagger UI: https://myproject.pi.duckdns.org/docs
2. ✅ Probar desde tu celular
3. ✅ Integrar con Flutter
4. ✅ Desarrollar tu app

---

**Tu API está lista con HTTPS!** 🎉🔒

**URL:** https://myproject.pi.duckdns.org

