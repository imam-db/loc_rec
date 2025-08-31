"""
Custom exception classes for the Location Intelligence API
"""
from datetime import datetime
from typing import Any, Dict, Optional


class LocationIntelligenceException(Exception):
    """Base exception class for Location Intelligence API"""
    
    def __init__(
        self, 
        message: str, 
        error_code: str, 
        status_code: int = 400,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        self.timestamp = datetime.utcnow().isoformat()
        super().__init__(self.message)


class InvalidLocationError(LocationIntelligenceException):
    """Raised when invalid coordinates are provided"""
    
    def __init__(self, lat: float, lon: float):
        super().__init__(
            f"Invalid coordinates: latitude={lat}, longitude={lon}",
            "INVALID_LOCATION",
            400,
            {"latitude": lat, "longitude": lon}
        )


class DataUnavailableError(LocationIntelligenceException):
    """Raised when data is not available for the requested area"""
    
    def __init__(self, area: str, h3_id: Optional[str] = None):
        details = {"area": area}
        if h3_id:
            details["h3_id"] = h3_id
            
        super().__init__(
            f"Data not available for area: {area}",
            "DATA_UNAVAILABLE",
            404,
            details
        )


class InvalidBusinessCategoryError(LocationIntelligenceException):
    """Raised when an unsupported business category is provided"""
    
    def __init__(self, category: str, supported_categories: list):
        super().__init__(
            f"Unsupported business category: {category}. Supported categories: {', '.join(supported_categories)}",
            "INVALID_BUSINESS_CATEGORY",
            400,
            {
                "provided_category": category,
                "supported_categories": supported_categories
            }
        )


class DatabaseConnectionError(LocationIntelligenceException):
    """Raised when database connection fails"""
    
    def __init__(self, operation: str = "database operation"):
        super().__init__(
            f"Database connection failed during {operation}",
            "DATABASE_CONNECTION_ERROR",
            503,
            {"operation": operation}
        )


class ScoringEngineError(LocationIntelligenceException):
    """Raised when scoring calculation fails"""
    
    def __init__(self, h3_id: str, category: str, reason: str = "Unknown error"):
        super().__init__(
            f"Failed to calculate score for location {h3_id} and category {category}: {reason}",
            "SCORING_ENGINE_ERROR",
            500,
            {
                "h3_id": h3_id,
                "category": category,
                "reason": reason
            }
        )


class RateLimitExceededError(LocationIntelligenceException):
    """Raised when API rate limit is exceeded"""
    
    def __init__(self, limit: int, window: str = "minute"):
        super().__init__(
            f"Rate limit exceeded: {limit} requests per {window}",
            "RATE_LIMIT_EXCEEDED",
            429,
            {
                "limit": limit,
                "window": window
            }
        )


class ValidationError(LocationIntelligenceException):
    """Raised when input validation fails"""
    
    def __init__(self, message: str, field: Optional[str] = None, value: Optional[Any] = None):
        details = {}
        if field:
            details["field"] = field
        if value is not None:
            details["value"] = str(value)
            
        super().__init__(
            message,
            "VALIDATION_ERROR",
            422,
            details
        )


class AuthenticationError(LocationIntelligenceException):
    """Raised when authentication fails"""
    
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(
            message,
            "AUTHENTICATION_ERROR",
            401
        )


class AuthorizationError(LocationIntelligenceException):
    """Raised when user lacks permission for requested action"""
    
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(
            message,
            "AUTHORIZATION_ERROR",
            403
        )


class NotFoundError(LocationIntelligenceException):
    """Raised when requested resource is not found"""
    
    def __init__(self, resource: str, identifier: Optional[str] = None):
        message = f"{resource} not found"
        if identifier:
            message += f": {identifier}"
            
        super().__init__(
            message,
            "NOT_FOUND",
            404,
            {"resource": resource, "identifier": identifier}
        )


class QuotaExceededError(LocationIntelligenceException):
    """Raised when user API quota is exceeded"""
    
    def __init__(self, current_usage: int, quota_limit: int):
        super().__init__(
            f"API quota exceeded: {current_usage}/{quota_limit} requests used",
            "QUOTA_EXCEEDED",
            429,
            {
                "current_usage": current_usage,
                "quota_limit": quota_limit
            }
        )