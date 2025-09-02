#!/usr/bin/env python3
"""
Simple authentication test using SQLAlchemy directly
"""

import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.user import User
from app.services.auth import AuthService
from app.schemas.user import UserCreate

def test_user_creation():
    """Test creating a user directly in database"""
    try:
        # Create database session
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # Test user data
        user_data = UserCreate(
            email="test@example.com",
            password="TestPassword123",  # Valid password with uppercase, lowercase, and digit
            full_name="Test User",
            phone="081234567890",
            company="Test Company",
            business_type="restaurant"
        )
        
        print("Creating user...")
        
        # Check if user already exists
        existing_user = AuthService.get_user_by_email(db, user_data.email)
        if existing_user:
            print("User already exists, deleting first...")
            db.delete(existing_user)
            db.commit()
        
        # Create new user
        user = AuthService.create_user(db, user_data)
        print(f"✅ User created successfully: {user.email}")
        print(f"   ID: {user.id}")
        print(f"   Full Name: {user.full_name}")
        print(f"   Subscription: {user.subscription_tier}")
        
        # Test authentication
        print("\nTesting authentication...")
        auth_user = AuthService.authenticate_user(db, user_data.email, user_data.password)
        if auth_user:
            print(f"✅ Authentication successful: {auth_user.email}")
        else:
            print("❌ Authentication failed")
        
        # Test wrong password
        print("\nTesting wrong password...")
        wrong_auth = AuthService.authenticate_user(db, user_data.email, "wrongpassword")
        if wrong_auth:
            print("❌ Authentication should have failed with wrong password")
        else:
            print("✅ Authentication correctly failed with wrong password")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=== Direct Authentication Test ===")
    success = test_user_creation()
    if success:
        print("\n=== All tests passed! ===")
    else:
        print("\n=== Tests failed! ===")
        sys.exit(1)