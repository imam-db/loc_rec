"""
Performance monitoring utilities for API response times and database queries.
"""
import time
from contextlib import asynccontextmanager, contextmanager
from typing import Any, Dict, List, Optional
from collections import defaultdict, deque
from datetime import datetime, timedelta
import asyncio
import logging

from app.core.logging import get_correlation_id, log_database_query


class PerformanceMetrics:
    """Thread-safe performance metrics collector."""
    
    def __init__(self, max_samples: int = 1000):
        self.max_samples = max_samples
        self._api_metrics = defaultdict(lambda: deque(maxlen=max_samples))
        self._db_metrics = defaultdict(lambda: deque(maxlen=max_samples))
        self._cache_metrics = defaultdict(lambda: deque(maxlen=max_samples))
        self._error_counts = defaultdict(int)
        self._lock = asyncio.Lock()
    
    async def record_api_call(self, endpoint: str, method: str, duration_ms: float, status_code: int) -> None:
        """Record API call metrics."""
        async with self._lock:
            key = f"{method}:{endpoint}"
            self._api_metrics[key].append({
                'timestamp': datetime.utcnow(),
                'duration_ms': duration_ms,
                'status_code': status_code
            })
            
            if status_code >= 400:
                self._error_counts[key] += 1
    
    async def record_db_query(self, query_type: str, duration_ms: float, success: bool = True) -> None:
        """Record database query metrics."""
        async with self._lock:
            self._db_metrics[query_type].append({
                'timestamp': datetime.utcnow(),
                'duration_ms': duration_ms,
                'success': success
            })
    
    async def record_cache_operation(self, operation: str, hit: bool, duration_ms: float = 0) -> None:
        """Record cache operation metrics."""
        async with self._lock:
            self._cache_metrics[operation].append({
                'timestamp': datetime.utcnow(),
                'hit': hit,
                'duration_ms': duration_ms
            })
    
    async def get_api_stats(self, endpoint: Optional[str] = None, minutes: int = 60) -> Dict[str, Any]:
        """Get API performance statistics."""
        async with self._lock:
            cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
            stats = {}
            
            metrics_to_check = self._api_metrics
            if endpoint:
                metrics_to_check = {k: v for k, v in self._api_metrics.items() if endpoint in k}
            
            for key, metrics in metrics_to_check.items():
                recent_metrics = [m for m in metrics if m['timestamp'] > cutoff_time]
                
                if recent_metrics:
                    durations = [m['duration_ms'] for m in recent_metrics]
                    error_count = sum(1 for m in recent_metrics if m['status_code'] >= 400)
                    
                    stats[key] = {
                        'total_requests': len(recent_metrics),
                        'avg_response_time_ms': sum(durations) / len(durations),
                        'min_response_time_ms': min(durations),
                        'max_response_time_ms': max(durations),
                        'p95_response_time_ms': self._percentile(durations, 95),
                        'p99_response_time_ms': self._percentile(durations, 99),
                        'error_rate': error_count / len(recent_metrics) if recent_metrics else 0,
                        'requests_per_minute': len(recent_metrics) / minutes
                    }
            
            return stats
    
    async def get_db_stats(self, minutes: int = 60) -> Dict[str, Any]:
        """Get database performance statistics."""
        async with self._lock:
            cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
            stats = {}
            
            for query_type, metrics in self._db_metrics.items():
                recent_metrics = [m for m in metrics if m['timestamp'] > cutoff_time]
                
                if recent_metrics:
                    durations = [m['duration_ms'] for m in recent_metrics]
                    success_count = sum(1 for m in recent_metrics if m['success'])
                    
                    stats[query_type] = {
                        'total_queries': len(recent_metrics),
                        'avg_duration_ms': sum(durations) / len(durations),
                        'min_duration_ms': min(durations),
                        'max_duration_ms': max(durations),
                        'p95_duration_ms': self._percentile(durations, 95),
                        'success_rate': success_count / len(recent_metrics) if recent_metrics else 0,
                        'queries_per_minute': len(recent_metrics) / minutes
                    }
            
            return stats
    
    async def get_cache_stats(self, minutes: int = 60) -> Dict[str, Any]:
        """Get cache performance statistics."""
        async with self._lock:
            cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
            stats = {}
            
            for operation, metrics in self._cache_metrics.items():
                recent_metrics = [m for m in metrics if m['timestamp'] > cutoff_time]
                
                if recent_metrics:
                    hit_count = sum(1 for m in recent_metrics if m['hit'])
                    
                    stats[operation] = {
                        'total_operations': len(recent_metrics),
                        'hit_rate': hit_count / len(recent_metrics) if recent_metrics else 0,
                        'operations_per_minute': len(recent_metrics) / minutes
                    }
            
            return stats
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of a list of numbers."""
        if not data:
            return 0
        
        sorted_data = sorted(data)
        index = (percentile / 100) * (len(sorted_data) - 1)
        
        if index.is_integer():
            return sorted_data[int(index)]
        else:
            lower = sorted_data[int(index)]
            upper = sorted_data[int(index) + 1]
            return lower + (upper - lower) * (index - int(index))


# Global metrics instance
metrics = PerformanceMetrics()


@asynccontextmanager
async def monitor_api_call(endpoint: str, method: str):
    """Context manager to monitor API call performance."""
    start_time = time.time()
    status_code = 200
    
    try:
        yield
    except Exception as e:
        status_code = getattr(e, 'status_code', 500)
        raise
    finally:
        duration_ms = (time.time() - start_time) * 1000
        await metrics.record_api_call(endpoint, method, duration_ms, status_code)


@asynccontextmanager
async def monitor_db_query(query_type: str):
    """Context manager to monitor database query performance."""
    start_time = time.time()
    success = True
    
    try:
        yield
    except Exception:
        success = False
        raise
    finally:
        duration_ms = (time.time() - start_time) * 1000
        await metrics.record_db_query(query_type, duration_ms, success)
        
        # Also log to structured logging
        correlation_id = get_correlation_id()
        log_database_query(query_type, duration_ms, correlation_id)


@contextmanager
def monitor_cache_operation(operation: str):
    """Context manager to monitor cache operations."""
    start_time = time.time()
    hit = False
    
    try:
        result = yield
        hit = result is not None
        return result
    finally:
        duration_ms = (time.time() - start_time) * 1000
        # Use asyncio.create_task to avoid blocking
        asyncio.create_task(metrics.record_cache_operation(operation, hit, duration_ms))


class DatabaseQueryMonitor:
    """Monitor database queries with automatic logging."""
    
    def __init__(self, db_session):
        self.db_session = db_session
        self.query_count = 0
        self.total_duration = 0
    
    async def execute_query(self, query: str, params: Optional[Dict] = None):
        """Execute a database query with monitoring."""
        async with monitor_db_query(query.split()[0].upper() if query else 'UNKNOWN'):
            self.query_count += 1
            start_time = time.time()
            
            try:
                if params:
                    result = await self.db_session.execute(query, params)
                else:
                    result = await self.db_session.execute(query)
                
                duration = time.time() - start_time
                self.total_duration += duration
                
                return result
                
            except Exception as e:
                logging.getLogger("location_intelligence.database").error(
                    f"Database query failed: {str(e)}",
                    extra={'correlation_id': get_correlation_id()}
                )
                raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get query statistics for this session."""
        return {
            'query_count': self.query_count,
            'total_duration_ms': self.total_duration * 1000,
            'avg_duration_ms': (self.total_duration / self.query_count * 1000) if self.query_count > 0 else 0
        }


def monitor_api_performance(endpoint: str, method: str):
    """Decorator to monitor API performance."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            async with monitor_api_call(endpoint, method):
                return await func(*args, **kwargs)
        return wrapper
    return decorator


async def get_system_performance_summary() -> Dict[str, Any]:
    """Get comprehensive system performance summary."""
    api_stats = await metrics.get_api_stats()
    db_stats = await metrics.get_db_stats()
    cache_stats = await metrics.get_cache_stats()
    
    return {
        'timestamp': datetime.utcnow().isoformat(),
        'api_performance': api_stats,
        'database_performance': db_stats,
        'cache_performance': cache_stats,
        'summary': {
            'total_api_endpoints': len(api_stats),
            'avg_api_response_time': sum(s['avg_response_time_ms'] for s in api_stats.values()) / len(api_stats) if api_stats else 0,
            'total_db_query_types': len(db_stats),
            'avg_db_query_time': sum(s['avg_duration_ms'] for s in db_stats.values()) / len(db_stats) if db_stats else 0,
            'overall_cache_hit_rate': sum(s['hit_rate'] for s in cache_stats.values()) / len(cache_stats) if cache_stats else 0
        }
    }