# 🔐 Autenticación Completa - Clean Architecture

**Sistema completo de autenticación con Clean Architecture.**

---

## 📡 **Endpoints de Autenticación:**

| Método | Endpoint | Use Case | Descripción |
|--------|----------|----------|-------------|
| **POST** | `/auth/register` | RegisterUser | Registrar nuevo usuario |
| **POST** | `/auth/login` | LoginUser | Login y obtener tokens |
| **POST** | `/auth/refresh` | RefreshAccessToken | Renovar access token |
| **POST** | `/auth/logout` | LogoutUser | Cerrar sesión ⭐ NUEVO |
| **GET** | `/users/me` | - | Ver perfil del usuario |

---

## 📝 **Ejemplos de Uso:**

### **1. REGISTER - Registrar Usuario**

```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "nuevo@example.com",
  "password": "SecurePassword123!",
  "full_name": "Juan Pérez"
}

Response: 201 Created
{
  "id": "uuid",
  "email": "nuevo@example.com",
  "full_name": "Juan Pérez",
  "is_active": true,
  "created_at": "2025-10-20T10:30:00Z"
}
```

---

### **2. LOGIN - Iniciar Sesión**

```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "nuevo@example.com",
  "password": "SecurePassword123!"
}

Response: 200 OK
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

---

### **3. REFRESH - Renovar Access Token**

```bash
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}

Response: 200 OK
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",  ← Nuevo access token
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",  ← Mismo refresh token
  "token_type": "bearer"
}
```

---

### **4. LOGOUT - Cerrar Sesión (NUEVO)**

```bash
POST /api/v1/auth/logout
Authorization: Bearer {access_token}

Response: 200 OK
{
  "message": "Logged out successfully",
  "sessions_revoked": 1
}
```

#### **Logout de TODOS los dispositivos:**

```bash
POST /api/v1/auth/logout?revoke_all=true
Authorization: Bearer {access_token}

Response: 200 OK
{
  "message": "All sessions revoked",
  "sessions_revoked": 3  ← Todas las sesiones
}
```

---

### **5. GET ME - Ver Perfil**

```bash
GET /api/v1/users/me
Authorization: Bearer {access_token}

Response: 200 OK
{
  "id": "uuid",
  "email": "nuevo@example.com",
  "full_name": "Juan Pérez",
  "is_active": true,
  "created_at": "2025-10-20T10:30:00Z"
}
```

---

## 🔄 **Flujo Completo de Autenticación:**

### **1. Registro:**
```
1. POST /auth/register
   ✅ Email único
   ✅ Password hasheado
   ✅ User activo por defecto
```

### **2. Login:**
```
1. POST /auth/login
   ✅ Verifica email + password
   ✅ Crea session en DB
   ✅ Retorna access_token + refresh_token
```

### **3. Uso de la API:**
```
1. GET /mobile/expenses
   Header: Authorization: Bearer {access_token}
   ✅ Access token válido por 30 minutos
```

### **4. Renovar Token:**
```
1. Access token expiró (30 min)
2. POST /auth/refresh
   Body: { "refresh_token": "..." }
   ✅ Obtiene nuevo access_token
   ✅ Refresh token válido por 30 días
```

### **5. Logout:**
```
1. POST /auth/logout
   ✅ Revoca sesión actual
   ✅ Refresh tokens inválidos
   ✅ Usuario debe hacer login nuevamente
```

---

## 📱 **Implementación en Flutter:**

### **Auth Service:**

```dart
class AuthService {
  String? accessToken;
  String? refreshToken;

  // Register
  Future<User> register({
    required String email,
    required String password,
    required String fullName,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/register'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'email': email,
        'password': password,
        'full_name': fullName,
      }),
    );

    if (response.statusCode == 201) {
      return User.fromJson(jsonDecode(response.body));
    }

    final error = jsonDecode(response.body)['detail'];
    throw Exception(error);
  }

  // Login
  Future<void> login({
    required String email,
    required String password,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'email': email,
        'password': password,
      }),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      accessToken = data['access_token'];
      refreshToken = data['refresh_token'];

      // Save to secure storage
      await _saveTokens();

      return;
    }

    throw Exception('Credenciales incorrectas');
  }

  // Refresh Token
  Future<void> refreshAccessToken() async {
    if (refreshToken == null) {
      throw Exception('No refresh token available');
    }

    final response = await http.post(
      Uri.parse('$baseUrl/auth/refresh'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'refresh_token': refreshToken}),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      accessToken = data['access_token'];

      await _saveTokens();
      return;
    }

    // Refresh token inválido, hacer logout
    await logout();
    throw Exception('Session expired');
  }

  // Logout
  Future<void> logout({bool revokeAll = false}) async {
    try {
      if (accessToken != null) {
        // Revoke sessions on server
        final response = await http.post(
          Uri.parse('$baseUrl/auth/logout?revoke_all=$revokeAll'),
          headers: {'Authorization': 'Bearer $accessToken'},
        );

        if (response.statusCode == 200) {
          final data = jsonDecode(response.body);
          print('Sesiones revocadas: ${data['sessions_revoked']}');
        }
      }
    } catch (e) {
      print('Error revoking sessions: $e');
    } finally {
      // Always clear local tokens
      accessToken = null;
      refreshToken = null;
      await _clearTokens();
    }
  }

  // Helper: Save tokens to secure storage
  Future<void> _saveTokens() async {
    final storage = FlutterSecureStorage();
    await storage.write(key: 'access_token', value: accessToken);
    await storage.write(key: 'refresh_token', value: refreshToken);
  }

  // Helper: Clear tokens from secure storage
  Future<void> _clearTokens() async {
    final storage = FlutterSecureStorage();
    await storage.delete(key: 'access_token');
    await storage.delete(key: 'refresh_token');
  }

  // Check if logged in
  bool isLoggedIn() {
    return accessToken != null;
  }
}
```

---

### **Auto-Refresh con Interceptor:**

```dart
class AuthInterceptor extends Interceptor {
  final AuthService authService;

