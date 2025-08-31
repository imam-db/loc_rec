import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import User, SubscriptionTier
from app.services.auth import AuthService
from app.schemas.user import UserCreate


def test_user_registration(client: TestClient, db: Session):
    """Test user registration endpoint"""
    user_data = {
        "email": "test@example.com",
        "password": "TestPassword123",
        "full_name": "Test User",
        "company": "Test Company"
    }
    
    response = client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["full_name"] == user_data["full_name"]
    assert data["subscription_tier"] == "free"
    assert "id" in data


def test_user_login(client: TestClient, db: Session):
    """Test user login endpoint"""
    # Create a test user first
    user_create = UserCreate(
        email="login@example.com",
        password="TestPassword123",
        full_name="Login Test"
    )
    user = AuthService.create_user(db, user_create)
    
    # Test login
    login_data = {
        "email": "login@example.com",
        "password": "TestPassword123"
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user" in data
    assert data["user"]["email"] == login_data["email"]


def test_invalid_login(client: TestClient, db: Session):
    """Test login with invalid credentials"""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "WrongPassword"
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 401


def test_get_current_user(client: TestClient, db: Session):
    """Test getting current user profile"""
    # Create and login user
    user_create = UserCreate(
        email="profile@example.com",
        password="TestPassword123",
        full_name="Profile Test"
    )
    user = AuthService.create_user(db, user_create)
    
    # Login to get token
    login_data = {
        "email": "profile@example.com",
        "password": "TestPassword123"
    }
    
    login_response = client.post("/api/v1/auth/login", json=login_data)
    token = login_response.json()["access_token"]
    
    # Get profile
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/v1/auth/me", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "profile@example.com"
    assert data["quota_limit"] == 5  # Free tier limit
    assert data["quota_remaining"] == 5


def test_quota_info(client: TestClient, db: Session):
    """Test getting quota information"""
    # Create and login user
    user_create = UserCreate(
        email="quota@example.com",
        password="TestPassword123"
    )
    user = AuthService.create_user(db, user_create)
    
    # Login to get token
    login_data = {
        "email": "quota@example.com",
        "password": "TestPassword123"
    }
    
    login_response = client.post("/api/v1/auth/login", json=login_data)
    token = login_response.json()["access_token"]
    
    # Get quota info
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/v1/auth/quota", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["current_usage"] == 0
    assert data["quota_limit"] == 5
    assert data["quota_remaining"] == 5
    assert data["subscription_tier"] == "free"


def test_protected_endpoint_without_token(client: TestClient):
    """Test accessing protected endpoint without token"""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_protected_endpoint_with_invalid_token(client: TestClient):
    """Test accessing protected endpoint with invalid token"""
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401


def test_user_profile_update(client: TestClient, db: Session):
    """Test updating user profile"""
    # Create and login user
    user_create = UserCreate(
        email="update@example.com",
        password="TestPassword123",
        full_name="Update Test"
    )
    user = AuthService.create_user(db, user_create)
    
    # Login to get token
    login_data = {
        "email": "update@example.com",
        "password": "TestPassword123"
    }
    
    login_response = client.post("/api/v1/auth/login", json=login_data)
    token = login_response.json()["access_token"]
    
    # Update profile
    update_data = {
        "full_name": "Updated Name",
        "company": "New Company",
        "business_type": "coffee_shop"
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    response = client.put("/api/v1/users/profile", json=update_data, headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["company"] == "New Company"
    assert data["business_type"] == "coffee_shop"


def test_password_update(client: TestClient, db: Session):
    """Test updating user password"""
    # Create and login user
    user_create = UserCreate(
        email="password@example.com",
        password="OldPassword123"
    )
    user = AuthService.create_user(db, user_create)
    
    # Login to get token
    login_data = {
        "email": "password@example.com",
        "password": "OldPassword123"
    }
    
    login_response = client.post("/api/v1/auth/login", json=login_data)
    token = login_response.json()["access_token"]
    
    # Update password
    password_data = {
        "current_password": "OldPassword123",
        "new_password": "NewPassword123"
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    response = client.put("/api/v1/users/password", json=password_data, headers=headers)
    
    assert response.status_code == 200
    
    # Test login with new password
    new_login_data = {
        "email": "password@example.com",
        "password": "NewPassword123"
    }
    
    new_login_response = client.post("/api/v1/auth/login", json=new_login_data)
    assert new_login_response.status_code == 200


def test_password_update_wrong_current(client: TestClient, db: Session):
    """Test updating password with wrong current password"""
    # Create and login user
    user_create = UserCreate(
        email="wrongpass@example.com",
        password="CorrectPassword123"
    )
    user = AuthService.create_user(db, user_create)
    
    # Login to get token
    login_data = {
        "email": "wrongpass@example.com",
        "password": "CorrectPassword123"
    }
    
    login_response = client.post("/api/v1/auth/login", json=login_data)
    token = login_response.json()["access_token"]
    
    # Try to update with wrong current password
    password_data = {
        "current_password": "WrongPassword123",
        "new_password": "NewPassword123"
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    response = client.put("/api/v1/users/password", json=password_data, headers=headers)
    
    assert response.status_code == 400