#!/usr/bin/env python3
"""
Test authentication endpoints directly
"""

import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent))

import requests
import json

def test_register():
    """Test user registration"""
    url = "http://localhost:8000/api/v1/auth/register"
    data = {
        "email": "test@example.com",
        "password": "testpassword123",
        "full_name": "Test User",
        "phone": "081234567890",
        "company": "Test Company",
        "business_type": "restaurant"
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"Register Response Status: {response.status_code}")
        print(f"Register Response: {response.text}")
        return response.status_code == 201
    except Exception as e:
        print(f"Register Error: {e}")
        return False

def test_login():
    """Test user login"""
    url = "http://localhost:8000/api/v1/auth/login"
    data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"Login Response Status: {response.status_code}")
        print(f"Login Response: {response.text}")
        
        if response.status_code == 200:
            return response.json().get("access_token")
        return None
    except Exception as e:
        print(f"Login Error: {e}")
        return None

def test_protected_endpoint(token):
    """Test protected endpoint"""
    url = "http://localhost:8000/api/v1/auth/me"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(url, headers=headers)
        print(f"Protected Endpoint Status: {response.status_code}")
        print(f"Protected Endpoint Response: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Protected Endpoint Error: {e}")
        return False

if __name__ == "__main__":
    print("=== Testing Authentication Endpoints ===")
    
    # Test registration
    print("\n1. Testing Registration...")
    register_success = test_register()
    
    # Test login
    print("\n2. Testing Login...")
    token = test_login()
    
    # Test protected endpoint
    if token:
        print("\n3. Testing Protected Endpoint...")
        protected_success = test_protected_endpoint(token)
    else:
        print("\n3. Skipping protected endpoint test (no token)")
        protected_success = False
    
    print(f"\n=== Results ===")
    print(f"Registration: {'✅ Success' if register_success else '❌ Failed'}")
    print(f"Login: {'✅ Success' if token else '❌ Failed'}")
    print(f"Protected Endpoint: {'✅ Success' if protected_success else '❌ Failed'}")