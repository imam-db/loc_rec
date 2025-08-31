# Design Document

## Overview

The Location Intelligence MVP is a web-based application that provides business location scoring and analysis for the Surabaya market. The system consists of a Next.js frontend with interactive mapping capabilities and a FastAPI backend with PostgreSQL/PostGIS for spatial data processing. The application uses dummy data with realistic statistical distributions to validate the product concept before implementing real data sources.

The design follows a microservices-ready architecture while maintaining simplicity for MVP deployment. The system is optimized for mobile-first usage, supporting field-based location scouting with responsive design and touch-friendly interfaces.

## Architecture

### System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        A[Web Browser]
        B[Mobile Browser]
    end
    
    subgraph "Frontend Layer"
        C[Next.js 14 App]
        D[MapLibre GL JS]
        E[Zustand Store]
    end
    
    subgraph "Backend Layer"
        F[FastAPI Server]
        G[Authentication Service]
        H[Scoring Engine]
    end
    
    subgraph "Data Layer"
        I[PostgreSQL + PostGIS]
        J[Redis Cache]
        K[H3 Spatial Index]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    F --> G
    F --> H
    H --> I
    F --> J
    I --> K
```

### Technology Stack

**Frontend:**
- Next.js 14 with App Router for SSR and SEO optimization
- TypeScript for type safety and developer experience
- MapLibre GL JS for open-source mapping without licensing costs
- Tailwind CSS + Shadcn/ui for consistent design system
- Zustand for lightweight state management
- TanStack Query for server state and caching

**Backend:**
- FastAPI for high-performance async API with auto-generated documentation
- Python 3.11+ with type hints for maintainable code
- SQLAlchemy 2.0 with GeoAlchemy2 for spatial ORM operations
- Pydantic for request/response validation and serialization

**Database:**
- PostgreSQL 15+ with PostGIS extension for spatial operations
- H3 hexagonal indexing system (resolution 8, ~0.7km² per hex)
- Redis for API response caching and session management

**Deployment:**
- Vercel for frontend deployment with global CDN
- Railway for backend and database hosting (MVP phase)
- Docker containerization for consistent environments

## Components and Interfaces

### Frontend Components

#### Map Components
```typescript
// MapContainer.tsx - Main map wrapper component
interface MapContainerProps {
  onLocationSelect: (lat: number, lon: number) => void;
  heatmapData?: HeatmapData[];
  selectedLocations?: Location[];
  mode: 'single' | 'heatmap' | 'compare' | 'multi-branch';
}

// LocationPin.tsx - Interactive location markers
interface LocationPinProps {
  location: Location;
  score: number;
  isSelected: boolean;
  onClick: () => void;
}

// HeatmapLayer.tsx - Heatmap visualization overlay
interface HeatmapLayerProps {
  data: HexScore[];
  category: BusinessCategory;
  opacity: number;
}
```

#### Analysis Components
```typescript
// ScoreCard.tsx - Display location analysis results
interface ScoreCardProps {
  score: number;
  factors: ScoreFactor[];
  recommendation: string;
  confidence: number;
}

// ComparisonTable.tsx - Side-by-side location comparison
interface ComparisonTableProps {
  locations: LocationAnalysis[];
  onLocationRemove: (id: string) => void;
}

// BusinessRecommendations.tsx - Budget-based business suggestions
interface BusinessRecommendationsProps {
  budget: number;
  recommendations: BusinessRecommendation[];
}
```

### Backend API Interfaces

#### Core Scoring API
```python
# Location scoring endpoint
@router.get("/score", response_model=LocationScore)
async def get_location_score(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    category: BusinessCategory = Query(...),
    db: Session = Depends(get_db)
) -> LocationScore

# Heatmap data endpoint
@router.get("/heatmap", response_model=HeatmapResponse)
async def get_heatmap_data(
    city: str = Query(...),
    category: BusinessCategory = Query(...),
    db: Session = Depends(get_db)
) -> HeatmapResponse
```

#### Multi-location Analysis
```python
# Location comparison endpoint
@router.get("/compare", response_model=ComparisonResponse)
async def compare_locations(
    locations: List[LocationInput] = Query(...),
    category: BusinessCategory = Query(...),
    db: Session = Depends(get_db)
) -> ComparisonResponse

