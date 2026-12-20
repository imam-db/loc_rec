from typing import List, Literal, Optional, Any, Dict
from datetime import datetime
from pydantic import BaseModel, Field


class ScoreFactor(BaseModel):
    name: str
    value: str
    score: float
    description: str
    impact: Literal["positive", "negative", "neutral"]


class LocationScore(BaseModel):
    score: int = Field(..., ge=0, le=100, description="Location score from 0-100")
    h3_id: str = Field(..., description="H3 hexagon identifier")
    factors: List[ScoreFactor] = Field(..., description="Factors contributing to the score")
    recommendation: str = Field(..., description="Recommendation text in Indonesian")
    confidence: float = Field(..., ge=0, le=1, description="Confidence level of the analysis")

    model_config = {
        "json_schema_extra": {
            "example": {
                "score": 85,
                "h3_id": "8a1fb46622dffff",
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
        }
    }


class HexScoreData(BaseModel):
    """Individual hexagon score data for heatmap visualization."""
    h3_id: str = Field(..., description="H3 hexagon identifier")
    score: float = Field(..., ge=0, le=100, description="Score for this hexagon")
    confidence: float = Field(..., ge=0, le=1, description="Confidence level")
    geometry: Any = Field(..., description="GeoJSON geometry of the hexagon")
    pop_density: Optional[int] = Field(None, description="Population density")
    income_proxy: Optional[int] = Field(None, description="Income proxy value")
    area_name: Optional[str] = Field(None, description="Human-readable area name")
    competitor_count: Optional[int] = Field(None, description="Number of competitors in the area")
    lat: float = Field(..., description="Latitude coordinate")
    lon: float = Field(..., description="Longitude coordinate")


class TopArea(BaseModel):
    """Top scoring area information."""
    rank: int = Field(..., ge=1, description="Ranking position")
    h3_id: str = Field(..., description="H3 hexagon identifier")
    score: float = Field(..., ge=0, le=100, description="Area score")
    confidence: float = Field(..., ge=0, le=1, description="Confidence level")
    area_name: str = Field(..., description="Human-readable area name")
    description: str = Field(..., description="Area characteristics description")
    pop_density: Optional[int] = Field(None, description="Population density")
    income_proxy: Optional[int] = Field(None, description="Income proxy value")
    competitor_count: Optional[int] = Field(None, description="Number of competitors")
    lat: float = Field(..., description="Latitude coordinate")
    lon: float = Field(..., description="Longitude coordinate")


class HeatmapMetadata(BaseModel):
    """Metadata about the heatmap dataset."""
    total_hexes: int = Field(..., description="Total number of hexagons")
    avg_score: float = Field(..., description="Average score across all hexagons")
    min_score: float = Field(..., description="Minimum score")
    max_score: float = Field(..., description="Maximum score")
    avg_confidence: float = Field(..., description="Average confidence level")
    score_distribution: Dict[str, int] = Field(..., description="Distribution of scores by ranges")
    generated_at: str = Field(..., description="ISO timestamp when data was generated")
    cache_ttl_minutes: int = Field(..., description="Cache TTL in minutes")


class HeatmapResponse(BaseModel):
    """Complete heatmap response with hex data, top areas, and metadata."""
    city: str = Field(..., description="City name")
    category: str = Field(..., description="Business category")
    hex_scores: List[HexScoreData] = Field(..., description="Hexagon score data for visualization")
    top_areas: List[TopArea] = Field(..., description="Top 5 scoring areas")
    metadata: HeatmapMetadata = Field(..., description="Dataset metadata and statistics")

    model_config = {
        "json_schema_extra": {
            "example": {
                "city": "surabaya",
                "category": "coffee_shop",
                "hex_scores": [
                    {
                        "h3_id": "8a1fb46622dffff",
                        "score": 85.5,
                        "confidence": 0.87,
                        "geometry": {"type": "Polygon", "coordinates": [[]]},
                        "pop_density": 12000,
                        "income_proxy": 6500000
                    }
                ],
                "top_areas": [
                    {
                        "rank": 1,
                        "h3_id": "8a1fb46622dffff",
                        "score": 85.5,
                        "confidence": 0.87,
                        "area_name": "Area 8a1fb466",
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
        }
    }


# Location Comparison Schemas
class LocationInput(BaseModel):
    """Input for location comparison."""
    lat: float = Field(..., ge=-90, le=90, description="Latitude")
    lon: float = Field(..., ge=-180, le=180, description="Longitude")
    name: Optional[str] = Field(None, description="Optional location name")


class LocationComparison(BaseModel):
    """Individual location analysis for comparison."""
    location: LocationInput
    score: int = Field(..., ge=0, le=100, description="Location score")
    h3_id: str = Field(..., description="H3 hexagon identifier")
    factors: List[ScoreFactor] = Field(..., description="Scoring factors")
    pros: List[str] = Field(..., description="Location advantages")
    cons: List[str] = Field(..., description="Location disadvantages")
    recommendation: str = Field(..., description="Specific recommendation for this location")
    confidence: float = Field(..., ge=0, le=1, description="Analysis confidence")


class ComparisonResponse(BaseModel):
    """Response for location comparison endpoint."""
    category: str = Field(..., description="Business category analyzed")
    locations: List[LocationComparison] = Field(..., description="Compared locations")
    best_location: LocationInput = Field(..., description="Recommended best location")
    summary: str = Field(..., description="Overall comparison summary")
    generated_at: str = Field(..., description="Analysis timestamp")

    model_config = {
        "json_schema_extra": {
            "example": {
                "category": "coffee_shop",
                "locations": [
                    {
                        "location": {"lat": -7.282, "lon": 112.797, "name": "Location A"},
                        "score": 85,
                        "h3_id": "8a1fb46622dffff",
                        "factors": [],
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
        }
    }


# Multi-Branch Optimization Schemas
class MultiBranchRequest(BaseModel):
    """Request for multi-branch optimization."""
    category: str = Field(..., description="Business category")
    branch_count: int = Field(..., ge=2, le=20, description="Number of branches desired")
    city: str = Field(..., description="Target city")
    min_distance_km: float = Field(1.5, ge=0.5, le=10.0, description="Minimum distance between branches in km")
    min_score_threshold: Optional[float] = Field(50.0, ge=0, le=100, description="Minimum acceptable score")


class BranchLocation(BaseModel):
    """Individual branch location in multi-branch plan."""
    branch_number: int = Field(..., ge=1, description="Branch sequence number")
    lat: float = Field(..., description="Latitude")
    lon: float = Field(..., description="Longitude")
    h3_id: str = Field(..., description="H3 hexagon identifier")
    score: float = Field(..., ge=0, le=100, description="Location score")
    confidence: float = Field(..., ge=0, le=1, description="Analysis confidence")
    area_name: str = Field(..., description="Area description")
    reasoning: str = Field(..., description="Why this location was selected")
    distance_to_nearest: Optional[float] = Field(None, description="Distance to nearest branch in km")


class MultiBranchResponse(BaseModel):
    """Response for multi-branch optimization."""
    category: str = Field(..., description="Business category")
    requested_branches: int = Field(..., description="Number of branches requested")
    recommended_branches: List[BranchLocation] = Field(..., description="Optimized branch locations")
    total_coverage_score: float = Field(..., description="Overall coverage effectiveness score")
    optimization_summary: str = Field(..., description="Summary of optimization results")
    constraints_applied: Dict[str, Any] = Field(..., description="Constraints used in optimization")
    generated_at: str = Field(..., description="Analysis timestamp")

    model_config = {
        "json_schema_extra": {
            "example": {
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
                        "distance_to_nearest": None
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
        }
    }


# Business Recommendation Schemas
class BusinessRecommendationRequest(BaseModel):
    """Request for business category recommendations based on budget."""
    budget: int = Field(..., ge=10_000_000, le=1_000_000_000, description="Budget in Indonesian Rupiah")
    city: str = Field(..., description="Target city")
    lat: Optional[float] = Field(None, ge=-90, le=90, description="Optional specific latitude")
    lon: Optional[float] = Field(None, ge=-180, le=180, description="Optional specific longitude")


class BusinessRecommendation(BaseModel):
    """Individual business category recommendation."""
    category: str = Field(..., description="Business category")
    category_name: str = Field(..., description="Human-readable category name")
    suitability_score: float = Field(..., ge=0, le=100, description="How suitable this business is for the budget/location")
    estimated_startup_cost: int = Field(..., description="Estimated startup cost in IDR")
    estimated_monthly_revenue: int = Field(..., description="Estimated monthly revenue potential in IDR")
    roi_months: int = Field(..., description="Estimated ROI period in months")
    market_demand: str = Field(..., description="Market demand level (high/medium/low)")
    success_factors: List[str] = Field(..., description="Key success factors for this business")
    risks: List[str] = Field(..., description="Main risks to consider")
    location_requirements: str = Field(..., description="Ideal location characteristics")


class BusinessRecommendationResponse(BaseModel):
    """Response for business recommendation endpoint."""
    budget: int = Field(..., description="Input budget in IDR")
    budget_category: str = Field(..., description="Budget category (low/medium/high)")
    city: str = Field(..., description="Target city")
    location_specific: bool = Field(..., description="Whether recommendations are location-specific")
    recommendations: List[BusinessRecommendation] = Field(..., description="Business recommendations")
    general_advice: str = Field(..., description="General business advice for the budget range")
    generated_at: str = Field(..., description="Analysis timestamp")

    model_config = {
        "json_schema_extra": {
            "example": {
                "budget": 75_000_000,
                "budget_category": "medium",
                "city": "surabaya",
                "location_specific": False,
                "recommendations": [
                    {
                        "category": "coffee_shop",
                        "category_name": "Kedai Kopi",
                        "suitability_score": 85.0,
                        "estimated_startup_cost": 60_000_000,
                        "estimated_monthly_revenue": 15_000_000,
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
        }
    }

# Health Check Schemas
class HealthCheckResponse(BaseModel):
    """Basic health check response."""
    status: str = Field(..., description="Health status")
    timestamp: datetime = Field(..., description="Check timestamp")
    version: str = Field(..., description="Application version")


class DetailedHealthResponse(BaseModel):
    """Detailed health check response with component status."""
    status: str = Field(..., description="Overall health status")
    timestamp: datetime = Field(..., description="Check timestamp")
    version: str = Field(..., description="Application version")
    duration_ms: float = Field(..., description="Health check duration in milliseconds")
    components: Dict[str, Any] = Field(..., description="Individual component health status")

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00Z",
                "version": "1.0.0",
                "duration_ms": 125.5,
                "components": {
                    "database": {
                        "status": "healthy",
                        "response_time_ms": 45.2,
                        "details": "PostgreSQL connection successful"
                    },
                    "redis": {
                        "status": "healthy",
                        "response_time_ms": 12.1,
                        "memory_usage_mb": 128.5,
                        "connected_clients": 5,
                        "details": "Redis connection successful"
                    },
                    "performance": {
                        "status": "healthy",
                        "avg_response_time_ms": 245.8,
                        "total_requests": 1250,
                        "error_rate": 0.002,
                        "cache_hit_rate": 0.85,
                        "details": "Performance metrics within acceptable range"
                    }
                }
            }
        }
    }