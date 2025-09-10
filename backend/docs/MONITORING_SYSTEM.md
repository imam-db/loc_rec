# Monitoring, Logging, and Performance Optimization System

This document describes the comprehensive monitoring, logging, and performance optimization system implemented for the Location Intelligence API.

## Overview

The monitoring system provides:
- **Structured logging** with correlation IDs for request tracking
- **Performance monitoring** for API response times and database queries
- **Health check endpoints** for system status monitoring
- **API usage tracking** and analytics for business insights
- **Error tracking** and alerting for production issues

## Components

### 1. Structured Logging (`app/core/logging.py`)

#### Features
- JSON-formatted structured logs
- Correlation IDs for request tracking across services
- Context-aware logging with request information
- Performance metrics logging
- Error logging with stack traces

#### Usage
```python
from app.core.logging import get_correlation_id, log_error

# Get current correlation ID
correlation_id = get_correlation_id()

# Log an error with context
log_error(exception, {"user_id": "123"}, correlation_id)
```

#### Log Format
```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "level": "INFO",
  "logger": "location_intelligence.requests",
  "correlation_id": "abc123-def456-ghi789",
  "message": "Request completed: GET /api/v1/locations/score - 200 (150.25ms)",
  "request": {
    "method": "GET",
    "path": "/api/v1/locations/score",
    "user_agent": "Mozilla/5.0...",
    "ip": "192.168.1.100"
  },
  "performance": {
    "duration_ms": 150.25,
    "db_queries": 3,
    "cache_hits": 2
  }
}
```

### 2. Performance Monitoring (`app/core/monitoring.py`)

#### Features
- API endpoint response time tracking
- Database query performance monitoring
- Cache operation monitoring
- Real-time metrics collection
- Performance statistics and percentiles

#### Metrics Collected
- **API Metrics**: Response times, error rates, request counts
- **Database Metrics**: Query duration, success rates, query types
- **Cache Metrics**: Hit rates, operation counts

#### Usage
```python
from app.core.monitoring import monitor_api_call, monitor_db_query

# Monitor API call
async with monitor_api_call("/locations/score", "GET"):
    # Your API logic here
    pass

# Monitor database query
async with monitor_db_query("SELECT"):
    # Your database query here
    pass
```

### 3. Health Check Endpoints (`app/api/v1/endpoints/health.py`)

#### Available Endpoints

| Endpoint | Purpose | Response Codes |
|----------|---------|----------------|
| `/health` | Basic health check | 200 |
| `/api/v1/health/detailed` | Comprehensive health with dependencies | 200, 503 |
| `/api/v1/health/performance` | Performance metrics health | 200, 503 |
| `/api/v1/health/readiness` | Kubernetes readiness probe | 200, 503 |
| `/api/v1/health/liveness` | Kubernetes liveness probe | 200 |
| `/api/v1/health/dependencies` | External dependency status | 200, 503 |

#### Health Check Response Format
```json
{
  "status": "healthy|degraded|unhealthy",
  "timestamp": 1642248600.0,
  "version": "1.0.0",
  "checks": {
    "database": {
      "status": "healthy",
      "response_time_ms": 15.2,
      "details": "PostgreSQL connection successful"
    },
    "redis": {
      "status": "healthy",
      "response_time_ms": 2.1,
      "details": "Redis connection successful"
    }
  }
}
```

### 4. API Usage Analytics (`app/services/analytics.py`)

#### Features
- Real-time usage tracking
- Geographic usage patterns
- Business category analysis
- User behavior insights
- Performance analytics

#### Tracked Data
- API endpoint usage
- Geographic coordinates (anonymized)
- Business categories analyzed
- Response times
- Success/failure rates
- User subscription tiers

#### Usage
```python
from app.services.analytics import AnalyticsService

analytics = AnalyticsService(db)

# Track API usage
await analytics.track_api_usage(
    user_id="user123",
    endpoint="/locations/score",
    method="GET",
    lat=-7.282,
    lon=112.797,
    category="coffee_shop",
    response_time_ms=150,
    success=True
)

# Get analytics
analytics_data = await analytics.get_usage_analytics(
    start_date=datetime.now() - timedelta(days=30)
)
```

### 5. Error Tracking (`app/core/error_tracking.py`)

#### Features
- Automatic error classification
- Severity-based alerting
- Error aggregation and deduplication
- Context preservation
- Alert acknowledgment

#### Error Severities
- **CRITICAL**: Immediate alert (threshold: 1 occurrence)
- **HIGH**: Alert after 5 occurrences
- **MEDIUM**: Alert after 20 occurrences
- **LOW**: Alert after 100 occurrences

#### Error Categories
- DATABASE
- EXTERNAL_API
- VALIDATION
- AUTHENTICATION
- AUTHORIZATION
- BUSINESS_LOGIC
- SYSTEM
- UNKNOWN

#### Usage
```python
from app.core.error_tracking import track_error, ErrorSeverity, ErrorCategory

# Track an error
error_id = await track_error(
    exception,
    severity=ErrorSeverity.HIGH,
    category=ErrorCategory.DATABASE,
    context={"user_id": "123", "query": "SELECT ..."},
    user_id="user123"
)
```

## Admin Monitoring Endpoints

### Performance Monitoring
- `GET /api/v1/admin/system-performance` - Comprehensive performance metrics
- `GET /api/v1/admin/real-time-analytics` - Real-time usage analytics