# Multi-branch optimization endpoint
@router.post("/multi-branch", response_model=MultiBranchResponse)
async def optimize_multi_branch(
    request: MultiBranchRequest,
    db: Session = Depends(get_db)
) -> MultiBranchResponse
```

### Data Models

#### Core Spatial Models
```python
class GeoHexFeature(Base):
    __tablename__ = "geo_hex_features"
    
    h3_id: str = Column(Text, primary_key=True)
    city: str = Column(Text, nullable=False)
    geom: Geometry = Column(Geometry('POLYGON', srid=4326))
    pop_density: int = Column(Integer)
    income_proxy: int = Column(Integer)
    competitor_count: int = Column(Integer)
    accessibility_score: float = Column(Float)
    risk_score: float = Column(Float)
    updated_at: datetime = Column(DateTime, default=datetime.utcnow)

class HexScore(Base):
    __tablename__ = "hex_scores"
    
    id: int = Column(Integer, primary_key=True)
    h3_id: str = Column(Text, ForeignKey("geo_hex_features.h3_id"))
    category: str = Column(Text, nullable=False)
    score: float = Column(Float, nullable=False)
    factors: dict = Column(JSON)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
```

#### API Response Models
```python
class ScoreFactor(BaseModel):
    name: str
    value: str
    score: float
    description: str
    impact: Literal["positive", "negative", "neutral"]

class LocationScore(BaseModel):
    score: int = Field(..., ge=0, le=100)
    h3_id: str
    factors: List[ScoreFactor]
    recommendation: str
    confidence: float = Field(..., ge=0, le=1)
    
class HeatmapResponse(BaseModel):
    city: str
    category: str
    hex_scores: List[HexScoreData]
    top_areas: List[TopArea]
    metadata: HeatmapMetadata
```

## Data Models

### Spatial Data Structure

The system uses H3 hexagonal indexing for efficient spatial operations and consistent area representation. Each hex covers approximately 0.7km² at resolution 8, providing optimal granularity for urban business analysis.

```sql
-- Primary spatial data table with H3 indexing
CREATE TABLE geo_hex_features (
    h3_id TEXT PRIMARY KEY,
    city TEXT NOT NULL,
    geom GEOMETRY(POLYGON, 4326),
    pop_density INTEGER CHECK (pop_density >= 0),
    income_proxy INTEGER CHECK (income_proxy >= 0),
    competitor_count INTEGER CHECK (competitor_count >= 0),
    accessibility_score FLOAT CHECK (accessibility_score BETWEEN 0 AND 10),
    risk_score FLOAT CHECK (risk_score BETWEEN 0 AND 10),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Precomputed scores for performance optimization
CREATE TABLE hex_scores (
    id SERIAL PRIMARY KEY,
    h3_id TEXT REFERENCES geo_hex_features(h3_id),
    category TEXT NOT NULL,
    score FLOAT CHECK (score BETWEEN 0 AND 100),
    factors JSONB NOT NULL,
    confidence FLOAT CHECK (confidence BETWEEN 0 AND 1),
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(h3_id, category)
);

-- Spatial and performance indexes
CREATE INDEX idx_geo_hex_geom ON geo_hex_features USING GIST(geom);
CREATE INDEX idx_hex_scores_category ON hex_scores(category, score DESC);
CREATE INDEX idx_hex_scores_h3 ON hex_scores USING HASH(h3_id);
```

### User and Usage Tracking

```sql
-- User management with subscription tiers
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    subscription_tier TEXT DEFAULT 'free' CHECK (subscription_tier IN ('free', 'pro', 'business', 'enterprise')),
    api_quota_used INTEGER DEFAULT 0,
    api_quota_reset DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- API usage tracking for analytics and rate limiting
CREATE TABLE api_usage (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    endpoint TEXT NOT NULL,
    lat FLOAT,
    lon FLOAT,
    category TEXT,
    response_time_ms INTEGER,
    success BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Performance indexes for usage queries
CREATE INDEX idx_api_usage_user_date ON api_usage(user_id, created_at);
CREATE INDEX idx_api_usage_endpoint ON api_usage(endpoint, created_at);
```

## Error Handling

### Frontend Error Handling

```typescript
// Global error boundary for React components
class ErrorBoundary extends Component<Props, State> {
  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    // Log to monitoring service
    console.error('Component error:', error, errorInfo);
  }
}

// API error handling with retry logic
const useApiWithRetry = <T>(
  apiCall: () => Promise<T>,
  maxRetries: number = 3
) => {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [loading, setLoading] = useState(false);

  const execute = async () => {
    setLoading(true);
    setError(null);
    
    for (let attempt = 0; attempt <= maxRetries; attempt++) {
      try {
        const result = await apiCall();
        setData(result);
        return result;
      } catch (err) {
        if (attempt === maxRetries) {
          setError(err as Error);
        } else {
          await new Promise(resolve => setTimeout(resolve, 1000 * Math.pow(2, attempt)));
        }
      }
    }
    setLoading(false);
  };

  return { data, error, loading, execute };
};
```

### Backend Error Handling

```python
# Custom exception classes for different error types
class LocationIntelligenceException(Exception):
    def __init__(self, message: str, error_code: str, status_code: int = 400):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(self.message)

class InvalidLocationError(LocationIntelligenceException):
    def __init__(self, lat: float, lon: float):
        super().__init__(
            f"Invalid coordinates: lat={lat}, lon={lon}",
            "INVALID_LOCATION",
            400
        )

class DataUnavailableError(LocationIntelligenceException):
    def __init__(self, area: str):
        super().__init__(
            f"Data not available for area: {area}",
            "DATA_UNAVAILABLE",
            404
        )

# Global exception handler
@app.exception_handler(LocationIntelligenceException)
async def location_intelligence_exception_handler(
    request: Request, 
    exc: LocationIntelligenceException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "timestamp": datetime.utcnow().isoformat(),
                "path": str(request.url)
            }
        }
    )

