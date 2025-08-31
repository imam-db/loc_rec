# Location Intelligence API Documentation

## Overview

The Location Intelligence API provides business location scoring and analysis for Surabaya, Indonesia. This FastAPI-based service offers location scoring, heatmap data, and business recommendations based on demographic and competitive factors.

## Base URL

- Development: `http://localhost:8000`
- API Version: `v1`
- API Base Path: `/api/v1`

## Authentication

Currently, the API is open for testing purposes. Authentication will be implemented in future tasks.

## Endpoints

### Root Endpoints

#### GET `/`
Returns basic API information.

**Response:**
```json
{
  "message": "Location Intelligence API",
  "version": "1.0.0",
  "docs_url": "/api/v1/docs",
  "health_url": "/health"
}
```

#### GET `/health`
Comprehensive health check including database connectivity.

**Response:**
```json
{
  "status": "healthy",
  "service": "location-intelligence-api",
  "version": "1.0.0",
  "database": {
    "status": "healthy",
    "pool_info": {
      "size": 10,
      "checked_in": 9,
      "checked_out": 1,
      "overflow": 0,
      "invalid": 0
    }
  },
  "supported_categories": [
    "coffee_shop",
    "restaurant",
    "laundry",
    "barbershop",
    "fried_chicken"
  ]
}
```

### Location Endpoints

#### GET `/api/v1/locations/score`
Get business opportunity score for a specific location and category.

**Parameters:**
- `lat` (float, required): Latitude coordinate (-90 to 90)
- `lon` (float, required): Longitude coordinate (-180 to 180)
- `category` (string, required): Business category

**Supported Categories:**
- `coffee_shop`
- `restaurant`
- `laundry`
- `barbershop`
- `fried_chicken`

**Example Request:**
```
GET /api/v1/locations/score?lat=-7.282&lon=112.797&category=coffee_shop
```

**Response:**
```json
{
  "score": 85,
  "h3_id": "888d8091e5fffff",
  "factors": [
    {
      "name": "Kepadatan Penduduk",
      "value": "12,000 orang/km²",
      "score": 8.5,
      "description": "Area dengan kepadatan penduduk tinggi",
      "impact": "positive"
    }
  ],
  "recommendation": "Lokasi sangat baik untuk coffee shop dengan potensi pelanggan tinggi",
  "confidence": 0.85
}
```

#### GET `/api/v1/locations/health`
Health check for the locations service.

**Response:**
```json
{
  "status": "healthy",
  "service": "locations",
  "database_connection": "ok",
  "h3_functionality": "ok",
  "available_hexes": 1250,
  "supported_categories": [
    "coffee_shop",
    "restaurant",
    "laundry",
    "barbershop",
    "fried_chicken"
  ]
}
```

## Error Handling

The API uses structured error responses with consistent formatting:

### Error Response Format
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "additional": "context"
    },
    "timestamp": "2025-08-31T07:01:32.012036",
    "path": "http://localhost:8000/api/v1/locations/score"
  }
}
```

### Common Error Codes

#### 400 Bad Request
- `INVALID_BUSINESS_CATEGORY`: Unsupported business category provided
- `INVALID_LOCATION`: Invalid coordinates provided

#### 404 Not Found
- `DATA_UNAVAILABLE`: No data available for the requested area

#### 422 Unprocessable Entity
- `VALIDATION_ERROR`: Input validation failed

#### 429 Too Many Requests
- `RATE_LIMIT_EXCEEDED`: API rate limit exceeded

#### 500 Internal Server Error
- `SCORING_ENGINE_ERROR`: Error in scoring calculation
- `DATABASE_ERROR`: Database operation failed
- `INTERNAL_SERVER_ERROR`: Unexpected server error

#### 503 Service Unavailable
- `DATABASE_CONNECTION_ERROR`: Database connection failed

## Rate Limiting

- Default: 60 requests per minute per IP
- Rate limits will be enforced based on user tiers in future versions

## Data Models

### LocationScore
```json
{
  "score": 85,           // Integer 0-100
  "h3_id": "string",     // H3 hexagon identifier
  "factors": [           // Array of scoring factors
    {
      "name": "string",
      "value": "string",
      "score": 8.5,      // Float score for this factor
      "description": "string",
      "impact": "positive" // "positive", "negative", or "neutral"
    }
  ],
  "recommendation": "string", // Recommendation in Indonesian
  "confidence": 0.85     // Float 0-1, confidence level
}
```

### ScoreFactor
```json
{
  "name": "string",        // Factor name in Indonesian
  "value": "string",       // Formatted value with units
  "score": 8.5,           // Numeric score for this factor
  "description": "string", // Detailed description
  "impact": "positive"     // Impact type: positive/negative/neutral
}
```

## Interactive Documentation

- **Swagger UI**: `/api/v1/docs`
- **ReDoc**: `/api/v1/redoc`
- **OpenAPI Schema**: `/api/v1/openapi.json`

## Development

### Running the Server
```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Running Tests
```bash
cd backend
python -m pytest tests/ -v
```

### Environment Variables
```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname
REDIS_URL=redis://host:6379/0

# Security
SECRET_KEY=your-secret-key

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000"]
```

## Future Enhancements

The following endpoints will be implemented in subsequent tasks:
- `/api/v1/locations/heatmap` - Heatmap data for visualization
- `/api/v1/locations/compare` - Multi-location comparison
- `/api/v1/locations/multi-branch` - Multi-branch optimization
- `/api/v1/locations/suggest` - Business recommendations
- `/api/v1/auth/*` - Authentication endpoints
- `/api/v1/users/*` - User management endpoints