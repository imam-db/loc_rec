#!/usr/bin/env python3
"""
Create authentication tables and enum if they don't exist
"""

import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from app.core.config import settings

def create_auth_tables():
    """Create authentication tables and enum"""
    try:
        print(f"Connecting to: {settings.SQLALCHEMY_DATABASE_URI}")
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        
        with engine.connect() as conn:
            # Create subscription tier enum if it doesn't exist
            print("Creating SubscriptionTier enum...")
            conn.execute(text("""
                DO $$ BEGIN
                    CREATE TYPE subscriptiontier AS ENUM ('free', 'pro', 'business', 'enterprise');
                EXCEPTION
                    WHEN duplicate_object THEN null;
                END $$;
            """))
            conn.commit()
            print("✅ SubscriptionTier enum created/exists")
            
            # Create users table if it doesn't exist
            print("Creating users table...")
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS users (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    full_name VARCHAR(255),
                    subscription_tier subscriptiontier DEFAULT 'free' NOT NULL,
                    api_quota_used INTEGER DEFAULT 0 NOT NULL,
                    api_quota_reset DATE DEFAULT CURRENT_DATE NOT NULL,
                    is_active BOOLEAN DEFAULT true NOT NULL,
                    is_verified BOOLEAN DEFAULT false NOT NULL,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
                    last_login TIMESTAMP WITH TIME ZONE,
                    phone VARCHAR(20),
                    company VARCHAR(255),
                    business_type VARCHAR(100)
                );
            """))
            conn.commit()
            print("✅ Users table created/exists")
            
            # Create api_usage table if it doesn't exist
            print("Creating api_usage table...")
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS api_usage (
                    id SERIAL PRIMARY KEY,
                    user_id UUID,
                    endpoint VARCHAR(255) NOT NULL,
                    lat VARCHAR(20),
                    lon VARCHAR(20),
                    category VARCHAR(100),
                    response_time_ms INTEGER,
                    success BOOLEAN DEFAULT true NOT NULL,
                    error_code VARCHAR(50),
                    ip_address VARCHAR(45),
                    user_agent TEXT,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
                );
            """))
            conn.commit()
            print("✅ API usage table created/exists")
            
            # Create indexes
            print("Creating indexes...")
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_users_id ON users(id);"))
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users(email);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_api_usage_id ON api_usage(id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_api_usage_user_id ON api_usage(user_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_api_usage_endpoint ON api_usage(endpoint);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_api_usage_user_date ON api_usage(user_id, created_at);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_api_usage_endpoint_date ON api_usage(endpoint, created_at);"))
            conn.commit()
            print("✅ Indexes created/exist")
            
            return True
            
    except Exception as e:
        print(f"❌ Error creating auth tables: {e}")
        return False

if __name__ == "__main__":
    print("=== Creating Authentication Tables ===")
    success = create_auth_tables()
    if success:
        print("=== Authentication tables setup completed! ===")
    else:
        sys.exit(1)