# Database connection error handling with circuit breaker pattern
class DatabaseCircuitBreaker:
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN

    async def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise DataUnavailableError("Database temporarily unavailable")

        try:
            result = await func(*args, **kwargs)
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
            
            raise DataUnavailableError("Database operation failed")
```

## Testing Strategy

### Frontend Testing

```typescript
// Component testing with React Testing Library
describe('ScoreCard Component', () => {
  it('displays score with correct color coding', () => {
    render(<ScoreCard score={85} factors={mockFactors} />);
    
    expect(screen.getByText('85')).toBeInTheDocument();
    expect(screen.getByTestId('score-indicator')).toHaveClass('bg-green-500');
  });

  it('handles loading state correctly', () => {
    render(<ScoreCard loading={true} />);
    
    expect(screen.getByTestId('loading-spinner')).toBeInTheDocument();
  });
});

// Integration testing for map interactions
describe('Map Integration', () => {
  it('updates location when user clicks on map', async () => {
    const onLocationSelect = jest.fn();
    render(<MapContainer onLocationSelect={onLocationSelect} />);
    
    const map = screen.getByTestId('map-container');
    fireEvent.click(map, { clientX: 100, clientY: 100 });
    
    await waitFor(() => {
      expect(onLocationSelect).toHaveBeenCalledWith(
        expect.any(Number),
        expect.any(Number)
      );
    });
  });
});
```

### Backend Testing

```python
# Unit tests for scoring algorithm
class TestScoringEngine:
    def test_calculate_score_with_valid_data(self):
        features = GeoHexFeature(
            h3_id="test_hex",
            pop_density=12000,
            income_proxy=5000000,
            competitor_count=2,
            accessibility_score=8.5,
            risk_score=2.0
        )
        
        score = ScoringEngine.calculate_score(features, "coffee_shop")
        
        assert 0 <= score <= 100
        assert isinstance(score, float)

    def test_score_factors_calculation(self):
        features = GeoHexFeature(
            pop_density=15000,  # High density
            competitor_count=1,  # Low competition
            income_proxy=7000000  # High income
        )
        
        factors = ScoringEngine.calculate_factors(features, "coffee_shop")
        
        assert len(factors) >= 3
        assert any(f.impact == "positive" for f in factors)

