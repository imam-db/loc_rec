-- Initialize PostGIS extension and create necessary extensions
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
CREATE EXTENSION IF NOT EXISTS postgis_tiger_geocoder;

-- Create a test table to verify PostGIS is working
CREATE TABLE IF NOT EXISTS test_spatial (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    geom GEOMETRY(POINT, 4326)
);

-- Insert a test point (Surabaya coordinates)
INSERT INTO test_spatial (name, geom) 
VALUES ('Surabaya', ST_GeomFromText('POINT(112.7521 -7.2575)', 4326))
ON CONFLICT DO NOTHING;