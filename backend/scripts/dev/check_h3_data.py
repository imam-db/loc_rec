#!/usr/bin/env python3
"""
Script to check H3 data in database and test API with correct coordinates
"""

import h3
from sqlalchemy.orm import Session
from app.core.database import get_db_context
from app.models.geo import GeoHexFeature, HexScore

def check_database_data():
    """Check what H3 data is stored in database"""
    print("🔍 Checking H3 data in database...")
    
    with get_db_context() as db:
        # Get all hex features
        hex_features = db.query(GeoHexFeature).all()
        
        print(f"\n📊 Found {len(hex_features)} hex features:")
        for feature in hex_features:
            # Convert H3 to lat/lon for verification
            lat, lon = h3.h3_to_geo(feature.h3_id)
            
            print(f"\n  H3 ID: {feature.h3_id}")
            print(f"  City: {feature.city}")
            print(f"  Coordinates: {lat:.6f}, {lon:.6f}")
            print(f"  Population Density: {feature.pop_density:,}")
            print(f"  Income Proxy: Rp {feature.income_proxy:,}")
            print(f"  Accessibility Score: {feature.accessibility_score}")
            
            # Get scores for this hex
            scores = db.query(HexScore).filter(HexScore.h3_id == feature.h3_id).all()
            print(f"  Categories: {len(scores)}")
            
            for score in scores:
                print(f"    - {score.category}: {score.score:.1f} points")
                if 'market_fit' in score.factors:
                    print(f"      {score.factors['market_fit']['description']}")
        
        print("\n🎯 Testing coordinates for each area:")
        
        # Test coordinates from our SURABAYA_AREAS
        test_areas = [
            {"name": "Ketintang", "lat": -7.282, "lon": 112.797},
            {"name": "Gubeng", "lat": -7.265, "lon": 112.752},
            {"name": "Tunjungan", "lat": -7.258, "lon": 112.738},
            {"name": "Wonokromo", "lat": -7.315, "lon": 112.728},
            {"name": "Sukolilo", "lat": -7.285, "lon": 112.795},
            {"name": "Darmo", "lat": -7.285, "lon": 112.735},
            {"name": "Rungkut", "lat": -7.315, "lon": 112.785},
            {"name": "Dukuh Pakis", "lat": -7.295, "lon": 112.765}
        ]
        
        for area in test_areas:
            h3_id = h3.geo_to_h3(area["lat"], area["lon"], 8)
            
            # Check if this H3 ID exists in database
            feature = db.query(GeoHexFeature).filter(GeoHexFeature.h3_id == h3_id).first()
            
            print(f"\n  {area['name']} ({area['lat']}, {area['lon']})")
            print(f"    H3 ID: {h3_id}")
            print(f"    In Database: {'✅ Yes' if feature else '❌ No'}")
            
            if feature:
                scores = db.query(HexScore).filter(HexScore.h3_id == h3_id).count()
                print(f"    Scores: {scores} categories")
                
                # Show best category for this area
                best_score = db.query(HexScore).filter(
                    HexScore.h3_id == h3_id
                ).order_by(HexScore.score.desc()).first()
                
                if best_score:
                    print(f"    Best Category: {best_score.category} ({best_score.score:.1f} points)")
                    print(f"    API Test URL: http://localhost:8000/api/v1/locations/score?lat={area['lat']}&lon={area['lon']}&category={best_score.category}")

if __name__ == "__main__":
    check_database_data()