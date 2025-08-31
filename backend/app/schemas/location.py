from typing import List, Literal, Optional, Any, Dict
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