  AuthInterceptor(this.authService);

  @override
  Future onError(DioError err, ErrorInterceptorHandler handler) async {
    if (err.response?.statusCode == 401) {
      // Access token expirado, intentar refresh
      try {
        await authService.refreshAccessToken();

        // Retry request con nuevo token
        final options = err.requestOptions;
        options.headers['Authorization'] = 'Bearer ${authService.accessToken}';

        final response = await Dio().fetch(options);
        return handler.resolve(response);
      } catch (e) {
        // Refresh falló, hacer logout
        await authService.logout();
        // Redirigir a login screen
        return handler.reject(err);
      }
    }

    return handler.next(err);
  }
}
```

---

### **UI de Logout:**

```dart
class SettingsScreen extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Configuración')),
      body: ListView(
        children: [
          // User info
          ListTile(
            leading: CircleAvatar(child: Icon(Icons.person)),
            title: Text(user.fullName),
            subtitle: Text(user.email),
          ),

          Divider(),

          // Logout current device
          ListTile(
            leading: Icon(Icons.logout),
            title: Text('Cerrar sesión'),
            subtitle: Text('Solo en este dispositivo'),
            onTap: () => _logout(context, revokeAll: false),
          ),

          // Logout all devices
          ListTile(
            leading: Icon(Icons.logout, color: Colors.red),
            title: Text('Cerrar sesión en todos los dispositivos'),
            subtitle: Text('Revoca todas las sesiones activas'),
            onTap: () => _logoutAll(context),
          ),
        ],
      ),
    );
  }

  Future<void> _logout(BuildContext context, {bool revokeAll = false}) async {
    final authService = AuthService();
    await authService.logout(revokeAll: revokeAll);

    // Redirigir a login
    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => LoginScreen()),
      (route) => false,
    );
  }

  Future<void> _logoutAll(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Cerrar todas las sesiones'),
        content: Text(
          '¿Estás seguro? Esto cerrará sesión en:\n\n'
          '• Tu teléfono\n'
          '• Tu tablet\n'
          '• Otros dispositivos\n\n'
          'Tendrás que iniciar sesión nuevamente en todos.'
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text('Cancelar'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            style: TextButton.styleFrom(foregroundColor: Colors.red),
            child: Text('Cerrar todas'),
          ),
        ],
      ),
    );

    if (confirmed == true) {
      await _logout(context, revokeAll: true);
    }
  }
}
```

---

## 🧪 **Testing:**

### **Logout Simple:**
```bash
# Login
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}' \
  | jq -r '.access_token')

# Logout
curl -X POST http://localhost:8000/api/v1/auth/logout \
  -H "Authorization: Bearer $TOKEN" | jq .

# Expected:
# {
#   "message": "Logged out successfully",
#   "sessions_revoked": 1
# }

# Intentar usar access token (debería seguir funcionando por ahora)
# Pero refresh token ya no funcionará
```

### **Logout de Todos los Dispositivos:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/logout?revoke_all=true" \
  -H "Authorization: Bearer $TOKEN" | jq .

# Expected:
# {
#   "message": "All sessions revoked",
#   "sessions_revoked": 3  ← Todas las sesiones
# }
```

---

## 🔒 **Seguridad:**

### **Access Token:**
- ✅ Válido por 30 minutos
- ✅ Usado en header: `Authorization: Bearer {token}`
- ✅ NO se revoca al hacer logout (expira solo)
- ⚠️ Si quieres revocar access tokens, necesitas blacklist

### **Refresh Token:**
- ✅ Válido por 30 días
- ✅ Almacenado en DB (session)
- ✅ Se revoca al hacer logout
- ✅ No se puede usar después de logout

---

## 💡 **Buenas Prácticas:**

### **Logout Normal (1 dispositivo):**
```dart
// Usuario cierra sesión en su teléfono
await authService.logout(revokeAll: false);

// Solo revoca sesión actual
// Otros dispositivos siguen logueados
```

### **Logout de Seguridad (Todos):**
```dart
// Usuario perdió su teléfono
// O quiere cerrar todas las sesiones
await authService.logout(revokeAll: true);

// Revoca TODAS las sesiones
// Debe hacer login en todos los dispositivos
```

---

## 🏛️ **Clean Architecture:**

### **Use Case: LogoutUser**

```python
class LogoutUser:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def execute(self, user_id: UUID, revoke_all: bool):
        # Business logic:
        # 1. Revoke sessions in DB
        # 2. Return confirmation

        count = await self.user_repo.revoke_all_user_sessions(user_id)

        return {
            "message": "Logged out successfully",
            "sessions_revoked": count
        }
```

### **Repository:**

```python
async def revoke_all_user_sessions(self, user_id: UUID) -> int:
    # SQL: UPDATE user_sessions SET revoked_at = NOW()
    #      WHERE user_id = ? AND revoked_at IS NULL

    stmt = update(UserSessionModel)\
        .where(UserSessionModel.user_id == user_id)\
        .values(revoked_at=datetime.utcnow())

    result = await self.session.execute(stmt)
    return result.rowcount
```

---

## ✅ **Estado:**

```
✅ Register: Implementado
✅ Login: Implementado
✅ Refresh: Implementado
✅ Logout: Implementado ⭐
✅ Get Me: Implementado
✅ Session Management: Completo
✅ Clean Architecture: 100%
```

---

**¡Sistema de autenticación completo!** 🔐✨

