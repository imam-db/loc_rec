import time
from typing import Dict, Optional
from datetime import datetime, timedelta
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import redis
import json
import logging

from app.core.config import settings
from app.models.user import SubscriptionTier

logger = logging.getLogger(__name__)

# Redis client for rate limiting
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception as e:
    logger.warning(f"Redis connection failed: {e}. Rate limiting will use in-memory storage.")
    redis_client = None

# In-memory fallback for rate limiting
memory_store: Dict[str, Dict] = {}


class RateLimiter:
    """Rate limiting implementation with Redis backend and in-memory fallback"""
    
    def __init__(self):
        self.redis_client = redis_client
        
    def _get_rate_limits(self, subscription_tier: Optional[SubscriptionTier]) -> Dict[str, int]:
        """
        Get rate limits based on subscription tier
        
        Returns:
            Dictionary with rate limits per time window
        """
        if subscription_tier == SubscriptionTier.FREE:
            return {
                "requests_per_minute": 10,
                "requests_per_hour": 50,
                "requests_per_day": 100
            }
        elif subscription_tier == SubscriptionTier.PRO:
            return {
                "requests_per_minute": 60,
                "requests_per_hour": 500,
                "requests_per_day": 2000
            }
        elif subscription_tier == SubscriptionTier.BUSINESS:
            return {
                "requests_per_minute": 120,
                "requests_per_hour": 2000,
                "requests_per_day": 10000
            }
        elif subscription_tier == SubscriptionTier.ENTERPRISE:
            return {
                "requests_per_minute": 300,
                "requests_per_hour": 10000,
                "requests_per_day": 50000
            }
        else:
            # Anonymous/unauthenticated users
            return {
                "requests_per_minute": 5,
                "requests_per_hour": 20,
                "requests_per_day": 50
            }
    
    def _get_redis_key(self, identifier: str, window: str) -> str:
        """Generate Redis key for rate limiting"""
        return f"rate_limit:{identifier}:{window}"
    
    def _check_rate_limit_redis(self, identifier: str, limits: Dict[str, int]) -> Optional[Dict]:
        """
        Check rate limits using Redis
        
        Returns:
            None if within limits, error dict if exceeded
        """
        try:
            pipe = self.redis_client.pipeline()
            current_time = int(time.time())
            
            # Check each time window
            for window, limit in limits.items():
                if window == "requests_per_minute":
                    window_seconds = 60
                elif window == "requests_per_hour":
                    window_seconds = 3600
                elif window == "requests_per_day":
                    window_seconds = 86400
                else:
                    continue
                
                key = self._get_redis_key(identifier, window)
                window_start = current_time - window_seconds
                
                # Remove old entries
                pipe.zremrangebyscore(key, 0, window_start)
                # Count current requests
                pipe.zcard(key)
                # Add current request
                pipe.zadd(key, {str(current_time): current_time})
                # Set expiration
                pipe.expire(key, window_seconds)
            
            results = pipe.execute()
            
            # Check limits (every 4th result is the count)
            for i, (window, limit) in enumerate(limits.items()):
                count_index = i * 4 + 1  # Count result index
                if count_index < len(results):
                    current_count = results[count_index]
                    if current_count >= limit:
                        return {
                            "error": "Rate limit exceeded",
                            "window": window,
                            "limit": limit,
                            "current": current_count,
                            "reset_time": current_time + (60 if "minute" in window else 3600 if "hour" in window else 86400)
                        }
            
            return None
            
        except Exception as e:
            logger.error(f"Redis rate limiting error: {e}")
            # Fall back to memory-based rate limiting
            return self._check_rate_limit_memory(identifier, limits)
    
    def _check_rate_limit_memory(self, identifier: str, limits: Dict[str, int]) -> Optional[Dict]:
        """
        Check rate limits using in-memory storage (fallback)
        
        Returns:
            None if within limits, error dict if exceeded
        """
        current_time = time.time()
        
        if identifier not in memory_store:
            memory_store[identifier] = {}
        
        user_data = memory_store[identifier]
        
        # Check each time window
        for window, limit in limits.items():
            if window == "requests_per_minute":
                window_seconds = 60
            elif window == "requests_per_hour":
                window_seconds = 3600
            elif window == "requests_per_day":
                window_seconds = 86400
            else:
                continue
            
            # Initialize window data if not exists
            if window not in user_data:
                user_data[window] = []
            
            # Remove old requests
            user_data[window] = [
                req_time for req_time in user_data[window]
                if current_time - req_time < window_seconds
            ]
            
            # Check limit
            if len(user_data[window]) >= limit:
                return {
                    "error": "Rate limit exceeded",
                    "window": window,
                    "limit": limit,
                    "current": len(user_data[window]),
                    "reset_time": int(current_time + window_seconds)
                }
            
            # Add current request
            user_data[window].append(current_time)
        
        return None
    
    def check_rate_limit(
        self, 
        identifier: str, 
        subscription_tier: Optional[SubscriptionTier] = None
    ) -> Optional[Dict]:
        """
        Check if request is within rate limits
        
        Args:
            identifier: Unique identifier (user_id or IP address)
            subscription_tier: User's subscription tier
            
        Returns:
            None if within limits, error dict if exceeded
        """
        limits = self._get_rate_limits(subscription_tier)
        
        if self.redis_client:
            return self._check_rate_limit_redis(identifier, limits)
        else:
            return self._check_rate_limit_memory(identifier, limits)


# Global rate limiter instance
rate_limiter = RateLimiter()


async def rate_limit_middleware(request: Request, call_next):
    """
    FastAPI middleware for rate limiting
    """
    # Skip rate limiting for health checks and docs
    if request.url.path in ["/health", "/docs", "/redoc", "/openapi.json"]:
        response = await call_next(request)
        return response
    
    # Get identifier (user_id from token or IP address)
    identifier = None
    subscription_tier = None
    
    # Try to get user from token
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        from app.core.security import verify_token
        from app.services.auth import AuthService
        from app.core.database import get_db
        
        token_data = verify_token(token)
        if token_data and token_data.user_id:
            # Get user from database to check subscription tier
            try:
                db = next(get_db())
                user = AuthService.get_user_by_id(db, token_data.user_id)
                if user:
                    identifier = str(user.id)
                    subscription_tier = user.subscription_tier
            except Exception as e:
                logger.error(f"Error getting user for rate limiting: {e}")
    
    # Fall back to IP address if no authenticated user
    if not identifier:
        client_ip = request.client.host if request.client else "unknown"
        # Handle forwarded headers
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()
        identifier = f"ip:{client_ip}"
    
    # Check rate limit
    rate_limit_error = rate_limiter.check_rate_limit(identifier, subscription_tier)
    
    if rate_limit_error:
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "error": {
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": rate_limit_error["error"],
                    "details": {
                        "window": rate_limit_error["window"],
                        "limit": rate_limit_error["limit"],
                        "current": rate_limit_error["current"],
                        "reset_time": rate_limit_error["reset_time"]
                    }
                }
            },
            headers={
                "X-RateLimit-Limit": str(rate_limit_error["limit"]),
                "X-RateLimit-Remaining": str(max(0, rate_limit_error["limit"] - rate_limit_error["current"])),
                "X-RateLimit-Reset": str(rate_limit_error["reset_time"]),
                "Retry-After": str(60)  # Suggest retry after 1 minute
            }
        )
    
    # Process request
    response = await call_next(request)
    
    # Add rate limit headers to successful responses
    if subscription_tier:
        limits = rate_limiter._get_rate_limits(subscription_tier)
        response.headers["X-RateLimit-Limit"] = str(limits.get("requests_per_minute", 10))
    
    return response