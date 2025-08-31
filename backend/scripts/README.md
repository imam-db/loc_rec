# Database Scripts

This directory contains utility scripts for setting up and managing the Location Intelligence database.

## Prerequisites

1. **PostgreSQL with PostGIS**: Ensure PostgreSQL 15+ with PostGIS extension is installed and running
2. **Python Dependencies**: Install requirements from `requirements.txt`
3. **Environment Variables**: Configure database connection in `.env` file

## Scripts Overview

### 1. Database Initialization (`init_db.py`)

Sets up the complete database schema with PostGIS extension and spatial tables.

```bash
# Basic initialization
python scripts/init_db.py

# The script will:
# - Create the database if it doesn't exist
# - Enable PostGIS extension
# - Run Alembic migrations to create tables and indexes
# - Verify the setup
```

**What it creates:**
- `geo_hex_features` table with H3 spatial indexing
- `hex_scores` table for precomputed location scores
- Spatial indexes using GIST for optimal performance
- Regular indexes for common query patterns

### 2. Dummy Data Generation (`generate_dummy_data.py`)

Generates realistic dummy data for testing and MVP validation.

```bash
# Generate data for Surabaya (default)
python scripts/generate_dummy_data.py

# With custom parameters
python scripts/generate_dummy_data.py --city surabaya --seed 42 --resolution 8
```

**Parameters:**
- `--city`: Target city (currently supports 'surabaya')
- `--seed`: Random seed for reproducible data (default: 42)
- `--resolution`: H3 resolution level (default: 8, ~0.7km² per hex)

**Generated data:**
- ~500-800 hexagons covering Surabaya area
- Realistic demographic distributions (population, income, competition)
- Business scores for 5 categories (coffee_shop, restaurant, laundry, barbershop, fried_chicken)
- Correlated factors (higher income areas have more competition, etc.)

### 3. Data Validation (`validate_dummy_data.py`)

Validates the quality and consistency of generated dummy data.

```bash
# Run full validation suite
python scripts/validate_dummy_data.py

# Run with verbose output
python scripts/validate_dummy_data.py --verbose

# Validate specific city
python scripts/validate_dummy_data.py --city surabaya
```

**Validation checks:**
- Data completeness and ranges
- Spatial data integrity
- Business score calculations
- Statistical distributions
- Data consistency between tables

### 4. Data Cleanup (`clear_data.py`)

Clears all dummy data from the database.

```bash
python scripts/clear_data.py
```

### 5. Spatial Query Testing (`test_spatial_queries.py`)

Tests database functionality and performance.

```bash
python scripts/test_spatial_queries.py
```

**Tests performed:**
- Database connection
- PostGIS functionality
- Table structure validation
- Spatial query performance
- Index effectiveness

## Usage Workflow

### Initial Setup

1. **Start PostgreSQL** (with PostGIS support)
2. **Configure environment** variables in `.env`
3. **Initialize database**:
   ```bash
   python scripts/init_db.py
   ```
4. **Generate dummy data**:
   ```bash
   python scripts/generate_dummy_data.py
   ```
5. **Validate data quality**:
   ```bash
   python scripts/validate_dummy_data.py
   ```
6. **Test functionality**:
   ```bash
   python scripts/test_spatial_queries.py
   ```

### Development Workflow

```bash
# Reset database (if needed)
dropdb location_intelligence  # or use pgAdmin
python scripts/init_db.py

# Clear existing data
python scripts/clear_data.py

# Regenerate data with different parameters
python scripts/generate_dummy_data.py --seed 123

# Validate new data
python scripts/validate_dummy_data.py

# Test after changes
python scripts/test_spatial_queries.py
```

## Database Schema

### geo_hex_features
H3 hexagonal spatial features with demographic data:
- `h3_id` (PK): H3 hexagon identifier
- `city`: City name
- `geom`: Hexagon geometry (PostGIS POLYGON)
- `pop_density`: Population per km²
- `income_proxy`: Average income estimate (IDR)
- `competitor_count`: Number of competitors
- `accessibility_score`: Transport/road access (0-10)
- `risk_score`: Safety/risk factors (0-10)

### hex_scores
Precomputed business scores per category:
- `id` (PK): Auto-increment ID
- `h3_id` (FK): Reference to hexagon
- `category`: Business type
- `score`: Computed score (0-100)
- `factors`: Detailed scoring factors (JSON)
- `confidence`: Confidence level (0-1)

## Performance Considerations

### Spatial Indexes
- GIST index on `geom` column for spatial queries
- Hash index on `h3_id` for fast lookups
- Composite indexes for common query patterns

### Query Performance Targets
- Point-in-polygon queries: <50ms
- Nearby hexagons (5km radius): <100ms
- Join queries with scores: <200ms

## Troubleshooting

### Common Issues

1. **PostGIS not found**
   ```
   ERROR: extension "postgis" is not available
   ```
   - Install PostGIS extension for PostgreSQL
   - On Ubuntu: `sudo apt-get install postgresql-15-postgis-3`
   - On macOS: `brew install postgis`

2. **Database connection refused**
   ```
   psycopg2.OperationalError: connection refused
   ```
   - Check PostgreSQL is running
   - Verify connection parameters in `.env`
   - Check firewall/network settings

3. **Permission denied**
   ```
   ERROR: permission denied to create extension "postgis"
   ```
   - Use superuser account for initial setup
   - Or ask DBA to enable PostGIS extension

4. **Slow spatial queries**
   - Verify spatial indexes exist: `\d+ geo_hex_features`
   - Check query plans: `EXPLAIN ANALYZE SELECT ...`
   - Consider increasing `work_mem` for complex queries

### Verification Commands

```sql
-- Check PostGIS installation
SELECT PostGIS_Version();

-- Verify tables exist
\dt

-- Check spatial index
\d+ geo_hex_features

-- Sample spatial query
SELECT h3_id, ST_AsText(geom) 
FROM geo_hex_features 
WHERE ST_Contains(geom, ST_GeomFromText('POINT(112.75 -7.25)', 4326));
```

## Environment Variables

Required in `.env` file:

```env
POSTGRES_SERVER=localhost
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=location_intelligence
```

## Docker Support

For containerized development:

```bash
# Start PostgreSQL with PostGIS
docker run --name postgis \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=location_intelligence \
  -p 5432:5432 \
  -d postgis/postgis:15-3.3

# Then run initialization
python scripts/init_db.py
```