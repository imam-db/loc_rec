#!/usr/bin/env python3
"""
Create authentication tables manually without PostGIS dependency
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.config import settings

def create_auth_tables():
    """Create authentication tables manually"""
    
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
    
    # SQL to create authentication tables
    auth_tables_sql = """
    -- Create subscription tier enum
    CREATE TYPE subscription_tier AS ENUM ('free', 'pro', 'business', 'enterprise');
    
    -- Create users table
    CREATE TABLE IF NOT EXISTS users (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        email VARCHAR(255) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        full_name VARCHAR(255),
        phone VARCHAR(50),
        company VARCHAR(255),
        business_type VARCHAR(100),
        subscription_tier subscription_tier DEFAULT 'free',
        is_active BOOLEAN DEFAULT true,
        is_verified BOOLEAN DEFAULT false,
        api_quota_used INTEGER DEFAULT 0,
        api_quota_reset DATE DEFAULT CURRENT_DATE,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP WITH TIME ZONE
    );
    
    -- Create api_usage table
    CREATE TABLE IF NOT EXISTS api_usage (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id UUID REFERENCES users(id) ON DELETE SET NULL,
        endpoint VARCHAR(255) NOT NULL,
        lat VARCHAR(50),
        lon VARCHAR(50),
        category VARCHAR(100),
        response_time_ms INTEGER,
        success BOOLEAN DEFAULT true,
        error_code VARCHAR(100),
        ip_address INET,
        user_agent TEXT,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create indexes
    CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
    CREATE INDEX IF NOT EXISTS idx_users_subscription_tier ON users(subscription_tier);
    CREATE INDEX IF NOT EXISTS idx_api_usage_user_id ON api_usage(user_id);
    CREATE INDEX IF NOT EXISTS idx_api_usage_created_at ON api_usage(created_at);
    CREATE INDEX IF NOT EXISTS idx_api_usage_endpoint ON api_usage(endpoint);
    
    -- Create alembic version table if not exists
    CREATE TABLE IF NOT EXISTS alembic_version (
        version_num VARCHAR(32) NOT NULL,
        CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
    );
    
    -- Insert current migration version
    INSERT INTO alembic_version (version_num) VALUES ('c056265ae72e') 
    ON CONFLICT (version_num) DO NOTHING;
    """
    
    try:
        with engine.connect() as conn:
            # Execute each statement separately
            statements = [stmt.strip() for stmt in auth_tables_sql.split(';') if stmt.strip()]
            
            for statement in statements:
                if statement:
                    print(f"Executing: {statement[:50]}...")
                    conn.execute(text(statement))
            
            conn.commit()
            print("✅ Authentication tables created successfully!")
            
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=== Creating Authentication Tables ===")
    success = create_auth_tables()
    if success:
        print("Database setup complete!")
    else:
        print("Database setup failed!")
        sys.exit(1)