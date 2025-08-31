from typing import List, Literal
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