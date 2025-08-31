from typing import Generator
from fastapi import Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db as get_database_session
from app.core.config import settings
from app.core.exceptions import InvalidBusinessCategoryError


def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session
    """
    yield from get_database_session()


def validate_business_category(
    category: str = Query(..., description="Business category")
) -> str:
    """
    Dependency to validate business category
    """
    if category not in settings.SUPPORTED_BUSINESS_CATEGORIES:
        raise InvalidBusinessCategoryError(
            category, 
            settings.SUPPORTED_BUSINESS_CATEGORIES
        )
    return category


def validate_coordinates(
    lat: float = Query(..., ge=-90, le=90, description="Latitude coordinate"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude coordinate")
) -> tuple[float, float]:
    """
    Dependency to validate coordinates
    """
    # Additional validation for Surabaya area (can be expanded later)
    # Surabaya approximate bounds: lat -7.5 to -7.0, lon 112.5 to 113.0
    if not (-8.0 <= lat <= -6.5 and 112.0 <= lon <= 113.5):
        # For MVP, we'll allow coordinates outside Surabaya but log a warning
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(
            f"Coordinates outside Surabaya area: lat={lat}, lon={lon}"
        )
    
    return lat, lon