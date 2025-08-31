# 🧪 Testing Strategy - Location Intelligence App

## 📋 Overview

Comprehensive testing strategy untuk memastikan quality, reliability, dan performance Location Intelligence App dari development sampai production.

---

## 🎯 **Testing Objectives**

- **Functional Correctness**: Semua fitur bekerja sesuai requirements
- **Performance**: Response time <2s untuk core features
- **Reliability**: 99.9% uptime dengan graceful error handling
- **Security**: Data protection dan API security
- **User Experience**: Intuitive interface across devices
- **Scalability**: Handle growth dari 100 ke 10,000+ users

---

## 🏗️ **Testing Pyramid Strategy**

```
                    ┌─────────────────┐
                    │   E2E Tests     │ ← 10% (Critical user journeys)
                    │   (Playwright)  │
                ┌───┴─────────────────┴───┐
                │   Integration Tests     │ ← 20% (API + DB interactions)
                │   (FastAPI TestClient)  │
            ┌───┴─────────────────────────┴───┐
            │      Unit Tests                 │ ← 70% (Individual functions)
            │   (Jest + pytest)               │
            └─────────────────────────────────┘
```

---

## 🔧 **Unit Testing Strategy**

### **Frontend Unit Tests (Jest + Testing Library)**

**Coverage Target**: 80%+ untuk core components

```typescript
// Example: Location scoring component test
describe('LocationScoreCard', () => {
  it('should display score with correct color coding', () => {
    render(<LocationScoreCard score={85} />);
    
    expect(screen.getByText('85')).toBeInTheDocument();
    expect(screen.getByTestId('score-indicator')).toHaveClass('bg-green-500');
  });

  it('should show loading state during API call', () => {
    render(<LocationScoreCard loading={true} />);
    
    expect(screen.getByTestId('loading-spinner')).toBeInTheDocument();
  });

  it('should handle error state gracefully', () => {
    render(<LocationScoreCard error="API Error" />);
    
    expect(screen.getByText(/tidak tersedia/i)).toBeInTheDocument();
  });
});
```

**Key Test Categories:**
- **Component Rendering**: Props handling, conditional rendering
- **User Interactions**: Click handlers, form submissions
- **State Management**: Zustand store updates
- **API Integration**: Mock API responses dengan MSW
- **Map Components**: MapLibre interactions dan overlays

### **Backend Unit Tests (pytest)**

**Coverage Target**: 90%+ untuk business logic

```python
# Example: Scoring algorithm tests
class TestLocationScoring:
    def test_calculate_basic_score_valid_input(self):
        result = calculate_basic_score(
            pop_density=12000,
            income_proxy=5000000,
            competitor_count=2
        )
        
        assert 0 <= result <= 100
        assert isinstance(result, float)
    
    def test_calculate_score_edge_cases(self):
        # Test zero values
        result = calculate_basic_score(0, 0, 0)
        assert result >= 0
        
        # Test extreme values
        result = calculate_basic_score(50000, 10000000, 0)
        assert result <= 100
    
    def test_scoring_formula_consistency(self):
        # Same input should always produce same output
        score1 = calculate_basic_score(10000, 4000000, 3)
        score2 = calculate_basic_score(10000, 4000000, 3)
        
        assert score1 == score2
```

**Key Test Categories:**
- **Scoring Algorithms**: Mathematical correctness, edge cases
- **Data Models**: Validation, serialization
- **Database Operations**: CRUD operations, spatial queries
- **API Endpoints**: Request/response handling
- **Authentication**: JWT token handling, permissions

---

## 🔗 **Integration Testing Strategy**

### **API Integration Tests**

**Coverage**: All API endpoints dengan realistic data

```python
# Example: API integration test
class TestLocationAPI:
    def test_score_endpoint_integration(self, test_client, test_db):
        # Setup test data
        create_test_hex_data(test_db)
        
        response = test_client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.282,
                "lon": 112.797,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "score" in data
        assert 0 <= data["score"] <= 100
        assert "factors" in data
        assert len(data["factors"]) >= 3
    
    def test_heatmap_endpoint_performance(self, test_client):
        start_time = time.time()
        
        response = test_client.get(
            "/api/v1/locations/heatmap",
            params={"city": "surabaya", "category": "restaurant"}
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 2.0  # Performance requirement
```

### **Database Integration Tests**

```python
class TestSpatialQueries:
    def test_h3_hex_lookup_accuracy(self, test_db):
        # Test spatial accuracy
        lat, lon = -7.282, 112.797
        h3_id = lat_lon_to_h3(lat, lon, resolution=8)
        
        result = get_hex_features(test_db, h3_id)
        
        assert result is not None
        assert result.h3_id == h3_id
        assert result.city == "surabaya"
    
    def test_nearby_competitors_query(self, test_db):
        competitors = get_nearby_competitors(
            test_db, 
            lat=-7.282, 
            lon=112.797, 
            radius_km=1.0,
            category="coffee_shop"
        )
        
        assert isinstance(competitors, list)
        assert all(c.distance_km <= 1.0 for c in competitors)
```

