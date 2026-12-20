#!/usr/bin/env python3

import h3

def test_h3_resolutions():
    # Koordinat Paris dari database
    lat, lon = 48.854089, 2.373455
    
    print(f"Testing H3 resolutions for coordinates: lat={lat}, lon={lon}")
    print("=" * 60)
    
    # Test different resolutions
    for resolution in range(6, 12):
        h3_id = h3.geo_to_h3(lat, lon, resolution)
        print(f"Resolution {resolution}: {h3_id}")
    
    print("\nH3 IDs from database:")
    print("8a1fb46622dffff")
    print("8a1fb46622e7fff")
    print("8a1fb46622effff")
    print("8a1fb46622f7fff")
    
    # Test what resolution these IDs are
    db_h3_ids = [
        "8a1fb46622dffff",
        "8a1fb46622e7fff", 
        "8a1fb46622effff",
        "8a1fb46622f7fff"
    ]
    
    print("\nResolution of database H3 IDs:")
    for h3_id in db_h3_ids:
        try:
            resolution = h3.h3_get_resolution(h3_id)
            print(f"{h3_id}: resolution {resolution}")
        except Exception as e:
            print(f"{h3_id}: error - {e}")

if __name__ == "__main__":
    test_h3_resolutions()