# API Endpoints Reference

## Quick Reference

### Authentication Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/auth/register` | Register new user | ❌ |
| POST | `/api/v1/auth/login` | Login user | ❌ |
| POST | `/api/v1/auth/refresh` | Refresh access token | ❌ |
| POST | `/api/v1/auth/logout` | Logout user | ✅ |

### User Management Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/v1/users/me` | Get current user profile | ✅ |
| PUT | `/api/v1/users/me` | Update user profile | ✅ |
| PATCH | `/api/v1/users/me/password` | Change password | ✅ |
| DELETE | `/api/v1/users/me` | Delete account | ✅ |
| GET | `/api/v1/users/me/sessions` | Get user sessions | ✅ |

### Health & Utility
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/v1/health` | Health check | ❌ |
| GET | `/` | API root | ❌ |
| GET | `/docs` | Swagger UI | ❌ |
| GET | `/redoc` | ReDoc UI | ❌ |

---

## Detailed Documentation

- **[Authentication API](./API_AUTH.md)** - Complete auth flow, registration, login, token management
- **[Database Schema](./DATABASE.md)** - Database tables, relationships, and queries
- **[Schema Summary](./SCHEMA_SUMMARY.md)** - High-level overview of the data model

---

## Usage Examples

### 1. Register and Login Flow

```bash
# Step 1: Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "full_name": "John Doe",
    "password": "securepass123"
  }'

# Step 2: Login to get tokens
TOKEN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepass123"
  }')

# Extract access token
ACCESS_TOKEN=$(echo $TOKEN_RESPONSE | jq -r '.access_token')

# Step 3: Use the token to access protected endpoints
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 2. Update User Profile

```bash
curl -X PUT http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Jane Doe"
  }'
```

### 3. Change Password

```bash
curl -X PATCH http://localhost:8000/api/v1/users/me/password \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "securepass123",
    "new_password": "newsecurepass456"
  }'
```

### 4. Logout

```bash
curl -X POST http://localhost:8000/api/v1/auth/logout \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

---

## Response Formats

### Success Response (User)
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-10-18T10:30:00Z"
}
```

### Success Response (Token)
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Error Response
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Status Codes

| Code | Description |
|------|-------------|
| 200 | OK - Request successful |
| 201 | Created - Resource created successfully |
| 204 | No Content - Success, no response body |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Invalid credentials or token |
| 403 | Forbidden - User lacks permissions |
| 404 | Not Found - Resource not found |
| 422 | Unprocessable Entity - Validation error |
| 500 | Internal Server Error - Server error |

---

## Interactive Documentation

Once the server is running, access interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
  - Try out endpoints directly
  - See request/response schemas
  - Test authentication

- **ReDoc**: http://localhost:8000/redoc
  - Clean, readable documentation
  - Search functionality
  - Code examples

---

## Authentication Header Format

For all protected endpoints, include the access token in the Authorization header:

```
Authorization: Bearer <access_token>
```

Example:
```bash
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## Rate Limiting (Future)

Currently no rate limiting is implemented. Consider adding:

- `/auth/login`: 5 requests per minute per IP
- `/auth/register`: 3 requests per hour per IP
- Other endpoints: 100 requests per minute per user

---

## Versioning

Current API version: `v1`

All endpoints are prefixed with `/api/v1/`

Future versions will use `/api/v2/`, etc.

---

## CORS Configuration

CORS is currently configured to allow all origins (`*`) for development.

**Production configuration** should restrict origins:

```python
allow_origins=[
    "https://yourapp.com",
    "https://www.yourapp.com",
]
```

Configure in `.env`:
```env
CORS_ORIGINS=["https://yourapp.com"]
```

