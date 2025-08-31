from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api import deps
from app.schemas.location import LocationScore

router = APIRouter()


@router.get("/score", response_model=LocationScore)
async def get_location_score(
    lat: float = Query(..., ge=-90, le=90, description="Latitude coordinate"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude coordinate"),
    category: str = Query(..., description="Business category"),
    db: Session = Depends(deps.get_db)
) -> LocationScore:
    """
    Get location score for a specific business category
    """
    # Placeholder implementation - will be implemented in later tasks
    return LocationScore(
        score=75,
        h3_id="placeholder_hex",
        factors=[],
        recommendation="Placeholder recommendation",
        confidence=0.8
    )


@router.get("/health")
async def locations_health():
    """
    Health check endpoint for locations service
    """
    return {"status": "healthy", "service": "locations"}