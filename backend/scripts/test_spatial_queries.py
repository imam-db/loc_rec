#!/usr/bin/env python3
"""
Test script for spatial database functionality

This script tests:
1. Database connection
2. PostGIS functionality
3. Spatial queries on H3 hexagons
4. Performance of spatial indexes

Usage:
    python scripts/test_spatial_queries.py
"""

import sys
import time
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models.geo import GeoHexFeature, HexScore


def test_database_connection():
    """Test basic database connection"""
    print("Testing database connection...")
    
    try:
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"✓ Connected to PostgreSQL: {version.split(',')[0]}")
            return True
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False


def test_postgis_functionality():
    """Test PostGIS extension functionality"""
    print("\nTesting PostGIS functionality...")
    
    try:
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        with engine.connect() as conn:
            # Test PostGIS version
            result = conn.execute(text("SELECT PostGIS_Version()"))
            postgis_version = result.fetchone()[0]
            print(f"✓ PostGIS version: {postgis_version}")
            
            # Test spatial functions
            result = conn.execute(text("""
                SELECT ST_AsText(ST_GeomFromText('POINT(112.7 -7.3)', 4326))
            """))
            point_wkt = result.fetchone()[0]
            print(f"✓ Spatial functions working: {point_wkt}")
            
            return True
    except Exception as e:
        print(f"✗ PostGIS functionality test failed: {e}")
        return False


def test_table_structure():
    """Test that our tables exist and have correct structure"""
    print("\nTesting table structure...")
    
    try:
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # Test geo_hex_features table
        hex_count = db.query(GeoHexFeature).count()
        print(f"✓ geo_hex_features table exists with {hex_count} records")
        
        # Test hex_scores table
        score_count = db.query(HexScore).count()
        print(f"✓ hex_scores table exists with {score_count} records")
        
        if hex_count > 0:
            # Test a sample record
            sample_hex = db.query(GeoHexFeature).first()
            print(f"✓ Sample hex: {sample_hex.h3_id} in {sample_hex.city}")
            print(f"  Population density: {sample_hex.pop_density}")
            print(f"  Income proxy: Rp {sample_hex.income_proxy:,}")
        
        if score_count > 0:
            # Test a sample score
            sample_score = db.query(HexScore).first()
            print(f"✓ Sample score: {sample_score.category} = {sample_score.score}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"✗ Table structure test failed: {e}")
        return False


def test_spatial_queries():
    """Test spatial query performance"""
    print("\nTesting spatial queries...")
    
    try:
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        
        with engine.connect() as conn:
            # Test 1: Point-in-polygon query (location scoring)
            start_time = time.time()
            result = conn.execute(text("""
                SELECT h3_id, pop_density, income_proxy
                FROM geo_hex_features 
                WHERE ST_Contains(geom, ST_GeomFromText('POINT(112.7500 -7.2500)', 4326))
                LIMIT 1
            """))
            
            point_query_time = time.time() - start_time
            hex_result = result.fetchone()
            
            if hex_result:
                print(f"✓ Point-in-polygon query: {point_query_time*1000:.2f}ms")
                print(f"  Found hex: {hex_result[0]}")
            else:
                print("✓ Point-in-polygon query executed (no results - point outside area)")
            
            # Test 2: Nearby hexagons query (heatmap data)
            start_time = time.time()
            result = conn.execute(text("""
                SELECT COUNT(*) 
                FROM geo_hex_features 
                WHERE ST_DWithin(
                    geom::geography, 
                    ST_GeomFromText('POINT(112.7500 -7.2500)', 4326)::geography, 
                    5000
                )
            """))
            
            nearby_query_time = time.time() - start_time
            nearby_count = result.fetchone()[0]
            print(f"✓ Nearby hexagons query (5km radius): {nearby_query_time*1000:.2f}ms")
            print(f"  Found {nearby_count} hexagons within 5km")
            
            # Test 3: Join query with scores (business analysis)
            start_time = time.time()
            result = conn.execute(text("""
                SELECT h.h3_id, h.pop_density, s.category, s.score
                FROM geo_hex_features h
                JOIN hex_scores s ON h.h3_id = s.h3_id
                WHERE s.category = 'coffee_shop' AND s.score > 70
                ORDER BY s.score DESC
                LIMIT 5
            """))
            
            join_query_time = time.time() - start_time
            top_locations = result.fetchall()
            print(f"✓ Join query with scores: {join_query_time*1000:.2f}ms")
            print(f"  Found {len(top_locations)} high-scoring coffee shop locations")
            
            return True
            
    except Exception as e:
        print(f"✗ Spatial queries test failed: {e}")
        return False


def test_index_performance():
    """Test that spatial indexes are working"""
    print("\nTesting index performance...")
    
    try:
        engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
        
        with engine.connect() as conn:
            # Check if spatial index exists
            result = conn.execute(text("""
                SELECT indexname, indexdef 
                FROM pg_indexes 
                WHERE tablename = 'geo_hex_features' 
                AND indexname = 'idx_geo_hex_geom'
            """))
            
            spatial_index = result.fetchone()
            if spatial_index:
                print(f"✓ Spatial index exists: {spatial_index[0]}")
                print(f"  Definition: {spatial_index[1]}")
            else:
                print("⚠ Spatial index not found - queries may be slow")
            
            # Check other indexes
            result = conn.execute(text("""
                SELECT COUNT(*) 
                FROM pg_indexes 
                WHERE tablename IN ('geo_hex_features', 'hex_scores')
                AND indexname LIKE 'idx_%'
            """))
            
            index_count = result.fetchone()[0]
            print(f"✓ Total custom indexes: {index_count}")
            
            return True
            
    except Exception as e:
        print(f"✗ Index performance test failed: {e}")
        return False


def main():
    """Run all tests"""
    print("=== Location Intelligence Spatial Database Tests ===")
    print(f"Database: {settings.POSTGRES_DB}")
    print(f"Host: {settings.POSTGRES_SERVER}")
    print()
    
    tests = [
        test_database_connection,
        test_postgis_functionality,
        test_table_structure,
        test_spatial_queries,
        test_index_performance
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=== Test Results ===")
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed! Database is ready for use.")
        return 0
    else:
        print("⚠ Some tests failed. Check the output above.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)