#!/usr/bin/env python3
"""
Test database connection and check if tables exist
"""

import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from app.core.config import settings

def test_database_connection():
    """Test database connection and check tables"""
    try:
        print(f"Testing connection to: {settings.SQLALCHEMY_DATABASE_URI}")
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        
        with engine.connect() as conn:
            # Test basic connection
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"✅ PostgreSQL connection successful!")
            print(f"   Version: {version}")
            
        # Use separate connection for each query to avoid transaction issues
        with engine.connect() as conn:
            # Check if PostGIS is available
            try:
                result = conn.execute(text("SELECT PostGIS_Version()"))
                postgis_version = result.fetchone()[0]
                print(f"✅ PostGIS available: {postgis_version}")
            except Exception as e:
                print(f"❌ PostGIS not available: {e}")
                # Continue without PostGIS for now
            
        with engine.connect() as conn:
            # Check if user tables exist
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('users', 'api_usage')
                ORDER BY table_name
            """))
            
            tables = [row[0] for row in result.fetchall()]
            if tables:
                print(f"✅ User tables found: {', '.join(tables)}")
            else:
                print("❌ User tables not found! Need to run migrations.")
            
        with engine.connect() as conn:
            # Check if subscription tier enum exists
            result = conn.execute(text("""
                SELECT 1 FROM pg_type WHERE typname = 'subscriptiontier'
            """))
            
            if result.fetchone():
                print("✅ SubscriptionTier enum exists")
            else:
                print("❌ SubscriptionTier enum not found!")
            
            return True
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    print("=== Database Connection Test ===")
    success = test_database_connection()
    if not success:
        sys.exit(1)
    print("=== Test completed ===")