---

## 🌐 **End-to-End Testing Strategy**

### **Critical User Journeys (Playwright)**

**Test Scenarios:**
1. **New User Journey**: Landing → Register → First location query
2. **Core Feature Flow**: Login → Map interaction → Score analysis
3. **Subscription Flow**: Freemium limit → Upgrade → Premium features
4. **Mobile Experience**: Responsive design across devices

```typescript
// Example: E2E test for core user journey
test('User can analyze location and get meaningful results', async ({ page }) => {
  // Navigate to app
  await page.goto('/');
  
  // Click on map to select location
  await page.click('[data-testid="map-container"]', {
    position: { x: 400, y: 300 }
  });
  
  // Select business category
  await page.selectOption('[data-testid="category-select"]', 'coffee_shop');
  
  // Click analyze button
  await page.click('[data-testid="analyze-button"]');
  
  // Wait for results
  await page.waitForSelector('[data-testid="score-result"]');
  
  // Verify results are displayed
  const score = await page.textContent('[data-testid="score-value"]');
  expect(parseInt(score)).toBeGreaterThan(0);
  
  // Verify factors are shown
  const factors = await page.locator('[data-testid="factor-item"]').count();
  expect(factors).toBeGreaterThanOrEqual(3);
});

test('Mobile user experience is functional', async ({ page }) => {
  // Set mobile viewport
  await page.setViewportSize({ width: 375, height: 667 });
  
  await page.goto('/');
  
  // Test mobile navigation
  await page.click('[data-testid="mobile-menu-button"]');
  await expect(page.locator('[data-testid="mobile-menu"]')).toBeVisible();
  
  // Test map interaction on mobile
  await page.click('[data-testid="map-container"]');
  await expect(page.locator('[data-testid="location-pin"]')).toBeVisible();
});
```

---

## ⚡ **Performance Testing Strategy**

### **Load Testing (Artillery.js)**

**Performance Targets:**
- **API Response Time**: <2s untuk 95th percentile
- **Concurrent Users**: 1000 simultaneous users
- **Throughput**: 100 requests/second sustained

```yaml
# artillery-config.yml
config:
  target: 'https://api.locationintel.app'
  phases:
    - duration: 60
      arrivalRate: 10
      name: "Warm up"
    - duration: 300
      arrivalRate: 50
      name: "Sustained load"
    - duration: 60
      arrivalRate: 100
      name: "Peak load"

scenarios:
  - name: "Location scoring"
    weight: 70
    flow:
      - get:
          url: "/api/v1/locations/score"
          qs:
            lat: -7.282
            lon: 112.797
            category: "coffee_shop"
  
  - name: "Heatmap data"
    weight: 30
    flow:
      - get:
          url: "/api/v1/locations/heatmap"
          qs:
            city: "surabaya"
            category: "restaurant"
```

### **Database Performance Tests**

```python
def test_spatial_query_performance():
    """Test that spatial queries complete within acceptable time"""
    start_time = time.time()
    
    # Complex spatial query
    results = session.query(GeoHexFeatures).filter(
        func.ST_DWithin(
            GeoHexFeatures.geom,
            func.ST_Point(-7.282, 112.797),
            0.01  # ~1km radius
        )
    ).all()
    
    end_time = time.time()
    query_time = end_time - start_time
    
    assert query_time < 0.5  # 500ms max for spatial queries
    assert len(results) > 0
```

---

## 🔒 **Security Testing Strategy**

### **Authentication & Authorization Tests**

```python
class TestAPISecurity:
    def test_protected_endpoint_requires_auth(self, test_client):
        response = test_client.get("/api/v1/users/profile")
        assert response.status_code == 401
    
    def test_invalid_jwt_token_rejected(self, test_client):
        headers = {"Authorization": "Bearer invalid_token"}
        response = test_client.get("/api/v1/users/profile", headers=headers)
        assert response.status_code == 401
    
    def test_rate_limiting_enforced(self, test_client):
        # Make requests beyond rate limit
        for i in range(101):  # Assuming 100 req/min limit
            response = test_client.get("/api/v1/locations/score")
        
        assert response.status_code == 429  # Too Many Requests
```

### **Input Validation Tests**

```python
def test_sql_injection_prevention(test_client):
    malicious_input = "'; DROP TABLE users; --"
    
    response = test_client.get(
        "/api/v1/locations/score",
        params={"category": malicious_input}
    )
    
    # Should return validation error, not execute SQL
    assert response.status_code == 422

def test_coordinate_validation(test_client):
    # Test invalid coordinates
    response = test_client.get(
        "/api/v1/locations/score",
        params={"lat": 999, "lon": 999, "category": "coffee_shop"}
    )
    
    assert response.status_code == 422
```

---

## 📱 **Cross-Platform Testing Strategy**

### **Browser Compatibility Matrix**

| Browser | Desktop | Mobile | Priority |
|---------|---------|---------|----------|
| Chrome | ✅ | ✅ | High |
| Safari | ✅ | ✅ | High |
| Firefox | ✅ | ❌ | Medium |
| Edge | ✅ | ❌ | Medium |
| Samsung Internet | ❌ | ✅ | Low |

