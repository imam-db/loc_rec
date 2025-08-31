-- Initialize PostGIS extension and H3 extension if available
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Create H3 extension if available (optional for MVP)
-- CREATE EXTENSION IF NOT EXISTS h3;

-- Set up spatial reference systems
INSERT INTO spatial_ref_sys (srid, auth_name, auth_srid, proj4text, srtext) 
SELECT 4326, 'EPSG', 4326, '+proj=longlat +datum=WGS84 +no_defs', 
'GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG","7030"]],AUTHORITY["EPSG","6326"]],PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],AUTHORITY["EPSG","4326"]]'
WHERE NOT EXISTS (SELECT 1 FROM spatial_ref_sys WHERE srid = 4326);