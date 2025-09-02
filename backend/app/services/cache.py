"""
Redis caching service for location intelligence data.

This module provides caching functionality for heatmap data, location scores,
and other frequently accessed data to improve API performance.
"""

import json
import logging
from typing import Any, Dict, List, Optional
from datetime import timedelta
import redis
import pickle

from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheService:
    """Redis-based caching service for application data."""
    
    def __init__(self):
        """Initialize Redis connection."""
        try:
            self.redis_client = redis.from_url(
                settings.REDIS_URL,
                decode_responses=False,  # We'll handle encoding manually
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
            # Test connection
            self.redis_client.ping()
            logger.info("Redis connection established successfully")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {str(e)}")
            logger.warning("Continuing without Redis caching...")
            self.redis_client = None
    
    def is_available(self) -> bool:
        """Check if Redis is available."""
        if not self.redis_client:
            return False
        try:
            self.redis_client.ping()
            return True
        except Exception:
            return False
    
    def get_heatmap_data(self, city: str, category: str) -> Optional[Dict]:
        """
        Retrieve cached heatmap data.
        
        Args:
            city: City name
            category: Business category
            
        Returns:
            Cached heatmap data or None if not found
        """
        if not self.is_available():
            return None
        
        try:
            cache_key = f"heatmap:{city}:{category}"
            cached_data = self.redis_client.get(cache_key)
            
            if cached_data:
                logger.info(f"Cache hit for heatmap: {cache_key}")
                return pickle.loads(cached_data)
            
            logger.debug(f"Cache miss for heatmap: {cache_key}")
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving heatmap cache: {str(e)}")
            return None
    
    def set_heatmap_data(
        self, 
        city: str, 
        category: str, 
        data: Dict, 
        ttl_minutes: int = 30
    ) -> bool:
        """
        Cache heatmap data with TTL.
        
        Args:
            city: City name
            category: Business category
            data: Heatmap data to cache
            ttl_minutes: Time to live in minutes
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_available():
            return False
        
        try:
            cache_key = f"heatmap:{city}:{category}"
            serialized_data = pickle.dumps(data)
            
            result = self.redis_client.setex(
                cache_key,
                timedelta(minutes=ttl_minutes),
                serialized_data
            )
            
            if result:
                logger.info(f"Cached heatmap data: {cache_key} (TTL: {ttl_minutes}m)")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error caching heatmap data: {str(e)}")
            return False
    
    def get_top_areas(self, city: str, category: str) -> Optional[List[Dict]]:
        """
        Retrieve cached top areas data.
        
        Args:
            city: City name
            category: Business category
            
        Returns:
            Cached top areas data or None if not found
        """
        if not self.is_available():
            return None
        
        try:
            cache_key = f"top_areas:{city}:{category}"
            cached_data = self.redis_client.get(cache_key)
            
            if cached_data:
                logger.info(f"Cache hit for top areas: {cache_key}")
                return pickle.loads(cached_data)
            
            logger.debug(f"Cache miss for top areas: {cache_key}")
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving top areas cache: {str(e)}")
            return None
    
    def set_top_areas(
        self, 
        city: str, 
        category: str, 
        data: List[Dict], 
        ttl_minutes: int = 30
    ) -> bool:
        """
        Cache top areas data with TTL.
        
        Args:
            city: City name
            category: Business category
            data: Top areas data to cache
            ttl_minutes: Time to live in minutes
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_available():
            return False
        
        try:
            cache_key = f"top_areas:{city}:{category}"
            serialized_data = pickle.dumps(data)
            
            result = self.redis_client.setex(
                cache_key,
                timedelta(minutes=ttl_minutes),
                serialized_data
            )
            
            if result:
                logger.info(f"Cached top areas data: {cache_key} (TTL: {ttl_minutes}m)")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error caching top areas data: {str(e)}")
            return False
    
    def get_heatmap_stats(self, city: str, category: str) -> Optional[Dict]:
        """
        Retrieve cached heatmap statistics.
        
        Args:
            city: City name
            category: Business category
            
        Returns:
            Cached statistics or None if not found
        """
        if not self.is_available():
            return None
        
        try:
            cache_key = f"heatmap_stats:{city}:{category}"
            cached_data = self.redis_client.get(cache_key)
            
            if cached_data:
                logger.info(f"Cache hit for heatmap stats: {cache_key}")
                return pickle.loads(cached_data)
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving heatmap stats cache: {str(e)}")
            return None
    
    def set_heatmap_stats(
        self, 
        city: str, 
        category: str, 
        stats: Dict, 
        ttl_minutes: int = 60
    ) -> bool:
        """
        Cache heatmap statistics with TTL.
        
        Args:
            city: City name
            category: Business category
            stats: Statistics to cache
            ttl_minutes: Time to live in minutes
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_available():
            return False
        
        try:
            cache_key = f"heatmap_stats:{city}:{category}"
            serialized_data = pickle.dumps(stats)
            
            result = self.redis_client.setex(
                cache_key,
                timedelta(minutes=ttl_minutes),
                serialized_data
            )
            
            if result:
                logger.info(f"Cached heatmap stats: {cache_key} (TTL: {ttl_minutes}m)")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error caching heatmap stats: {str(e)}")
            return False
    
    def invalidate_heatmap_cache(self, city: str, category: Optional[str] = None) -> bool:
        """
        Invalidate heatmap cache for a city and optionally specific category.
        
        Args:
            city: City name
            category: Optional specific category to invalidate
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_available():
            return False
        
        try:
            if category:
                # Invalidate specific category
                patterns = [
                    f"heatmap:{city}:{category}",
                    f"top_areas:{city}:{category}",
                    f"heatmap_stats:{city}:{category}"
                ]
            else:
                # Invalidate all categories for the city
                patterns = [
                    f"heatmap:{city}:*",
                    f"top_areas:{city}:*",
                    f"heatmap_stats:{city}:*"
                ]
            
            deleted_count = 0
            for pattern in patterns:
                if "*" in pattern:
                    # Use scan for pattern matching
                    keys = []
                    for key in self.redis_client.scan_iter(match=pattern):
                        keys.append(key)
                    if keys:
                        deleted_count += self.redis_client.delete(*keys)
                else:
                    # Direct key deletion
                    deleted_count += self.redis_client.delete(pattern)
            
            logger.info(f"Invalidated {deleted_count} cache keys for city: {city}, category: {category}")
            return True
            
        except Exception as e:
            logger.error(f"Error invalidating heatmap cache: {str(e)}")
            return False
    
    def get_cache_info(self) -> Dict[str, Any]:
        """
        Get Redis cache information and statistics.
        
        Returns:
            Dictionary with cache information
        """
        if not self.is_available():
            return {"status": "unavailable", "error": "Redis not connected"}
        
        try:
            info = self.redis_client.info()
            
            # Count our application keys
            heatmap_keys = len(list(self.redis_client.scan_iter(match="heatmap:*")))
            top_areas_keys = len(list(self.redis_client.scan_iter(match="top_areas:*")))
            stats_keys = len(list(self.redis_client.scan_iter(match="heatmap_stats:*")))
            
            return {
                "status": "available",
                "redis_version": info.get("redis_version"),
                "used_memory_human": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "total_keys": info.get("db0", {}).get("keys", 0),
                "application_keys": {
                    "heatmap_keys": heatmap_keys,
                    "top_areas_keys": top_areas_keys,
                    "stats_keys": stats_keys,
                    "total": heatmap_keys + top_areas_keys + stats_keys
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting cache info: {str(e)}")
            return {"status": "error", "error": str(e)}


# Global cache service instance
cache_service = CacheService()