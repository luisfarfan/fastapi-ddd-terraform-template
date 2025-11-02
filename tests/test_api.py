"""Tests for the API."""

import pytest
from fastapi.testclient import TestClient

from myproject.api.main import app

client = TestClient(app)


def test_root_endpoint() -> None:
    """Test the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()
    assert response.json()["docs"] == "/docs"


def test_health_check() -> None:
    """Test the health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert data["service"] == "myproject.api"


def test_create_item() -> None:
    """Test creating an item."""
    item_data = {
        "name": "Test Item",
        "description": "A test item",
        "price": 19.99,
        "is_available": True,
    }
    response = client.post("/api/v1/items", json=item_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == item_data["name"]
    assert data["price"] == item_data["price"]
    assert "id" in data


def test_get_item() -> None:
    """Test getting an item."""
    # First create an item
    item_data = {
        "name": "Get Test Item",
        "description": "Item to retrieve",
        "price": 29.99,
    }
    create_response = client.post("/api/v1/items", json=item_data)
    item_id = create_response.json()["id"]
    
    # Now get it
    response = client.get(f"/api/v1/items/{item_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == item_id
    assert data["name"] == item_data["name"]


def test_get_nonexistent_item() -> None:
    """Test getting a non-existent item."""
    response = client.get("/api/v1/items/99999")
    assert response.status_code == 404


def test_list_items() -> None:
    """Test listing items."""
    response = client.get("/api/v1/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_update_item() -> None:
    """Test updating an item."""
    # Create an item first
    item_data = {
        "name": "Original Name",
        "description": "Original description",
        "price": 39.99,
    }
    create_response = client.post("/api/v1/items", json=item_data)
    item_id = create_response.json()["id"]
    
    # Update it
    update_data = {"name": "Updated Name", "price": 49.99}
    response = client.put(f"/api/v1/items/{item_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == update_data["name"]
    assert data["price"] == update_data["price"]


def test_delete_item() -> None:
    """Test deleting an item."""
    # Create an item first
    item_data = {"name": "To Delete", "price": 9.99}
    create_response = client.post("/api/v1/items", json=item_data)
    item_id = create_response.json()["id"]
    
    # Delete it
    response = client.delete(f"/api/v1/items/{item_id}")
    assert response.status_code == 204
    
    # Verify it's gone
    get_response = client.get(f"/api/v1/items/{item_id}")
    assert get_response.status_code == 404


def test_item_validation() -> None:
    """Test item validation."""
    # Test with invalid price
    invalid_item = {"name": "Invalid", "price": -10}
    response = client.post("/api/v1/items", json=invalid_item)
    assert response.status_code == 422
    
    # Test with missing required field
    incomplete_item = {"name": "Incomplete"}
    response = client.post("/api/v1/items", json=incomplete_item)
    assert response.status_code == 422

