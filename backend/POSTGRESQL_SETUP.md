# PostgreSQL Setup Guide

## Status ✅

**PostgreSQL sudah dikonfigurasi dan berjalan dengan baik!**

## Current Configuration

### Database Connection
- **Host**: localhost
- **Port**: 5432
- **Database**: location_intelligence
- **User**: postgres
- **Password**: postgres
- **Connection String**: `postgresql://postgres:postgres@localhost:5432/location_intelligence`

### Docker Container
- **Container Name**: location_intelligence_postgres
- **Image**: postgis/postgis:15-3.3
- **Status**: Running and healthy
- **PostGIS Version**: 3.3.4

### Database Tables
✅ **geo_hex_features** - 400 records available
✅ **hex_scores** - Precomputed scores available
✅ **alembic_version** - Migration tracking
✅ **PostGIS extensions** - Spatial functionality enabled

## Verification Commands

### Check Docker Container
```bash
docker ps --filter "name=postgres"
```

### Test Database Connection
```bash
cd backend
python -c "import psycopg2; conn = psycopg2.connect('postgresql://postgres:postgres@localhost:5432/location_intelligence'); print('Connection OK'); conn.close()"
```

### Check API Health
```bash
cd backend
python -c "from app.core.database import check_database_health; print(check_database_health())"
```

### Run API Server
```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Then visit: http://localhost:8000/health

## API Endpoints Working

✅ **GET /** - Root endpoint
✅ **GET /health** - System health check
✅ **GET /api/v1/locations/health** - Locations service health
✅ **GET /api/v1/locations/score** - Location scoring (with real data!)

## Sample API Call

```bash
curl "http://localhost:8000/api/v1/locations/score?lat=-7.282&lon=112.797&category=coffee_shop"
```

Response:
```json
{
  "score": 8,
  "h3_id": "888d8091e5fffff",
  "factors": [],
  "recommendation": "Analisis lokasi tersedia",
  "confidence": 0.813
}
```

## Environment Variables

Create `.env` file in backend directory:
```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/location_intelligence
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key
```

## Migration Status

Current migration: `240f5623b316 (head)`

To check migration status:
```bash
cd backend
alembic current
```

To run migrations:
```bash
cd backend
alembic upgrade head
```

## Troubleshooting

### If PostgreSQL is not running:
```bash
docker-compose -f docker-compose.dev.yml up postgres -d
```

### If tables are missing:
```bash
cd backend
alembic upgrade head
```

### If data is missing:
```bash
cd backend
python scripts/generate_dummy_data.py
```

## Next Steps

The FastAPI backend is now fully operational with PostgreSQL! You can:

1. **Start the API server**: `uvicorn app.main:app --reload`
2. **View API docs**: http://localhost:8000/api/v1/docs
3. **Test endpoints**: Use the interactive docs or curl commands
4. **Continue with next tasks**: The backend is ready for frontend integration