# Integration tests for API endpoints
@pytest.mark.asyncio
class TestLocationAPI:
    async def test_get_location_score_success(self, client, db_session):
        # Setup test data
        test_hex = GeoHexFeature(
            h3_id="test_hex",
            city="surabaya",
            pop_density=10000,
            income_proxy=4000000,
            competitor_count=3
        )
        db_session.add(test_hex)
        await db_session.commit()
        
        response = await client.get(
            "/api/v1/locations/score",
            params={"lat": -7.282, "lon": 112.797, "category": "coffee_shop"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "score" in data
        assert 0 <= data["score"] <= 100

    async def test_get_location_score_invalid_coordinates(self, client):
        response = await client.get(
            "/api/v1/locations/score",
            params={"lat": 200, "lon": 300, "category": "coffee_shop"}
        )
        
        assert response.status_code == 422
        assert "Invalid coordinates" in response.json()["detail"]
```

### Performance Testing

```python
# Load testing for API endpoints
import asyncio
import aiohttp
import time

async def load_test_scoring_endpoint():
    """Test API performance under concurrent load"""
    async def make_request(session, lat, lon):
        start_time = time.time()
        async with session.get(
            f"http://localhost:8000/api/v1/locations/score",
            params={"lat": lat, "lon": lon, "category": "coffee_shop"}
        ) as response:
            await response.json()
            return time.time() - start_time

    async with aiohttp.ClientSession() as session:
        # Simulate 100 concurrent requests
        tasks = []
        for i in range(100):
            lat = -7.282 + (i * 0.001)  # Vary coordinates slightly
            lon = 112.797 + (i * 0.001)
            tasks.append(make_request(session, lat, lon))
        
        response_times = await asyncio.gather(*tasks)
        
        avg_response_time = sum(response_times) / len(response_times)
        max_response_time = max(response_times)
        
        assert avg_response_time < 2.0  # Average under 2 seconds
        assert max_response_time < 5.0  # No request over 5 seconds
        
        print(f"Average response time: {avg_response_time:.2f}s")
        print(f"Max response time: {max_response_time:.2f}s")
```

### End-to-End Testing

```typescript
// E2E tests with Playwright
import { test, expect } from '@playwright/test';

test.describe('Location Intelligence App', () => {
  test('complete user journey - single location analysis', async ({ page }) => {
    await page.goto('/');
    
    // Wait for map to load
    await page.waitForSelector('[data-testid="map-container"]');
    
    // Click on map to select location
    await page.click('[data-testid="map-container"]', { 
      position: { x: 400, y: 300 } 
    });
    
    // Select business category
    await page.selectOption('[data-testid="category-select"]', 'coffee_shop');
    
    // Click analyze button
    await page.click('[data-testid="analyze-button"]');
    
    // Wait for results
    await page.waitForSelector('[data-testid="score-card"]');
    
    // Verify score is displayed
    const score = await page.textContent('[data-testid="score-value"]');
    expect(parseInt(score)).toBeGreaterThanOrEqual(0);
    expect(parseInt(score)).toBeLessThanOrEqual(100);
    
    // Verify factors are shown
    const factors = await page.locator('[data-testid="score-factor"]').count();
    expect(factors).toBeGreaterThanOrEqual(3);
  });

  test('heatmap visualization works correctly', async ({ page }) => {
    await page.goto('/heatmap');
    
    // Select category
    await page.selectOption('[data-testid="category-select"]', 'restaurant');
    
    // Wait for heatmap to load
    await page.waitForSelector('[data-testid="heatmap-layer"]');
    
    // Verify top areas list is displayed
    const topAreas = await page.locator('[data-testid="top-area"]').count();
    expect(topAreas).toBeGreaterThanOrEqual(3);
    
    // Test hover interaction
    await page.hover('[data-testid="heatmap-layer"]');
    await page.waitForSelector('[data-testid="heatmap-tooltip"]');
  });
});
```