#!/usr/bin/env python3
"""
Simple database connection test
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

import psycopg2
from app.core.config import settings

def test_db_connection():
    """Test basic database connection"""
    try:
        # Test connection
        conn = psycopg2.connect(
            host=settings.POSTGRES_SERVER,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database=settings.POSTGRES_DB,
            port=settings.POSTGRES_PORT
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT version()")
        version = cursor.fetchone()
        print(f"✓ Database connection successful!")
        print(f"✓ PostgreSQL version: {version[0]}")
        
        # Check if tables exist
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name
        """)
        
        tables = [row[0] for row in cursor.fetchall()]
        print(f"✓ Available tables: {tables}")
        
        # Check specifically for our tables
        if 'geo_hex_features' in tables:
            cursor.execute("SELECT COUNT(*) FROM geo_hex_features")
            count = cursor.fetchone()[0]
            print(f"✓ geo_hex_features table exists with {count} records")
        else:
            print("✗ geo_hex_features table missing")
            
        if 'hex_scores' in tables:
            cursor.execute("SELECT COUNT(*) FROM hex_scores")
            count = cursor.fetchone()[0]
            print(f"✓ hex_scores table exists with {count} records")
        else:
            print("✗ hex_scores table missing")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing database connection...")
    print(f"Host: {settings.POSTGRES_SERVER}")
    print(f"Port: {settings.POSTGRES_PORT}")
    print(f"Database: {settings.POSTGRES_DB}")
    print(f"User: {settings.POSTGRES_USER}")
    print()
    
    success = test_db_connection()
    if not success:
        sys.exit(1)