#!/usr/bin/env python3
"""
Debug authentication issues
"""
import sys
import os
sys.path.append('/app')

from app.core.database import get_db
from app.services.auth import AuthService
from app.schemas.user import UserCreate
from app.core.security import get_password_hash, verify_password

def test_password_hashing():
    """Test password hashing functionality"""
    print("🔍 Testing password hashing...")
    
    try:
        test_password = "TestPassword123!"
        print(f"   Original password: {test_password}")
        
        # Test hashing
        hashed = get_password_hash(test_password)
        print(f"   Hashed password: {hashed[:50]}...")
        
        # Test verification
        is_valid = verify_password(test_password, hashed)
        print(f"   Verification result: {is_valid}")
        
        if is_valid:
            print("✅ Password hashing works correctly")
            return True
        else:
            print("❌ Password verification failed")
            return False
            
    except Exception as e:
        print(f"❌ Password hashing error: {e}")
        return False

def test_user_creation():
    """Test user creation"""
    print("\n🔍 Testing user creation...")
    
    try:
        # Get database session
        db = next(get_db())
        
        # Create test user data
        user_data = UserCreate(
            email="debug_test@example.com",
            password="TestPassword123!",
            full_name="Debug Test User",
            phone="+6281234567890",
            company="Debug Company",
            business_type="restaurant"
        )
        
        print(f"   Creating user: {user_data.email}")
        
        # Try to create user
        user = AuthService.create_user(db, user_data)
        print(f"✅ User created successfully!")
        print(f"   User ID: {user.id}")
        print(f"   Email: {user.email}")
        print(f"   Full Name: {user.full_name}")
        
        # Clean up - delete test user
        db.delete(user)
        db.commit()
        print("🗑️  Test user cleaned up")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ User creation error: {e}")
        print(f"   Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_database_connection():
    """Test database connection"""
    print("🔍 Testing database connection...")
    
    try:
        db = next(get_db())
        
        # Test basic query
        from app.models.user import User
        user_count = db.query(User).count()
        print(f"✅ Database connection successful!")
        print(f"   Current users count: {user_count}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False

def main():
    """Main debug function"""
    print("🚀 Starting authentication debug...\n")
    
    # Test 1: Database connection
    if not test_database_connection():
        return
    
    # Test 2: Password hashing
    if not test_password_hashing():
        return
    
    # Test 3: User creation
    if not test_user_creation():
        return
    
    print("\n🎉 All authentication debug tests passed!")

if __name__ == "__main__":
    main()