# Heatmap API Documentation

## Overview

The Heatmap API provides location intelligence data for business opportunity visualization across Surabaya city. It returns hexagon-based score data, top areas, and statistical metadata for different business categories.

## Endpoint

```
GET /api/v1/locations/heatmap
```

## Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `city` | string | Yes | City name (currently supports "surabaya") |
| `category` | string | Yes | Business category (coffee_shop, restaurant, laundry, barbershop, fried_chicken) |
| `min_score` | float | No | Minimum score threshold (0-100) |
| `limit` | integer | No | Maximum number of hexagons to return (1-5000) |

## Response Format

```json
{
  "city": "surabaya",
  "category": "coffee_shop",
  "hex_scores": [
    {
      "h3_id": "888d808109fffff",
      "score": 85.5,
      "confidence": 0.87,
      "geometry": {
        "type": "Polygon",
        "coordinates": [[[112.7, -7.2], [112.71, -7.2], ...]]
      },
      "pop_density": 12000,
      "income_proxy": 6500000
    }
  ],
  "top_areas": [
    {
      "rank": 1,
      "h3_id": "888d808109fffff",
      "score": 85.5,
      "confidence": 0.87,
      "area_name": "Area 888d8081",
      "description": "Area prospektif dengan kepadatan tinggi, daya beli tinggi, kompetisi rendah",
      "pop_density": 12000,
      "income_proxy": 6500000,
      "competitor_count": 1
    }
  ],
  "metadata": {
    "total_hexes": 1250,
    "avg_score": 62.3,
    "min_score": 15.2,
    "max_score": 95.8,
    "avg_confidence": 0.78,
    "score_distribution": {
      "high_score_count": 125,
      "medium_score_count": 750,
      "low_score_count": 375
    },
    "generated_at": "2024-01-15T10:30:00Z",
    "cache_ttl_minutes": 30
  }
}
```

## Score Ranges

- **High Score (80-100)**: Highly prospective areas
- **Medium Score (50-79)**: Moderately prospective areas  
- **Low Score (0-49)**: Less prospective areas

## Caching

- Heatmap data is cached for 30 minutes
- Top areas are cached for 30 minutes
- Statistics are cached for 60 minutes
- Cache automatically invalidates when scores are recalculated

## Rate Limiting

- Free tier: 5 requests per month
- Pro tier: Unlimited requests
- Business/Enterprise: Unlimited requests + admin access

## Example Usage

### Basic Request
```bash
curl "http://localhost:8000/api/v1/locations/heatmap?city=surabaya&category=coffee_shop"
```

### With Filters
```bash
curl "http://localhost:8000/api/v1/locations/heatmap?city=surabaya&category=restaurant&min_score=70&limit=100"
```

### JavaScript/TypeScript
```typescript
const response = await fetch('/api/v1/locations/heatmap?' + new URLSearchParams({
  city: 'surabaya',
  category: 'coffee_shop',
  min_score: '60',
  limit: '500'
}));

const heatmapData = await response.json();
```

## Error Responses

### 400 Bad Request
```json
{
  "error": {
    "code": "INVALID_BUSINESS_CATEGORY",
    "message": "Unsupported business category: invalid_category",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

### 404 Not Found
```json
{
  "detail": {
    "error": "Data unavailable",
    "message": "No heatmap data available for nonexistent_city, category coffee_shop",
    "city": "nonexistent_city",
    "category": "coffee_shop"
  }
}
```

### 429 Too Many Requests
```json
{
  "detail": {
    "error": "API quota exceeded",
    "current_usage": 5,
    "quota_limit": 5,
    "reset_date": "2024-02-01T00:00:00Z",
    "subscription_tier": "free"
  }
}
```

## Background Processing

### Score Precomputation
- Scores are precomputed for all hexagons and business categories
- Daily recalculation at 2:00 AM
- Manual recalculation available via admin endpoints

### Cache Warming
- Popular city-category combinations are pre-cached
- Cache warming runs every 4 hours
- Manual cache warming available via admin endpoints

## Admin Endpoints

### Trigger Score Recalculation
```bash
POST /api/v1/admin/recalculate-scores?city=surabaya&force_refresh=true
```

### Warm Cache
```bash
POST /api/v1/admin/warm-cache?city=surabaya
```

### Clear Cache
```bash
DELETE /api/v1/admin/cache?city=surabaya&category=coffee_shop
```

## Performance

- Average response time: <2 seconds (cached)
- Average response time: <5 seconds (uncached)
- Concurrent request handling: Up to 100 requests/second
- Database query optimization: Spatial indexes on H3 hexagons

## Data Sources

- Population density: Synthetic data based on Surabaya demographics
- Income proxy: Generated from economic indicators
- Competition data: Simulated competitor distribution
- Accessibility scores: Based on transportation infrastructure
- Risk factors: Synthetic risk assessment data

## Integration Notes

### Frontend Integration
- Use MapLibre GL JS for hexagon visualization
- Implement color coding based on score ranges
- Add interactive tooltips for hexagon details
- Support real-time filtering and updates

### Mobile Considerations
- Limit hexagon count for mobile devices (max 1000)
- Implement progressive loading for large datasets
- Optimize geometry data for mobile bandwidth
- Support touch interactions for hexagon selection