### Error Tracking
- `GET /api/v1/admin/error-tracking` - Error summary and active alerts
- `GET /api/v1/admin/error-details/{error_id}` - Detailed error information
- `POST /api/v1/admin/acknowledge-alert/{alert_id}` - Acknowledge alerts

### Analytics
- `GET /api/v1/admin/analytics` - Usage analytics for specified period
- `GET /api/v1/admin/user-usage/{user_id}` - User-specific usage summary

## Configuration

### Environment Variables
```bash
# Logging
LOG_LEVEL=INFO

# Monitoring
ENABLE_PERFORMANCE_MONITORING=true
SLOW_REQUEST_THRESHOLD_MS=2000

# Error Tracking
ENABLE_ERROR_TRACKING=true
ERROR_ALERT_WEBHOOK_URL=https://hooks.slack.com/...

# Analytics
ENABLE_USAGE_ANALYTICS=true
ANALYTICS_RETENTION_DAYS=90
```

### Settings in `app/core/config.py`
```python
class Settings(BaseSettings):
    # Monitoring settings
    LOG_LEVEL: str = "INFO"
    ENABLE_PERFORMANCE_MONITORING: bool = True
    SLOW_REQUEST_THRESHOLD_MS: int = 2000
    
    # Error tracking
    ENABLE_ERROR_TRACKING: bool = True
    ERROR_ALERT_WEBHOOK_URL: Optional[str] = None
    
    # Analytics
    ENABLE_USAGE_ANALYTICS: bool = True
    ANALYTICS_RETENTION_DAYS: int = 90
```

## Middleware Integration

### Logging Middleware (`app/middleware/logging.py`)
- Adds correlation IDs to all requests
- Logs request start and completion
- Measures request duration
- Handles error logging

### Integration in `main.py`
```python
from app.middleware.logging import LoggingMiddleware

# Add logging middleware
app.add_middleware(LoggingMiddleware)
```

## Testing

### Running Monitoring Tests
```bash
# Run comprehensive monitoring tests
cd backend
python -m pytest tests/test_monitoring.py -v

# Run monitoring system validation
python test_monitoring_system.py
```

### Test Coverage
- Structured logging functionality
- Performance monitoring accuracy
- Health check endpoint responses
- Error tracking and alerting
- Analytics data collection
- End-to-end monitoring integration

## Production Deployment

### Docker Configuration
The monitoring system is automatically enabled in Docker deployments:

```dockerfile
# Environment variables for monitoring
ENV LOG_LEVEL=INFO
ENV ENABLE_PERFORMANCE_MONITORING=true
ENV ENABLE_ERROR_TRACKING=true
```

### Kubernetes Health Checks
```yaml
livenessProbe:
  httpGet:
    path: /api/v1/health/liveness
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /api/v1/health/readiness
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
```

### External Monitoring Integration

#### Prometheus Metrics (Future Enhancement)
```python
# Example metrics export
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('api_request_duration_seconds', 'Request duration')
```

#### Grafana Dashboard (Future Enhancement)
- API response time trends
- Error rate monitoring
- Geographic usage heatmaps
- User activity patterns

## Performance Targets

### API Response Times
- **95th percentile**: < 2 seconds
- **99th percentile**: < 5 seconds
- **Average**: < 1 second

### Database Queries
- **Spatial queries**: < 500ms
- **Simple lookups**: < 100ms
- **Complex aggregations**: < 1 second

### System Availability
- **Uptime target**: 99.9%
- **Error rate**: < 1%
- **Cache hit rate**: > 80%

## Troubleshooting

### Common Issues

#### High Response Times
1. Check database query performance in admin dashboard
2. Review cache hit rates
3. Analyze slow request logs
4. Check external API dependencies

#### Missing Correlation IDs
1. Verify logging middleware is properly configured
2. Check middleware order in `main.py`
3. Ensure correlation ID context is preserved in async operations

#### Error Tracking Not Working
1. Verify Redis connection for error storage
2. Check error tracking configuration
3. Review exception handler integration

### Log Analysis
```bash
# Filter logs by correlation ID
grep "correlation_id.*abc123" /var/log/app.log

# Find slow requests
grep "duration_ms.*[0-9]{4,}" /var/log/app.log

# Error analysis
grep "ERROR" /var/log/app.log | jq '.error_type' | sort | uniq -c
```

## Security Considerations

### Data Privacy
- Geographic coordinates are truncated for privacy
- User IDs are hashed in logs
- Sensitive data is excluded from error contexts

### Access Control
- Admin endpoints require Business/Enterprise subscription
- Health endpoints are publicly accessible
- Performance data excludes sensitive information

### Data Retention
- Logs are retained for 30 days
- Analytics data is retained for 90 days
- Error data is retained for 7 days

## Future Enhancements

### Planned Features
1. **Real-time Alerting**: Slack/Discord webhook integration
2. **Custom Dashboards**: Grafana integration
3. **Anomaly Detection**: ML-based performance anomaly detection
4. **Distributed Tracing**: OpenTelemetry integration
5. **Cost Monitoring**: AWS/GCP cost tracking per feature

### Metrics to Add
1. **Business Metrics**: Revenue per API call, conversion rates
2. **User Experience**: Time to first meaningful response
3. **Infrastructure**: CPU, memory, disk usage
4. **Security**: Failed authentication attempts, rate limit hits