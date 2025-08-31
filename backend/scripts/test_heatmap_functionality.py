#!/usr/bin/env python3
"""
Test script for heatmap functionality.

This script tests the heatmap service with existing dummy data to verify
that all components work correctly together.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.services.heatmap import HeatmapService
from app.services.cache import cache_service
from app.models.geo import GeoHexFeature, HexScore


def test_heatmap_functionality():
    """Test heatmap functionality with existing data."""
    print("Testing heatmap functionality...")
    
    db = SessionLocal()
    
    try:
        # Check if we have hex features
        hex_count = db.query(GeoHexFeature).count()
        print(f"Found {hex_count} hex features in database")
        
        if hex_count == 0:
            print("No hex features found. Please run generate_dummy_data.py first.")
            return False
        
        # Check existing hex scores
        score_count = db.query(HexScore).count()
        print(f"Found {score_count} existing hex scores")
        
        # Test precomputation (small batch)
        print("\nTesting score precomputation...")
        stats = HeatmapService.precompute_all_scores(
            db=db,
            city="surabaya",
            force_refresh=False
        )
        print(f"Precomputation stats: {stats}")
        
        # Test heatmap data retrieval
        print("\nTesting heatmap data retrieval...")
        heatmap_data = HeatmapService.get_heatmap_data(
            db=db,
            city="surabaya",
            category="coffee_shop",
            limit=5
        )
        print(f"Retrieved {len(heatmap_data)} heatmap hexagons")
        
        if heatmap_data:
            sample = heatmap_data[0]
            print(f"Sample hex data: h3_id={sample['h3_id']}, score={sample['score']}")
        
        # Test top areas
        print("\nTesting top areas retrieval...")
        top_areas = HeatmapService.get_top_areas(
            db=db,
            city="surabaya",
            category="coffee_shop",
            limit=3
        )
        print(f"Retrieved {len(top_areas)} top areas")
        
        if top_areas:
            for area in top_areas:
                print(f"  Rank {area['rank']}: Score {area['score']:.1f} - {area['description']}")
        
        # Test statistics
        print("\nTesting heatmap statistics...")
        stats = HeatmapService.get_heatmap_statistics(
            db=db,
            city="surabaya",
            category="coffee_shop"
        )
        print(f"Statistics: {stats}")
        
        # Test cache functionality
        print("\nTesting cache functionality...")
        cache_available = cache_service.is_available()
        print(f"Cache available: {cache_available}")
        
        if cache_available:
            # Test caching
            test_data = {"test": "data"}
            cache_set = cache_service.set_heatmap_data("test_city", "test_category", test_data, 1)
            print(f"Cache set result: {cache_set}")
            
            if cache_set:
                cached_data = cache_service.get_heatmap_data("test_city", "test_category")
                print(f"Cache retrieval successful: {cached_data == test_data}")
        
        print("\n✅ Heatmap functionality test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during heatmap functionality test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    success = test_heatmap_functionality()
    sys.exit(0 if success else 1)