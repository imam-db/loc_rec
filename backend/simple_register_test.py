#!/usr/bin/env python3
"""
Simple registration test
"""
import sys
import os
sys.path.append('/app')

from app.core.database import get_db
from app.models.user import User, SubscriptionTier
from app.core.security import get_password_hash
from datetime import date

def test_simple_registration():
    """Test simple user registration"""
    print("🔍 Testing simple user registration...")
    
    try:
        # Get database session
        db = next(get_db())
        
        # Create user directly
        hashed_password = get_password_hash("TestPassword123!")
        
        user = User(
            email="simple_test@example.com",
            password_hash=hashed_password,
            full_name="Simple Test User",
            phone="+6281234567890",
            company="Simple Company",
            business_type="restaurant",
            subscription_tier="free",  # Use string directly
            api_quota_used=0,
            api_quota_reset=date.today()
        )
        
        print(f"   Creating user: {user.email}")
        print(f"   Subscription tier: {user.subscription_tier}")
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        print(f"✅ User created successfully!")
        print(f"   User ID: {user.id}")
        print(f"   Email: {user.email}")
        
        # Clean up
        db.delete(user)
        db.commit()
        print("🗑️  Test user cleaned up")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_simple_registration()