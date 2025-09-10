"""
API usage tracking and analytics service for business insights.
"""
import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from collections import defaultdict

from sqlalchemy import and_, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.future import select

from app.core.logging import get_correlation_id
from app.models.user import APIUsage, User
from app.services.cache import cache_service


class AnalyticsService:
    """Service for tracking and analyzing API usage patterns."""
    
    def __init__(self, db: Optional[AsyncSession] = None):
        self.db = db
    
    async def track_api_usage(
        self,
        user_id: Optional[str],
        endpoint: str,
        method: str,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        category: Optional[str] = None,
        response_time_ms: Optional[int] = None,
        success: bool = True,
        correlation_id: Optional[str] = None
    ) -> None:
        """Track API usage for analytics and rate limiting."""
        
        usage_record = APIUsage(
            user_id=user_id,
            endpoint=endpoint,
            method=method,
            lat=lat,
            lon=lon,
            category=category,
            response_time_ms=response_time_ms,
            success=success,
            correlation_id=correlation_id or get_correlation_id(),
            created_at=datetime.utcnow()
        )
        
        self.db.add(usage_record)
        await self.db.commit()
        
        # Also cache recent usage for real-time analytics
        await self._cache_usage_metrics(endpoint, method, success, response_time_ms)
    
    async def _cache_usage_metrics(
        self,
        endpoint: str,
        method: str,
        success: bool,
        response_time_ms: Optional[int]
    ) -> None:
        """Cache usage metrics in Redis for real-time analytics."""
        try:
            redis_client = cache_service.redis_client
            
            # Create cache keys
            today = datetime.utcnow().strftime("%Y-%m-%d")
            hour = datetime.utcnow().strftime("%Y-%m-%d-%H")
            
            endpoint_key = f"analytics:endpoint:{endpoint}:{method}"
            daily_key = f"analytics:daily:{today}"
            hourly_key = f"analytics:hourly:{hour}"
            
            # Increment counters
            await redis_client.hincrby(endpoint_key, "total_requests", 1)
            await redis_client.hincrby(daily_key, "total_requests", 1)
            await redis_client.hincrby(hourly_key, "total_requests", 1)
            
            if success:
                await redis_client.hincrby(endpoint_key, "successful_requests", 1)
                await redis_client.hincrby(daily_key, "successful_requests", 1)
                await redis_client.hincrby(hourly_key, "successful_requests", 1)
            else:
                await redis_client.hincrby(endpoint_key, "failed_requests", 1)
                await redis_client.hincrby(daily_key, "failed_requests", 1)
                await redis_client.hincrby(hourly_key, "failed_requests", 1)
            
            # Track response times
            if response_time_ms is not None:
                await redis_client.lpush(f"{endpoint_key}:response_times", response_time_ms)
                await redis_client.ltrim(f"{endpoint_key}:response_times", 0, 999)  # Keep last 1000
            
            # Set expiration (7 days for endpoint metrics, 30 days for daily/hourly)
            await redis_client.expire(endpoint_key, 7 * 24 * 3600)
            await redis_client.expire(daily_key, 30 * 24 * 3600)
            await redis_client.expire(hourly_key, 30 * 24 * 3600)
            
        except Exception as e:
            # Don't fail the request if caching fails
            import logging
            logging.getLogger("location_intelligence.analytics").warning(
                f"Failed to cache usage metrics: {str(e)}"
            )
    
    async def get_usage_analytics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        user_id: Optional[str] = None,
        endpoint: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get comprehensive usage analytics."""
        
        if not start_date:
            start_date = datetime.utcnow() - timedelta(days=30)
        if not end_date:
            end_date = datetime.utcnow()
        
        # Build base query
        query = select(APIUsage).filter(
            and_(
                APIUsage.created_at >= start_date,
                APIUsage.created_at <= end_date
            )
        )
        
        if user_id:
            query = query.filter(APIUsage.user_id == user_id)
        if endpoint:
            query = query.filter(APIUsage.endpoint == endpoint)
        
        # Get all usage records
        result = await self.db.execute(query)
        usage_records = result.scalars().all()
        
        # Calculate analytics
        analytics = {
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            "summary": self._calculate_summary_stats(usage_records),
            "endpoints": self._calculate_endpoint_stats(usage_records),
            "users": await self._calculate_user_stats(usage_records),
            "geographic": self._calculate_geographic_stats(usage_records),
            "temporal": self._calculate_temporal_stats(usage_records),
            "business_categories": self._calculate_category_stats(usage_records)
        }
        
        return analytics
    
    def _calculate_summary_stats(self, usage_records: List[APIUsage]) -> Dict[str, Any]:
        """Calculate overall summary statistics."""
        if not usage_records:
            return {
                "total_requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "success_rate": 0,
                "avg_response_time_ms": 0,
                "unique_users": 0
            }
        
        total_requests = len(usage_records)
        successful_requests = sum(1 for r in usage_records if r.success)
        failed_requests = total_requests - successful_requests
        
        response_times = [r.response_time_ms for r in usage_records if r.response_time_ms is not None]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        unique_users = len(set(r.user_id for r in usage_records if r.user_id))
        
        return {
            "total_requests": total_requests,
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "success_rate": successful_requests / total_requests if total_requests > 0 else 0,
            "avg_response_time_ms": avg_response_time,
            "unique_users": unique_users
        }
    
    def _calculate_endpoint_stats(self, usage_records: List[APIUsage]) -> Dict[str, Any]:
        """Calculate per-endpoint statistics."""
        endpoint_stats = defaultdict(lambda: {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "response_times": []
        })
        
        for record in usage_records:
            key = f"{record.method} {record.endpoint}"
            endpoint_stats[key]["total_requests"] += 1
            
            if record.success:
                endpoint_stats[key]["successful_requests"] += 1
            else:
                endpoint_stats[key]["failed_requests"] += 1
            
            if record.response_time_ms is not None:
                endpoint_stats[key]["response_times"].append(record.response_time_ms)
        
        # Calculate derived metrics
        for key, stats in endpoint_stats.items():
            total = stats["total_requests"]
            stats["success_rate"] = stats["successful_requests"] / total if total > 0 else 0
            
            response_times = stats["response_times"]
            if response_times:
                stats["avg_response_time_ms"] = sum(response_times) / len(response_times)
                stats["min_response_time_ms"] = min(response_times)
                stats["max_response_time_ms"] = max(response_times)
            else:
                stats["avg_response_time_ms"] = 0
                stats["min_response_time_ms"] = 0
                stats["max_response_time_ms"] = 0
            
            # Remove raw response times from output
            del stats["response_times"]
        
        return dict(endpoint_stats)
    
    async def _calculate_user_stats(self, usage_records: List[APIUsage]) -> Dict[str, Any]:
        """Calculate user-related statistics."""
        user_usage = defaultdict(int)
        subscription_usage = defaultdict(int)
        
        for record in usage_records:
            if record.user_id:
                user_usage[record.user_id] += 1
        
        # Get user subscription information
        if user_usage:
            user_query = select(User).filter(User.id.in_(user_usage.keys()))
            result = await self.db.execute(user_query)
            users = result.scalars().all()
            
            for user in users:
                subscription_usage[user.subscription_tier] += user_usage[user.id]
        
        # Calculate top users
        top_users = sorted(user_usage.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "total_users": len(user_usage),
            "subscription_usage": dict(subscription_usage),
            "top_users": [{"user_id": uid, "requests": count} for uid, count in top_users],
            "anonymous_requests": sum(1 for r in usage_records if not r.user_id)
        }
    
    def _calculate_geographic_stats(self, usage_records: List[APIUsage]) -> Dict[str, Any]:
        """Calculate geographic usage patterns."""
        location_requests = [r for r in usage_records if r.lat is not None and r.lon is not None]
        
        if not location_requests:
            return {"total_location_requests": 0}
        
        # Simple geographic clustering (could be enhanced with proper clustering algorithms)
        lat_values = [r.lat for r in location_requests]
        lon_values = [r.lon for r in location_requests]
        
        return {
            "total_location_requests": len(location_requests),
            "geographic_bounds": {
                "min_lat": min(lat_values),
                "max_lat": max(lat_values),
                "min_lon": min(lon_values),
                "max_lon": max(lon_values),
                "center_lat": sum(lat_values) / len(lat_values),
                "center_lon": sum(lon_values) / len(lon_values)
            }
        }
    
    def _calculate_temporal_stats(self, usage_records: List[APIUsage]) -> Dict[str, Any]:
        """Calculate temporal usage patterns."""
        hourly_usage = defaultdict(int)
        daily_usage = defaultdict(int)
        
        for record in usage_records:
            hour = record.created_at.hour
            day = record.created_at.strftime("%Y-%m-%d")
            
            hourly_usage[hour] += 1
            daily_usage[day] += 1
        
        return {
            "hourly_distribution": dict(hourly_usage),
            "daily_usage": dict(daily_usage),
            "peak_hour": max(hourly_usage.items(), key=lambda x: x[1])[0] if hourly_usage else None,
            "peak_day": max(daily_usage.items(), key=lambda x: x[1])[0] if daily_usage else None
        }
    
    def _calculate_category_stats(self, usage_records: List[APIUsage]) -> Dict[str, Any]:
        """Calculate business category usage statistics."""
        category_usage = defaultdict(int)
        
        for record in usage_records:
            if record.category:
                category_usage[record.category] += 1
        
        total_category_requests = sum(category_usage.values())
        
        # Calculate percentages
        category_percentages = {}
        for category, count in category_usage.items():
            category_percentages[category] = {
                "requests": count,
                "percentage": (count / total_category_requests * 100) if total_category_requests > 0 else 0
            }
        
        return {
            "total_category_requests": total_category_requests,
            "category_distribution": category_percentages,
            "most_popular_category": max(category_usage.items(), key=lambda x: x[1])[0] if category_usage else None
        }
    
    async def get_real_time_metrics(self) -> Dict[str, Any]:
        """Get real-time metrics from Redis cache."""
        try:
            redis_client = cache_service.redis_client
            
            # Get current hour and day keys
            now = datetime.utcnow()
            today = now.strftime("%Y-%m-%d")
            current_hour = now.strftime("%Y-%m-%d-%H")
            
            daily_key = f"analytics:daily:{today}"
            hourly_key = f"analytics:hourly:{current_hour}"
            
            # Get metrics
            daily_metrics = await redis_client.hgetall(daily_key)
            hourly_metrics = await redis_client.hgetall(hourly_key)
            
            # Convert bytes to strings and integers
            daily_data = {k.decode(): int(v.decode()) for k, v in daily_metrics.items()}
            hourly_data = {k.decode(): int(v.decode()) for k, v in hourly_metrics.items()}
            
            return {
                "timestamp": now.isoformat(),
                "today": daily_data,
                "current_hour": hourly_data,
                "success_rate_today": (
                    daily_data.get("successful_requests", 0) / daily_data.get("total_requests", 1)
                ) if daily_data.get("total_requests", 0) > 0 else 0,
                "success_rate_hour": (
                    hourly_data.get("successful_requests", 0) / hourly_data.get("total_requests", 1)
                ) if hourly_data.get("total_requests", 0) > 0 else 0
            }
            
        except Exception as e:
            return {
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
                "message": "Real-time metrics unavailable"
            }
    
    async def get_user_usage_summary(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Get usage summary for a specific user."""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        query = select(APIUsage).filter(
            and_(
                APIUsage.user_id == user_id,
                APIUsage.created_at >= start_date
            )
        )
        result = await self.db.execute(query)
        usage_records = result.scalars().all()
        
        if not usage_records:
            return {
                "user_id": user_id,
                "period_days": days,
                "total_requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "success_rate": 0,
                "avg_response_time_ms": 0,
                "most_used_endpoint": None,
                "most_analyzed_category": None
            }
        
        total_requests = len(usage_records)
        successful_requests = sum(1 for r in usage_records if r.success)
        
        response_times = [r.response_time_ms for r in usage_records if r.response_time_ms is not None]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Most used endpoint
        endpoint_usage = defaultdict(int)
        for record in usage_records:
            endpoint_usage[f"{record.method} {record.endpoint}"] += 1
        most_used_endpoint = max(endpoint_usage.items(), key=lambda x: x[1])[0] if endpoint_usage else None
        
        # Most analyzed category
        category_usage = defaultdict(int)
        for record in usage_records:
            if record.category:
                category_usage[record.category] += 1
        most_analyzed_category = max(category_usage.items(), key=lambda x: x[1])[0] if category_usage else None
        
        return {
            "user_id": user_id,
            "period_days": days,
            "total_requests": total_requests,
            "successful_requests": successful_requests,
            "failed_requests": total_requests - successful_requests,
            "success_rate": successful_requests / total_requests if total_requests > 0 else 0,
            "avg_response_time_ms": avg_response_time,
            "most_used_endpoint": most_used_endpoint,
            "most_analyzed_category": most_analyzed_category,
            "daily_usage": self._calculate_temporal_stats(usage_records)["daily_usage"]
        }


# Global analytics service instance
analytics_service = AnalyticsService()