-- Initialize PostGIS extension for Location Intelligence database
-- This script runs automatically when the PostgreSQL container starts

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Enable PostGIS topology extension (optional, for advanced spatial operations)
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Enable PostGIS raster extension (optional, for raster data)
CREATE EXTENSION IF NOT EXISTS postgis_raster;

-- Verify PostGIS installation
SELECT 'PostGIS ' || PostGIS_Version() AS postgis_info;

-- Create a simple test to ensure spatial functions work
SELECT ST_AsText(ST_GeomFromText('POINT(112.7500 -7.2500)', 4326)) AS test_point;

-- Log successful initialization
SELECT 'PostGIS initialization completed successfully' AS status;