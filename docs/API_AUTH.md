# Authentication API Documentation

## Overview

Luppa uses **JWT (JSON Web Tokens)** for authentication with both access tokens and refresh tokens.

- **Access Tokens**: Short-lived (30 minutes), used for API requests
- **Refresh Tokens**: Long-lived (30 days), used to get new access tokens

## Authentication Endpoints

### Register a New User

**`POST /api/v1/auth/register`**

Create a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "full_name": "John Doe",
  "password": "securepassword123"
}
```

**Response:** `201 Created`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-10-18T10:30:00Z"
}
```

**Errors:**
- `400` - Email already registered

---

### Login

**`POST /api/v1/auth/login`**

Login and receive access and refresh tokens.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors:**
- `401` - Incorrect email or password
- `403` - Inactive user

**Usage:**

Include the access token in subsequent requests:
```
Authorization: Bearer <access_token>
```

---

### Refresh Token

**`POST /api/v1/auth/refresh`**

Get a new access token using a refresh token.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors:**
- `401` - Invalid or expired refresh token

---

### Logout

**`POST /api/v1/auth/logout`**

Logout and revoke all active sessions.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `204 No Content`

---

## User Management Endpoints

### Get Current User Profile

**`GET /api/v1/users/me`**

Get the authenticated user's profile.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-10-18T10:30:00Z"
}
```

---

### Update User Profile

**`PUT /api/v1/users/me`**

Update the authenticated user's profile.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "full_name": "Jane Doe",
  "email": "newemail@example.com"
}
```

**Response:** `200 OK`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "newemail@example.com",
  "full_name": "Jane Doe",
  "is_active": true,
  "created_at": "2025-10-18T10:30:00Z"
}
```

**Errors:**
- `400` - Email already registered

---

### Change Password

**`PATCH /api/v1/users/me/password`**

Change the authenticated user's password.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "current_password": "oldpassword123",
  "new_password": "newpassword456"
}
```

**Response:** `204 No Content`

**Errors:**
- `400` - Incorrect current password

---

### Delete Account

**`DELETE /api/v1/users/me`**

Delete the authenticated user's account.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `204 No Content`

⚠️ **Warning:** This action is irreversible and will delete all user data.

---

### Get User Sessions

**`GET /api/v1/users/me/sessions`**

Get all active and revoked sessions for the current user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "user_agent": "Mozilla/5.0...",
    "ip_address": "192.168.1.1",
    "created_at": "2025-10-18T10:30:00Z",
    "expires_at": "2025-11-17T10:30:00Z",
    "is_active": true
  }
]
```

---

## Authentication Flow

### 1. New User Registration

```mermaid
sequenceDiagram
    Client->>API: POST /auth/register
    API->>Database: Create user
    Database-->>API: User created
    API-->>Client: User profile
```

### 2. Login Flow

```mermaid
sequenceDiagram
    Client->>API: POST /auth/login
    API->>Database: Verify credentials
    Database-->>API: User found
    API->>API: Generate tokens
    API->>Database: Store session
    API-->>Client: access_token + refresh_token
```

### 3. Authenticated Request

```mermaid
sequenceDiagram
    Client->>API: GET /users/me (with token)
    API->>API: Verify token
    API->>Database: Get user
    Database-->>API: User data
    API-->>Client: User profile
```

### 4. Token Refresh

```mermaid
sequenceDiagram
    Client->>API: POST /auth/refresh
    API->>API: Verify refresh token
    API->>Database: Get user
    API->>API: Generate new tokens
    API-->>Client: New access_token + refresh_token
```

---

## Security Features

✅ **Password Hashing**: Bcrypt with automatic salt
✅ **JWT Tokens**: Secure token-based authentication
✅ **Token Expiration**: Access tokens expire in 30 minutes
✅ **Refresh Tokens**: Long-lived tokens for seamless UX
✅ **Session Tracking**: IP address and user agent logging
✅ **Session Revocation**: Logout revokes all sessions
✅ **Email Validation**: Pydantic email validation
✅ **Password Requirements**: Minimum 8 characters

---

## Error Responses

All authentication errors follow this format:

```json
{
  "detail": "Error message here"
}
```

Common HTTP status codes:
- `200` - Success
- `201` - Created
- `204` - No Content (success, no body)
- `400` - Bad Request (validation error)
- `401` - Unauthorized (invalid credentials)
- `403` - Forbidden (inactive user)
- `404` - Not Found

---

## Example Usage

### Complete Flow with cURL

```bash
# 1. Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "full_name": "John Doe",
    "password": "securepassword123"
  }'

# 2. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepassword123"
  }'

# Save the access_token from response

# 3. Get your profile
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer <access_token>"

# 4. Update your profile
curl -X PUT http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Updated Doe"
  }'

# 5. Change password
curl -X PATCH http://localhost:8000/api/v1/users/me/password \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "securepassword123",
    "new_password": "newsecurepassword456"
  }'

# 6. Logout
curl -X POST http://localhost:8000/api/v1/auth/logout \
  -H "Authorization: Bearer <access_token>"
```

---

## Best Practices

1. **Store tokens securely**: Never store tokens in localStorage (XSS risk)
2. **Use httpOnly cookies**: For production, consider httpOnly cookies
3. **Implement CSRF protection**: When using cookies
4. **Rotate refresh tokens**: After each use (optional)
5. **Monitor sessions**: Allow users to view/revoke sessions
6. **Rate limiting**: Implement rate limiting on auth endpoints
7. **HTTPS only**: Always use HTTPS in production
8. **Token revocation**: Implement token blacklist for immediate revocation

---

## Configuration

Configure authentication in `.env`:

```env
SECRET_KEY=your-secret-key-here-use-openssl-rand-hex-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure secret key:
```bash
openssl rand -hex 32
```

