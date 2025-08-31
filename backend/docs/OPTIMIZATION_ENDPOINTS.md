# Location Optimization Endpoints

This document describes the new optimization endpoints added to the Location Intelligence API for location comparison, multi-branch planning, and business recommendations.

## Endpoints Overview

### 1. Location Comparison - `/api/v1/locations/compare`

**Method:** GET  
**Description:** Compare 2-3 locations side-by-side for a specific business category.

**Parameters:**
- `locations` (string, required): JSON array of locations to compare
- `category` (string, required): Business category (coffee_shop, restaurant, laundry, barbershop, fried_chicken)

**Location Format:**
```json
[
  {"lat": -7.282, "lon": 112.797, "name": "Location A"},
  {"lat": -7.285, "lon": 112.800, "name": "Location B"}
]
```

**Response:**
```json
{
  "category": "coffee_shop",
  "locations": [
    {
      "location": {"lat": -7.282, "lon": 112.797, "name": "Location A"},
      "score": 85,
      "h3_id": "8a1fb46622dffff",
      "factors": [...],
      "pros": ["High population density", "Good accessibility"],
      "cons": ["High competition"],
      "recommendation": "Excellent location with minor competition concerns",
      "confidence": 0.87
    }
  ],
  "best_location": {"lat": -7.282, "lon": 112.797, "name": "Location A"},
  "summary": "Location A shows the highest potential with strong demographics",
  "generated_at": "2024-01-15T10:30:00Z"
}
```

### 2. Multi-Branch Optimization - `/api/v1/locations/multi-branch`

**Method:** POST  
**Description:** Find optimal locations for multiple branches with distance constraints.

**Request Body:**
```json
{
  "category": "coffee_shop",
  "branch_count": 3,
  "city": "surabaya",
  "min_distance_km": 1.5,
  "min_score_threshold": 50.0
}
```

**Response:**
```json
{
  "category": "coffee_shop",
  "requested_branches": 3,
  "recommended_branches": [
    {
      "branch_number": 1,
      "lat": -7.282,
      "lon": 112.797,
      "h3_id": "8a1fb46622dffff",
      "score": 85.5,
      "confidence": 0.87,
      "area_name": "Central Business District",
      "reasoning": "Highest scoring location with excellent demographics",
      "distance_to_nearest": null
    }
  ],
  "total_coverage_score": 78.5,
  "optimization_summary": "Successfully placed 3 branches with optimal spacing",
  "constraints_applied": {
    "min_distance_km": 1.5,
    "min_score_threshold": 50.0
  },
  "generated_at": "2024-01-15T10:30:00Z"
}
```

### 3. Business Recommendations - `/api/v1/locations/suggest`

**Method:** POST  
**Description:** Get business category recommendations based on budget and optional location.

**Request Body:**
```json
{
  "budget": 75000000,
  "city": "surabaya",
  "lat": -7.282,
  "lon": 112.797
}
```

**Response:**
```json
{
  "budget": 75000000,
  "budget_category": "medium",
  "city": "surabaya",
  "location_specific": false,
  "recommendations": [
    {
      "category": "coffee_shop",
      "category_name": "Kedai Kopi",
      "suitability_score": 85.0,
      "estimated_startup_cost": 60000000,
      "estimated_monthly_revenue": 15000000,
      "roi_months": 8,
      "market_demand": "high",
      "success_factors": ["Good location", "Quality coffee", "Comfortable ambiance"],
      "risks": ["High competition", "Seasonal demand"],
      "location_requirements": "High foot traffic area with young demographics"
    }
  ],
  "general_advice": "With your budget, focus on businesses with proven demand and manageable competition",
  "generated_at": "2024-01-15T10:30:00Z"
}
```

## Usage Examples

### Compare Two Locations

```bash
curl -X GET "http://localhost:8000/api/v1/locations/compare" \
  -G \
  -d "category=coffee_shop" \
  -d 'locations=[{"lat":-7.282,"lon":112.797,"name":"Location A"},{"lat":-7.285,"lon":112.800,"name":"Location B"}]'
```

### Optimize Multi-Branch Placement

```bash
curl -X POST "http://localhost:8000/api/v1/locations/multi-branch" \
  -H "Content-Type: application/json" \
  -d '{
    "category": "coffee_shop",
    "branch_count": 3,
    "city": "surabaya",
    "min_distance_km": 1.5,
    "min_score_threshold": 50.0
  }'
```

### Get Business Recommendations

```bash
curl -X POST "http://localhost:8000/api/v1/locations/suggest" \
  -H "Content-Type: application/json" \
  -d '{
    "budget": 75000000,
    "city": "surabaya"
  }'
```

## Error Handling

All endpoints return structured error responses:

```json
{
  "detail": {
    "error": "VALIDATION_ERROR",
    "message": "At least 2 locations required for comparison",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

Common error codes:
- `VALIDATION_ERROR` (400): Invalid input parameters
- `DATA_UNAVAILABLE` (404): No data available for requested area
- `QUOTA_EXCEEDED` (429): API quota exceeded
- `INTERNAL_ERROR` (500): Server error

## Rate Limiting

- **Location Comparison**: 1 quota per request
- **Multi-Branch Optimization**: 2 quota per request (due to complexity)
- **Business Recommendations**: 1 quota per request

## Business Categories

Supported categories:
- `coffee_shop` - Kedai Kopi
- `restaurant` - Restoran
- `laundry` - Laundry
- `barbershop` - Barbershop
- `fried_chicken` - Ayam Goreng

## Budget Categories

Budget ranges for recommendations:
- **Low**: < 50 million IDR
- **Medium**: 50-200 million IDR  
- **High**: > 200 million IDR

## Implementation Notes

### Multi-Branch Algorithm

The multi-branch optimization uses a greedy algorithm:
1. Select the highest scoring location first
2. For subsequent branches, find locations that:
   - Meet the minimum score threshold
   - Are at least `min_distance_km` away from existing branches
   - Have the highest score among remaining candidates

### Business Recommendations

Suitability scores are calculated based on:
- Budget adequacy (60% weight)
- Location quality if provided (40% weight)
- Market demand multiplier

### Distance Calculation

Uses the Haversine formula for accurate distance calculation between geographic coordinates.