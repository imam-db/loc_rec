#!/usr/bin/env python3
"""
Database initialization script for Location Intelligence MVP

This script:
1. Creates the database if it doesn't exist
2. Enables PostGIS extension
3. Runs Alembic migrations to create tables and indexes
4. Optionally loads initial dummy data

Usage:
    python scripts/init_db.py [--load-dummy-data]
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

import asyncpg
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from sqlalchemy import create_engine, text
from alembic.config import Config
from alembic import command

from app.core.config import settings


async def create_database_if_not_exists():
    """Create the database if it doesn't exist"""
    # Parse database URL to get connection parameters
    db_url = str(settings.SQLALCHEMY_DATABASE_URI)
    
    # Extract database name from URL
    db_name = settings.POSTGRES_DB
    
    # Connect to postgres database to create our target database
    postgres_url = db_url.replace(f"/{db_name}", "/postgres")
    
    try:
        # Use psycopg2 for database creation (simpler than asyncpg for this)
        conn = psycopg2.connect(
            host=settings.POSTGRES_SERVER,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(
            "SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
            (db_name,)
        )
        
        if not cursor.fetchone():
            print(f"Creating database '{db_name}'...")
            cursor.execute(f'CREATE DATABASE "{db_name}"')
            print(f"Database '{db_name}' created successfully!")
        else:
            print(f"Database '{db_name}' already exists.")
        
        cursor.close()
        conn.close()
        
    except psycopg2.Error as e:
        print(f"Error creating database: {e}")
        return False
    
    return True


def enable_postgis_extension():
    """Enable PostGIS extension in the target database"""
    try:
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        
        with engine.connect() as conn:
            # Enable PostGIS extension
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
            conn.commit()
            print("PostGIS extension enabled successfully!")
            
    except Exception as e:
        print(f"Error enabling PostGIS extension: {e}")
        return False
    
    return True


def run_migrations():
    """Run Alembic migrations to create tables and indexes"""
    try:
        # Get the directory containing this script
        script_dir = Path(__file__).parent.parent
        alembic_cfg = Config(script_dir / "alembic.ini")
        
        # Set the script location relative to the backend directory
        alembic_cfg.set_main_option("script_location", str(script_dir / "alembic"))
        
        print("Running database migrations...")
        command.upgrade(alembic_cfg, "head")
        print("Migrations completed successfully!")
        
    except Exception as e:
        print(f"Error running migrations: {e}")
        return False
    
    return True


def verify_database_setup():
    """Verify that the database is set up correctly"""
    try:
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        
        with engine.connect() as conn:
            # Check if PostGIS is available
            result = conn.execute(text("SELECT PostGIS_Version()"))
            postgis_version = result.fetchone()[0]
            print(f"PostGIS version: {postgis_version}")
            
            # Check if our tables exist
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('geo_hex_features', 'hex_scores')
                ORDER BY table_name
            """))
            
            tables = [row[0] for row in result.fetchall()]
            print(f"Created tables: {', '.join(tables)}")
            
            # Check spatial indexes
            result = conn.execute(text("""
                SELECT indexname 
                FROM pg_indexes 
                WHERE tablename IN ('geo_hex_features', 'hex_scores')
                AND indexname LIKE 'idx_%'
                ORDER BY indexname
            """))
            
            indexes = [row[0] for row in result.fetchall()]
            print(f"Created indexes: {', '.join(indexes)}")
            
    except Exception as e:
        print(f"Error verifying database setup: {e}")
        return False
    
    return True


async def main():
    """Main initialization function"""
    print("=== Location Intelligence Database Initialization ===")
    print(f"Database: {settings.POSTGRES_DB}")
    print(f"Host: {settings.POSTGRES_SERVER}")
    print(f"User: {settings.POSTGRES_USER}")
    print()
    
    # Step 1: Create database if needed
    if not await create_database_if_not_exists():
        print("Failed to create database. Exiting.")
        sys.exit(1)
    
    # Step 2: Enable PostGIS extension
    if not enable_postgis_extension():
        print("Failed to enable PostGIS extension. Exiting.")
        sys.exit(1)
    
    # Step 3: Run migrations
    if not run_migrations():
        print("Failed to run migrations. Exiting.")
        sys.exit(1)
    
    # Step 4: Verify setup
    if not verify_database_setup():
        print("Database verification failed. Exiting.")
        sys.exit(1)
    
    print("\n=== Database initialization completed successfully! ===")
    print("You can now:")
    print("1. Generate dummy data using: python scripts/generate_dummy_data.py")
    print("2. Start the FastAPI server using: uvicorn app.main:app --reload")


if __name__ == "__main__":
    asyncio.run(main())