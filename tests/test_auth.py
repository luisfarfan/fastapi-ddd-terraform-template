"""Tests for authentication endpoints."""

import pytest
from fastapi.testclient import TestClient

from myproject.api.main import app

client = TestClient(app)


def test_register_user() -> None:
    """Test user registration."""
    user_data = {
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "testpassword123",
    }
    
    response = client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["full_name"] == user_data["full_name"]
    assert "id" in data
    assert "password" not in data


def test_register_duplicate_email() -> None:
    """Test registration with duplicate email."""
    user_data = {
        "email": "duplicate@example.com",
        "full_name": "Test User",
        "password": "testpassword123",
    }
    
    # First registration should succeed
    response1 = client.post("/api/v1/auth/register", json=user_data)
    assert response1.status_code == 201
    
    # Second registration with same email should fail
    response2 = client.post("/api/v1/auth/register", json=user_data)
    assert response2.status_code == 400
    assert "already registered" in response2.json()["detail"].lower()


def test_login() -> None:
    """Test user login."""
    # First register a user
    register_data = {
        "email": "login@example.com",
        "full_name": "Login User",
        "password": "loginpassword123",
    }
    client.post("/api/v1/auth/register", json=register_data)
    
    # Then try to login
    login_data = {
        "email": "login@example.com",
        "password": "loginpassword123",
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials() -> None:
    """Test login with invalid credentials."""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "wrongpassword",
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 401


def test_get_current_user() -> None:
    """Test getting current user profile."""
    # Register and login
    register_data = {
        "email": "profile@example.com",
        "full_name": "Profile User",
        "password": "profilepassword123",
    }
    client.post("/api/v1/auth/register", json=register_data)
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "profile@example.com", "password": "profilepassword123"},
    )
    token = login_response.json()["access_token"]
    
    # Get profile
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "profile@example.com"
    assert data["full_name"] == "Profile User"


def test_update_user_profile() -> None:
    """Test updating user profile."""
    # Register and login
    register_data = {
        "email": "update@example.com",
        "full_name": "Update User",
        "password": "updatepassword123",
    }
    client.post("/api/v1/auth/register", json=register_data)
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "update@example.com", "password": "updatepassword123"},
    )
    token = login_response.json()["access_token"]
    
    # Update profile
    update_data = {"full_name": "Updated Name"}
    response = client.put(
        "/api/v1/users/me",
        json=update_data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"


def test_change_password() -> None:
    """Test changing user password."""
    # Register and login
    register_data = {
        "email": "changepass@example.com",
        "full_name": "Change Pass User",
        "password": "oldpassword123",
    }
    client.post("/api/v1/auth/register", json=register_data)
    
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "changepass@example.com", "password": "oldpassword123"},
    )
    token = login_response.json()["access_token"]
    
    # Change password
    password_data = {
        "current_password": "oldpassword123",
        "new_password": "newpassword123",
    }
    response = client.patch(
        "/api/v1/users/me/password",
        json=password_data,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 204
    
    # Try to login with new password
    new_login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "changepass@example.com", "password": "newpassword123"},
    )
    assert new_login_response.status_code == 200


def test_unauthorized_access() -> None:
    """Test accessing protected endpoint without token."""
    response = client.get("/api/v1/users/me")
    assert response.status_code == 403  # No auth header