### **Device Testing**

**Desktop Resolutions:**
- 1920x1080 (Primary)
- 1366x768 (Secondary)
- 2560x1440 (High-DPI)

**Mobile Devices:**
- iPhone 12/13/14 (iOS Safari)
- Samsung Galaxy S21/S22 (Chrome Android)
- iPad (Safari)

---

## 🤖 **Test Automation Strategy**

### **CI/CD Integration**

```yaml
# .github/workflows/test.yml
name: Test Suite
on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install dependencies
        run: npm ci
      
      - name: Run frontend tests
        run: npm test -- --coverage
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install Python dependencies
        run: pip install -r requirements-test.txt
      
      - name: Run backend tests
        run: pytest --cov=app tests/
  
  integration-tests:
    needs: unit-tests
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgis/postgis:15-3.3
        env:
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v3
      - name: Run integration tests
        run: pytest tests/integration/
  
  e2e-tests:
    needs: integration-tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Install Playwright
        run: npx playwright install
      - name: Run E2E tests
        run: npx playwright test
```

### **Test Data Management**

```python
# conftest.py - Test fixtures
@pytest.fixture
def test_db():
    """Create test database with sample data"""
    engine = create_engine("postgresql://test:test@localhost/test_db")
    TestingSessionLocal = sessionmaker(bind=engine)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Insert test data
    db = TestingSessionLocal()
    create_sample_hex_data(db)
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)

def create_sample_hex_data(db):
    """Create realistic test data for Surabaya"""
    sample_hexes = [
        GeoHexFeatures(
            h3_id="8828308299fffff",
            city="surabaya",
            pop_density=12000,
            income_proxy=5000000,
            competitor_count=2
        ),
        # Add more test data...
    ]
    
    db.add_all(sample_hexes)
    db.commit()
```

---

## 📊 **Test Metrics & Reporting**

### **Coverage Targets**

| Component | Target Coverage | Current | Status |
|-----------|----------------|---------|---------|
| Frontend Components | 80% | - | 🎯 |
| Backend Business Logic | 90% | - | 🎯 |
| API Endpoints | 100% | - | 🎯 |
| Database Models | 85% | - | 🎯 |

### **Quality Gates**

**Pre-deployment Checklist:**
- ✅ All unit tests pass (100%)
- ✅ Integration tests pass (100%)
- ✅ E2E critical paths pass (100%)
- ✅ Performance benchmarks met
- ✅ Security scans clean
- ✅ Code coverage targets met

### **Test Reporting Dashboard**

```typescript
// Test results aggregation
interface TestMetrics {
  unitTests: {
    passed: number;
    failed: number;
    coverage: number;
  };
  integrationTests: {
    passed: number;
    failed: number;
    avgResponseTime: number;
  };
  e2eTests: {
    passed: number;
    failed: number;
    criticalPathsStatus: 'passing' | 'failing';
  };
}
```

---

## 🚨 **Error Handling & Recovery Testing**

### **Failure Scenarios**

1. **Database Connection Loss**
   - Test graceful degradation
   - Verify error messages are user-friendly
   - Check automatic retry mechanisms

2. **External API Failures**
   - Map tile loading failures
   - Third-party data source outages
   - Network connectivity issues

3. **High Load Scenarios**
   - Database connection pool exhaustion
   - Memory limitations
   - CPU bottlenecks

```python
def test_database_connection_failure_handling():
    """Test app behavior when database is unavailable"""
    with patch('app.database.get_db') as mock_db:
        mock_db.side_effect = ConnectionError("Database unavailable")
        
        response = test_client.get("/api/v1/locations/score")
        
        assert response.status_code == 503
        assert "temporarily unavailable" in response.json()["message"]
```

---

## 📅 **Testing Schedule & Milestones**

### **Development Phase Testing**
- **Daily**: Unit tests pada setiap commit
- **Weekly**: Integration test suite lengkap
- **Sprint End**: E2E testing untuk new features

### **Pre-Release Testing**
- **Performance Testing**: 1 week sebelum release
- **Security Audit**: 2 weeks sebelum major release
- **User Acceptance Testing**: 1 week dengan beta users

### **Production Monitoring**
- **Synthetic Tests**: Setiap 5 menit untuk critical paths
- **Performance Monitoring**: Real-time APM
- **Error Tracking**: Immediate alerts untuk production issues

---

## 🔄 **Continuous Improvement**

### **Test Review Process**
- **Monthly**: Review test coverage dan identify gaps
- **Quarterly**: Update test strategy berdasarkan production issues
- **Post-incident**: Add regression tests untuk setiap bug fix

### **Testing Tools Evolution**
- **Evaluate new tools**: Quarterly assessment
- **Performance benchmarking**: Compare testing tools efficiency
- **Team training**: Keep team updated dengan testing best practices

**Success Metrics:**
- Reduce production bugs by 80%
- Achieve <2s response time untuk 95% requests
- Maintain 99.9% uptime
- Zero security incidents related to tested components