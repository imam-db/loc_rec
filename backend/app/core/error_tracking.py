"""
Error tracking and alerting system for production issues.
"""
import json
import traceback
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from collections import defaultdict, deque
from enum import Enum

from app.core.logging import get_correlation_id, log_error
from app.services.cache import cache_service


class ErrorSeverity(str, Enum):
    """Error severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorCategory(str, Enum):
    """Error categories for classification."""
    DATABASE = "database"
    EXTERNAL_API = "external_api"
    VALIDATION = "validation"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    BUSINESS_LOGIC = "business_logic"
    SYSTEM = "system"
    UNKNOWN = "unknown"


class ErrorTracker:
    """Centralized error tracking and alerting system."""
    
    def __init__(self):
        self.error_counts = defaultdict(int)
        self.recent_errors = deque(maxlen=1000)
        self.alert_thresholds = {
            ErrorSeverity.CRITICAL: 1,  # Alert immediately
            ErrorSeverity.HIGH: 5,      # Alert after 5 occurrences
            ErrorSeverity.MEDIUM: 20,   # Alert after 20 occurrences
            ErrorSeverity.LOW: 100      # Alert after 100 occurrences
        }
    
    async def track_error(
        self,
        error: Exception,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        category: ErrorCategory = ErrorCategory.UNKNOWN,
        context: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        correlation_id: Optional[str] = None
    ) -> str:
        """Track an error occurrence and trigger alerts if necessary."""
        
        error_id = f"error_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{id(error)}"
        correlation_id = correlation_id or get_correlation_id()
        
        error_data = {
            "error_id": error_id,
            "timestamp": datetime.utcnow().isoformat(),
            "correlation_id": correlation_id,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "severity": severity.value,
            "category": category.value,
            "user_id": user_id,
            "context": context or {},
            "traceback": traceback.format_exc(),
            "stack_trace": traceback.format_exception(type(error), error, error.__traceback__)
        }
        
        # Store error in memory for immediate access
        self.recent_errors.append(error_data)
        
        # Increment error count for this error type
        error_key = f"{type(error).__name__}:{category.value}"
        self.error_counts[error_key] += 1
        
        # Store in Redis for persistence and cross-instance sharing
        await self._store_error_in_redis(error_data)
        
        # Log the error using structured logging
        log_error(error, context, correlation_id)
        
        # Check if we need to trigger alerts
        await self._check_alert_thresholds(error_key, severity, error_data)
        
        return error_id
    
    async def _store_error_in_redis(self, error_data: Dict[str, Any]) -> None:
        """Store error data in Redis for persistence."""
        try:
            redis_client = cache_service.redis_client
            
            # Store individual error
            error_key = f"error:{error_data['error_id']}"
            await redis_client.setex(
                error_key,
                7 * 24 * 3600,  # 7 days TTL
                json.dumps(error_data, default=str)
            )
            
            # Add to error list for the day
            today = datetime.utcnow().strftime("%Y-%m-%d")
            daily_errors_key = f"errors:daily:{today}"
            await redis_client.lpush(daily_errors_key, error_data['error_id'])
            await redis_client.expire(daily_errors_key, 30 * 24 * 3600)  # 30 days TTL
            
            # Update error counters
            error_type_key = f"error_count:{error_data['error_type']}:{error_data['category']}"
            await redis_client.incr(error_type_key)
            await redis_client.expire(error_type_key, 24 * 3600)  # 24 hours TTL
            
            # Update hourly error counts
            hour = datetime.utcnow().strftime("%Y-%m-%d-%H")
            hourly_key = f"errors:hourly:{hour}"
            await redis_client.hincrby(hourly_key, error_data['severity'], 1)
            await redis_client.expire(hourly_key, 7 * 24 * 3600)  # 7 days TTL
            
        except Exception as e:
            # Don't fail the original request if error storage fails
            import logging
            logging.getLogger("location_intelligence.error_tracking").warning(
                f"Failed to store error in Redis: {str(e)}"
            )
    
    async def _check_alert_thresholds(
        self,
        error_key: str,
        severity: ErrorSeverity,
        error_data: Dict[str, Any]
    ) -> None:
        """Check if error count exceeds alert thresholds."""
        error_count = self.error_counts[error_key]
        threshold = self.alert_thresholds.get(severity, 50)
        
        if error_count >= threshold:
            await self._trigger_alert(error_key, error_count, severity, error_data)
    
    async def _trigger_alert(
        self,
        error_key: str,
        error_count: int,
        severity: ErrorSeverity,
        error_data: Dict[str, Any]
    ) -> None:
        """Trigger an alert for high error rates."""
        alert_data = {
            "alert_id": f"alert_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.utcnow().isoformat(),
            "error_key": error_key,
            "error_count": error_count,
            "severity": severity.value,
            "recent_error": error_data,
            "alert_type": "error_threshold_exceeded"
        }
        
        # Store alert in Redis
        try:
            redis_client = cache_service.redis_client
            alert_key = f"alert:{alert_data['alert_id']}"
            await redis_client.setex(
                alert_key,
                7 * 24 * 3600,  # 7 days TTL
                json.dumps(alert_data, default=str)
            )
            
            # Add to alerts list
            await redis_client.lpush("alerts:active", alert_data['alert_id'])
            await redis_client.ltrim("alerts:active", 0, 99)  # Keep last 100 alerts
            
        except Exception as e:
            import logging
            logging.getLogger("location_intelligence.error_tracking").error(
                f"Failed to store alert: {str(e)}"
            )
        
        # Log the alert
        import logging
        logging.getLogger("location_intelligence.alerts").critical(
            f"ALERT: {error_key} has occurred {error_count} times (severity: {severity.value})",
            extra={
                "correlation_id": error_data.get("correlation_id"),
                "alert_data": alert_data
            }
        )
        
        # Here you could integrate with external alerting systems like:
        # - Slack webhooks
        # - Email notifications
        # - PagerDuty
        # - Discord webhooks
        # For now, we'll just log the alert
    
    async def get_error_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get error summary for the specified time period."""
        try:
            redis_client = cache_service.redis_client
            
            # Get hourly error counts
            hourly_errors = {}
            now = datetime.utcnow()
            
            for i in range(hours):
                hour_time = now - timedelta(hours=i)
                hour_key = hour_time.strftime("%Y-%m-%d-%H")
                hourly_key = f"errors:hourly:{hour_key}"
                
                hour_data = await redis_client.hgetall(hourly_key)
                if hour_data:
                    hourly_errors[hour_key] = {
                        k.decode(): int(v.decode()) for k, v in hour_data.items()
                    }
                else:
                    hourly_errors[hour_key] = {}
            
            # Calculate totals
            total_errors = 0
            severity_totals = defaultdict(int)
            
            for hour_data in hourly_errors.values():
                for severity, count in hour_data.items():
                    severity_totals[severity] += count
                    total_errors += count
            
            # Get recent errors from memory
            recent_errors = list(self.recent_errors)[-50:]  # Last 50 errors
            
            return {
                "period_hours": hours,
                "total_errors": total_errors,
                "severity_breakdown": dict(severity_totals),
                "hourly_breakdown": hourly_errors,
                "recent_errors": recent_errors,
                "error_rate_per_hour": total_errors / hours if hours > 0 else 0
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "message": "Failed to retrieve error summary"
            }
    
    async def get_error_details(self, error_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific error."""
        try:
            redis_client = cache_service.redis_client
            error_key = f"error:{error_id}"
            
            error_data = await redis_client.get(error_key)
            if error_data:
                return json.loads(error_data.decode())
            
            return None
            
        except Exception as e:
            return {
                "error": str(e),
                "message": f"Failed to retrieve error details for {error_id}"
            }
    
    async def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get list of active alerts."""
        try:
            redis_client = cache_service.redis_client
            
            # Get alert IDs
            alert_ids = await redis_client.lrange("alerts:active", 0, -1)
            alerts = []
            
            for alert_id in alert_ids:
                alert_key = f"alert:{alert_id.decode()}"
                alert_data = await redis_client.get(alert_key)
                
                if alert_data:
                    alerts.append(json.loads(alert_data.decode()))
            
            return alerts
            
        except Exception as e:
            return [{
                "error": str(e),
                "message": "Failed to retrieve active alerts"
            }]
    
    async def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> bool:
        """Acknowledge an alert."""
        try:
            redis_client = cache_service.redis_client
            alert_key = f"alert:{alert_id}"
            
            alert_data = await redis_client.get(alert_key)
            if alert_data:
                alert_dict = json.loads(alert_data.decode())
                alert_dict["acknowledged"] = True
                alert_dict["acknowledged_by"] = acknowledged_by
                alert_dict["acknowledged_at"] = datetime.utcnow().isoformat()
                
                await redis_client.setex(
                    alert_key,
                    7 * 24 * 3600,  # 7 days TTL
                    json.dumps(alert_dict, default=str)
                )
                
                return True
            
            return False
            
        except Exception as e:
            import logging
            logging.getLogger("location_intelligence.error_tracking").error(
                f"Failed to acknowledge alert {alert_id}: {str(e)}"
            )
            return False


# Global error tracker instance
error_tracker = ErrorTracker()


async def track_error(
    error: Exception,
    severity: ErrorSeverity = ErrorSeverity.MEDIUM,
    category: ErrorCategory = ErrorCategory.UNKNOWN,
    context: Optional[Dict[str, Any]] = None,
    user_id: Optional[str] = None,
    correlation_id: Optional[str] = None
) -> str:
    """Convenience function to track errors."""
    return await error_tracker.track_error(
        error, severity, category, context, user_id, correlation_id
    )


async def get_error_summary(hours: int = 24) -> Dict[str, Any]:
    """Convenience function to get error summary."""
    return await error_tracker.get_error_summary(hours)


async def get_active_alerts() -> List[Dict[str, Any]]:
    """Convenience function to get active alerts."""
    return await error_tracker.get_active_alerts()