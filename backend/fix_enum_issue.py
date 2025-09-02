#!/usr/bin/env python3
"""
Fix enum issue by recreating the enum with correct values
"""
import sys
import os
sys.path.append('/app')

from sqlalchemy import create_engine, text
from app.core.config import settings

def fix_enum_issue():
    """Fix the subscription tier enum issue"""
    print("🔧 Fixing subscription tier enum...")
    
    try:
        engine = create_engine(settings.DATABASE_URL)
        
        with engine.connect() as conn:
            # Drop existing enum and recreate
            print("   Dropping existing enum...")
            conn.execute(text("DROP TYPE IF EXISTS subscriptiontier CASCADE;"))
            
            print("   Creating new enum with correct values...")
            conn.execute(text("""
                CREATE TYPE subscriptiontier AS ENUM ('free', 'pro', 'business', 'enterprise');
            """))
            
            # Recreate users table with correct enum
            print("   Updating users table...")
            conn.execute(text("""
                ALTER TABLE users 
                ALTER COLUMN subscription_tier TYPE subscriptiontier 
                USING subscription_tier::text::subscriptiontier;
            """))
            
            conn.commit()
            print("✅ Enum issue fixed!")
            
    except Exception as e:
        print(f"❌ Error fixing enum: {e}")
        return False
    
    return True

if __name__ == "__main__":
    fix_enum_issue()