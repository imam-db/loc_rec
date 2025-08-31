from typing import Generator, Optional
from uuid import UUID
from fastapi import Depends, HTTPException, Query, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import get_db as get_database_session
from app.core.config import settings
from app.core.security import verify_token
from app.core.exceptions import InvalidBusinessCategoryError, AuthenticationError, QuotaExceededError
from app.models.user import User
from app.services.auth import AuthService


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


# Security dependencies
security = HTTPBearer(auto_error=False)


def get_current_user_optional(
    db: Session = Depends(get_db),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[User]:
    """
    Dependency to get current user from JWT token (optional)
    Returns None if no token or invalid token
    """
    if not credentials:
        return None
    
    token_data = verify_token(credentials.credentials)
    if not token_data or not token_data.user_id:
        return None
    
    user = AuthService.get_user_by_id(db, token_data.user_id)
    if not user or not user.is_active:
        return None
    
    return user


def get_current_user(
    db: Session = Depends(get_db),
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """
    Dependency to get current user from JWT token (required)
    Raises HTTPException if no valid token
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token_data = verify_token(credentials.credentials)
    if not token_data or not token_data.user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = AuthService.get_user_by_id(db, token_data.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


def check_user_quota(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to check and update user API quota
    Raises HTTPException if quota exceeded
    """
    # Reset quota if needed (new month)
    user.reset_quota_if_needed()
    
    if not user.has_quota:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": "API quota exceeded",
                "current_usage": user.api_quota_used,
                "quota_limit": user.quota_limit,
                "reset_date": user.api_quota_reset.isoformat(),
                "subscription_tier": user.subscription_tier
            }
        )
    
    # Increment quota usage
    if not user.increment_quota_usage():
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="API quota exceeded"
        )
    
    db.commit()
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current active user
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user