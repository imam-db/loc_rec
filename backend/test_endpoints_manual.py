#!/usr/bin/env python3
"""
Manual test script for the new optimization endpoints.
"""

import json
import requests
import sys

BASE_URL = "http://localhost:8000"

def test_business_recommendations():
    """Test the business recommendations endpoint."""
    print("Testing business recommendations endpoint...")
    
    data = {
        "budget": 75_000_000,
        "city": "surabaya"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/locations/suggest", json=data)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Budget category: {result['budget_category']}")
            print(f"Number of recommendations: {len(result['recommendations'])}")
            
            for i, rec in enumerate(result['recommendations'][:3]):  # Show first 3
                print(f"  {i+1}. {rec['category_name']} - Suitability: {rec['suitability_score']:.1f}")
            
            print("✅ Business recommendations test passed!")
            return True
        else:
            print(f"❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def test_location_comparison():
    """Test the location comparison endpoint."""
    print("\nTesting location comparison endpoint...")
    
    locations = [
        {"lat": -7.282, "lon": 112.797, "name": "Location A"},
        {"lat": -7.285, "lon": 112.800, "name": "Location B"}
    ]
    
    params = {
        "locations": json.dumps(locations),
        "category": "coffee_shop"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/locations/compare", params=params)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Category: {result['category']}")
            print(f"Number of locations compared: {len(result['locations'])}")
            print(f"Best location: {result['best_location']['name']}")
            
            for loc in result['locations']:
                print(f"  - {loc['location']['name']}: Score {loc['score']}")
            
            print("✅ Location comparison test passed!")
            return True
        else:
            print(f"❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def test_multi_branch_optimization():
    """Test the multi-branch optimization endpoint."""
    print("\nTesting multi-branch optimization endpoint...")
    
    data = {
        "category": "coffee_shop",
        "branch_count": 3,
        "city": "surabaya",
        "min_distance_km": 1.5,
        "min_score_threshold": 50.0
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/locations/multi-branch", json=data)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Requested branches: {result['requested_branches']}")
            print(f"Recommended branches: {len(result['recommended_branches'])}")
            print(f"Total coverage score: {result['total_coverage_score']:.1f}")
            
            for branch in result['recommended_branches']:
                print(f"  Branch {branch['branch_number']}: Score {branch['score']:.1f}")
            
            print("✅ Multi-branch optimization test passed!")
            return True
        else:
            print(f"❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Testing Location Intelligence Optimization Endpoints")
    print("=" * 60)
    
    tests = [
        test_business_recommendations,
        test_location_comparison,
        test_multi_branch_optimization
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        sys.exit(0)
    else:
        print("❌ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()