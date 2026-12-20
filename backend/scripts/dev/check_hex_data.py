#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import get_db
from app.models.geo import HexScore
import h3

def main():
    db = next(get_db())
    
    # Get all HexScore data
    scores = db.query(HexScore).all()
    
    print(f"Found {len(scores)} HexScore records:")
    print("="*50)
    
    for score in scores:
        # Convert H3 ID back to coordinates
        lat, lon = h3.h3_to_geo(score.h3_id)
        print(f"H3 ID: {score.h3_id}")
        print(f"Coordinates: lat={lat:.6f}, lon={lon:.6f}")
        print(f"Category: {score.category}")
        print(f"Score: {score.score}")
        print(f"Confidence: {score.confidence}")
        print("-" * 30)
    
    db.close()

if __name__ == "__main__":
    main()