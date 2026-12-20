#!/usr/bin/env python3
"""
Quick script to create missing geo_hex_features and hex_scores tables
"""

import psycopg2
from psycopg2 import sql
import sys

def create_missing_tables():
    """Create the missing tables directly using SQL"""
    try:
        # Connect to local PostgreSQL
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="location_intelligence",
            user="postgres",
            password="123456"
        )
        
        conn.autocommit = True
        cursor = conn.cursor()
        
        print("Creating missing tables...")
        
        # Create geo_hex_features table (without PostGIS for now)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS geo_hex_features (
                h3_id TEXT PRIMARY KEY,
                city TEXT NOT NULL,
                geom TEXT,
                pop_density INTEGER NOT NULL DEFAULT 0,
                income_proxy INTEGER NOT NULL DEFAULT 0,
                competitor_count INTEGER NOT NULL DEFAULT 0,
                accessibility_score FLOAT NOT NULL DEFAULT 0,
                risk_score FLOAT NOT NULL DEFAULT 0,
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)
        print("✓ geo_hex_features table created (without PostGIS geometry)")
        
        # Create hex_scores table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS hex_scores (
                id SERIAL PRIMARY KEY,
                h3_id TEXT REFERENCES geo_hex_features(h3_id) ON DELETE CASCADE,
                category TEXT NOT NULL,
                score FLOAT NOT NULL,
                factors JSONB DEFAULT '{}',
                confidence FLOAT NOT NULL DEFAULT 0.5,
                created_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(h3_id, category)
            )
        """)
        print("✓ hex_scores table created")
        
        # Create basic indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_geo_hex_city ON geo_hex_features(city)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_hex_scores_category ON hex_scores(category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_hex_scores_h3_id ON hex_scores(h3_id)")
        print("✓ Indexes created")
        
        # Verify tables exist
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('geo_hex_features', 'hex_scores')
            ORDER BY table_name
        """)
        
        tables = [row[0] for row in cursor.fetchall()]
        print(f"✓ Found tables: {tables}")
        
        cursor.close()
        conn.close()
        
        if 'geo_hex_features' in tables and 'hex_scores' in tables:
            print("✅ All required tables are now available!")
            return True
        else:
            print("❌ Some tables are still missing")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    try:
        success = create_missing_tables()
        if success:
            print("\n🎉 Database setup completed successfully!")
            print("Note: PostGIS extension not available, using TEXT for geometry column")
        else:
            print("\n💥 Database setup failed!")
            sys.exit(1)
    except Exception as e:
        print(f"💥 Unexpected error: {e}")
        sys.exit(1)