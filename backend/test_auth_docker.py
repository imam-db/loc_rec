#!/usr/bin/env python3
"""
Test authentication endpoints with Docker setup
"""
import os
import sys
import time
import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 10

def wait_for_backend(max_attempts=30):
    """Wait for backend to be ready"""
    print("⏳ Waiting for backend to be ready...")
    for attempt in range(max_attempts):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            if response.status_code == 200:
                print("✅ Backend is ready!")
                return True
        except requests.exceptions.RequestException:
            pass
        
        print(f"   Attempt {attempt + 1}/{max_attempts}...")
        time.sleep(2)
    
    print("❌ Backend is not responding after waiting")
    return False

def test_health():
    """Test health endpoint"""
    print("\n🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
        if response.status_code == 200:
            print("✅ Health endpoint working")
            return True
        else:
            print(f"❌ Health endpoint returned {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health endpoint failed: {e}")
        return False

def test_registration():
    """Test user registration"""
    print("\n🔍 Testing user registration...")
    
    # Generate unique email
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    test_email = f"test_{timestamp}@example.com"
    
    registration_data = {
        "email": test_email,
        "password": "TestPassword123!",
        "full_name": "Test User Docker",
        "phone": "+6281234567890",
        "company": "Test Company Docker",
        "business_type": "restaurant"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/register",
            json=registration_data,
            headers={"Content-Type": "application/json"},
            timeout=TIMEOUT
        )
        
        print(f"📊 Registration status: {response.status_code}")
        
        if response.status_code == 201:
            user_data = response.json()
            print("✅ Registration successful!")
            print(f"   User ID: {user_data.get('id')}")
            print(f"   Email: {user_data.get('email')}")
            print(f"   Full Name: {user_data.get('full_name')}")
            return test_email, registration_data["password"]
        else:
            print(f"❌ Registration failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {json.dumps(error_data, indent=2)}")
            except:
                print(f"   Raw response: {response.text}")
            return None, None
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return None, None

def test_login(email, password):
    """Test user login"""
    print(f"\n🔍 Testing login for: {email}")
    
    login_data = {
        "email": email,
        "password": password
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"},
            timeout=TIMEOUT
        )
        
        print(f"📊 Login status: {response.status_code}")
        
        if response.status_code == 200:
            login_response = response.json()
            print("✅ Login successful!")
            print(f"   Access Token: {login_response.get('access_token', 'N/A')[:50]}...")
            print(f"   Token Type: {login_response.get('token_type')}")
            
            user_data = login_response.get('user', {})
            print(f"   User ID: {user_data.get('id')}")
            print(f"   Email: {user_data.get('email')}")
            print(f"   Subscription: {user_data.get('subscription_tier')}")
            
            return login_response.get('access_token')
        else:
            print(f"❌ Login failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {json.dumps(error_data, indent=2)}")
            except:
                print(f"   Raw response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def test_protected_endpoint(access_token):
    """Test protected endpoint access"""
    print(f"\n🔍 Testing protected endpoint...")
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/v1/auth/me",
            headers=headers,
            timeout=TIMEOUT
        )
        
        print(f"📊 Protected endpoint status: {response.status_code}")
        
        if response.status_code == 200:
            user_data = response.json()
            print("✅ Protected endpoint access successful!")
            print(f"   User ID: {user_data.get('id')}")
            print(f"   Email: {user_data.get('email')}")
            print(f"   Active: {user_data.get('is_active')}")
            print(f"   Verified: {user_data.get('is_verified')}")
            return True
        else:
            print(f"❌ Protected endpoint access failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {json.dumps(error_data, indent=2)}")
            except:
                print(f"   Raw response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Protected endpoint error: {e}")
        return False

def test_api_docs():
    """Test API documentation endpoint"""
    print(f"\n🔍 Testing API documentation...")
    
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=TIMEOUT)
        if response.status_code == 200:
            print("✅ API documentation accessible")
            return True
        else:
            print(f"❌ API docs returned {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API docs error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting Docker Authentication Tests...")
    print(f"🎯 Target URL: {BASE_URL}")
    
    # Wait for backend to be ready
    if not wait_for_backend():
        print("\n❌ Backend is not ready. Please check Docker containers:")
        print("   docker-compose -f docker-compose.dev.yml ps")
        print("   docker-compose -f docker-compose.dev.yml logs backend")
        return False
    
    # Test 1: Health endpoint
    if not test_health():
        print("\n❌ Health check failed")
        return False
    
    # Test 2: API documentation
    if not test_api_docs():
        print("\n⚠️  API docs not accessible (this might be OK)")
    
    # Test 3: Registration
    email, password = test_registration()
    if not email:
        print("\n❌ Registration failed. Check backend logs:")
        print("   docker-compose -f docker-compose.dev.yml logs backend")
        return False
    
    # Test 4: Login
    access_token = test_login(email, password)
    if not access_token:
        print("\n❌ Login failed")
        return False
    
    # Test 5: Protected endpoint
    if not test_protected_endpoint(access_token):
        print("\n❌ Protected endpoint access failed")
        return False
    
    print("\n🎉 All authentication tests passed!")
    print(f"\n✅ Test user created: {email}")
    print("   Password: TestPassword123!")
    print("\n📝 You can now test the frontend at: http://localhost:3000")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n🔧 Troubleshooting tips:")
        print("   1. Check if containers are running: docker-compose -f docker-compose.dev.yml ps")
        print("   2. Check backend logs: docker-compose -f docker-compose.dev.yml logs backend")
        print("   3. Check database connection: docker-compose -f docker-compose.dev.yml exec postgres pg_isready")
        print("   4. Restart containers: docker-compose -f docker-compose.dev.yml restart")
        sys.exit(1)