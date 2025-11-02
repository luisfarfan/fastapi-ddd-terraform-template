# API Documentation

## Base URL

```
http://localhost:8000
```

## Endpoints

### Health Check

#### `GET /api/v1/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-10-18T10:30:00Z",
  "service": "myproject.api"
}
```

---

### Items

#### `POST /api/v1/items`

Create a new item.

**Request Body:**
```json
{
  "name": "Example Item",
  "description": "An example item description",
  "price": 29.99,
  "is_available": true
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "name": "Example Item",
  "description": "An example item description",
  "price": 29.99,
  "is_available": true
}
```

---

#### `GET /api/v1/items`

List all items with pagination.

**Query Parameters:**
- `skip` (optional): Number of items to skip (default: 0)
- `limit` (optional): Maximum items to return (default: 100)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "Example Item",
    "description": "An example item description",
    "price": 29.99,
    "is_available": true
  }
]
```

---

#### `GET /api/v1/items/{item_id}`

Get a specific item by ID.

**Response:** `200 OK`
```json
{
  "id": 1,
  "name": "Example Item",
  "description": "An example item description",
  "price": 29.99,
  "is_available": true
}
```

**Error Response:** `404 Not Found`
```json
{
  "detail": "Item with id 999 not found"
}
```

---

#### `PUT /api/v1/items/{item_id}`

Update an existing item.

**Request Body:**
```json
{
  "name": "Updated Name",
  "price": 39.99
}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "name": "Updated Name",
  "description": "An example item description",
  "price": 39.99,
  "is_available": true
}
```

---

#### `DELETE /api/v1/items/{item_id}`

Delete an item.

**Response:** `204 No Content`

---

## Interactive Documentation

Once the server is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation where you can test endpoints directly.

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message here"
}
```

Common HTTP status codes:
- `400` - Bad Request (validation error)
- `404` - Not Found
- `422` - Unprocessable Entity (validation error)
- `500` - Internal Server Error

