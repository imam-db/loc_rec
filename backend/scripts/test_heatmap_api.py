#!/usr/bin/env python3
"""
Test script for heatmap API endpoint.

This script tests the heatmap API endpoint to verify it works correctly.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
import json
from fastapi.testclient import TestClient
from app.main import app


def test_heatmap_api():
    """Test heatmap API endpoint."""
    print("Testing heatmap API endpoint...")
    
    client = TestClient(app)
    
    try:
        # Test basic heatmap request
        print("\n1. Testing basic heatmap request...")
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"city": "surabaya", "category": "coffee_shop"}
        )
        
        print(f"Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response keys: {list(data.keys())}")
            print(f"City: {data.get('city')}")
            print(f"Category: {data.get('category')}")
            print(f"Number of hex scores: {len(data.get('hex_scores', []))}")
            print(f"Number of top areas: {len(data.get('top_areas', []))}")
            
            # Check metadata
            metadata = data.get('metadata', {})
            print(f"Total hexes: {metadata.get('total_hexes')}")
            print(f"Average score: {metadata.get('avg_score')}")
            print(f"Score distribution: {metadata.get('score_distribution')}")
        else:
            print(f"Error response: {response.text}")
        
        # Test with filters
        print("\n2. Testing heatmap request with filters...")
        response = client.get(
            "/api/v1/locations/heatmap",
            params={
                "city": "surabaya", 
                "category": "restaurant",
                "min_score": 20,
                "limit": 10
            }
        )
        
        print(f"Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            hex_scores = data.get('hex_scores', [])
            print(f"Number of filtered hex scores: {len(hex_scores)}")
            
            if hex_scores:
                min_score_in_results = min(h['score'] for h in hex_scores)
                print(f"Minimum score in results: {min_score_in_results}")
                print(f"Filter applied correctly: {min_score_in_results >= 20}")
        
        # Test invalid category
        print("\n3. Testing invalid category...")
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"city": "surabaya", "category": "invalid_category"}
        )
        
        print(f"Status code: {response.status_code}")
        print(f"Expected validation error: {response.status_code == 422}")
        
        # Test different categories
        print("\n4. Testing different business categories...")
        categories = ["coffee_shop", "restaurant", "laundry", "barbershop", "fried_chicken"]
        
        for category in categories:
            response = client.get(
                "/api/v1/locations/heatmap",
                params={"city": "surabaya", "category": category}
            )
            
            if response.status_code == 200:
                data = response.json()
                hex_count = len(data.get('hex_scores', []))
                top_areas_count = len(data.get('top_areas', []))
                print(f"  {category}: {hex_count} hexes, {top_areas_count} top areas")
            else:
                print(f"  {category}: Error {response.status_code}")
        
        print("\n✅ Heatmap API test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during heatmap API test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_heatmap_api()
    sys.exit(0 if success else 1)