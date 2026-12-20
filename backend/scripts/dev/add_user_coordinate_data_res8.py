import psycopg2
import h3
from shapely.geometry import Polygon
from shapely import wkt
import random

# Database connection
conn = psycopg2.connect(
    host="localhost",
    database="location_intelligence",
    user="postgres",
    password="123456"
)
cur = conn.cursor()

# User's coordinates
lat = -7.282897
lon = 112.794822

# Convert to H3 with resolution 8 (same as backend)
h3_id = h3.geo_to_h3(lat, lon, 8)
print(f"H3 ID for coordinates ({lat}, {lon}) at resolution 8: {h3_id}")

# Get hex boundary and create polygon
hex_boundary = h3.h3_to_geo_boundary(h3_id, geo_json=True)
polygon_coords = [(point[1], point[0]) for point in hex_boundary]  # Convert to (lon, lat)
polygon = Polygon(polygon_coords)
polygon_wkt = polygon.wkt

print(f"Adding data for H3 ID: {h3_id}")

# Add to geo_hex_features
cur.execute("""
    INSERT INTO geo_hex_features (h3_id, city, geom, pop_density, income_proxy, area_name, competitor_count, accessibility_score, risk_score, updated_at)
    VALUES (%s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s, %s, %s, %s, NOW())
    ON CONFLICT (h3_id) DO UPDATE SET
        pop_density = EXCLUDED.pop_density,
        income_proxy = EXCLUDED.income_proxy,
        area_name = EXCLUDED.area_name,
        competitor_count = EXCLUDED.competitor_count,
        accessibility_score = EXCLUDED.accessibility_score,
        risk_score = EXCLUDED.risk_score,
        updated_at = NOW()
""", (
    h3_id,
    'surabaya',
    polygon_wkt,
    random.randint(800, 1500),
    random.randint(60000, 90000),
    f"Area {random.randint(10, 50)}",
    random.randint(2, 8),
    random.uniform(6.0, 9.0),  # accessibility_score
    random.uniform(1.0, 3.0)   # risk_score (lower is better)
))

# Add to hex_scores for coffee_shop
cur.execute("""
    INSERT INTO hex_scores (h3_id, category, score, confidence, factors, created_at)
    VALUES (%s, %s, %s, %s, %s, NOW())
    ON CONFLICT (h3_id, category) DO UPDATE SET
        score = EXCLUDED.score,
        confidence = EXCLUDED.confidence,
        factors = EXCLUDED.factors
""", (
    h3_id,
    'coffee_shop',
    random.uniform(6.5, 9.0),
    random.uniform(0.75, 0.95),
    '{}' # empty JSON object for factors
))

conn.commit()

# Verify the data
cur.execute("""
    SELECT h3_id, ST_Y(ST_Centroid(geom)) as lat, ST_X(ST_Centroid(geom)) as lon, 
           pop_density, income_proxy, area_name, competitor_count
    FROM geo_hex_features 
    WHERE h3_id = %s
""", (h3_id,))

result = cur.fetchone()
if result:
    print(f"Added/Updated hex feature: {result[0]} at ({result[1]:.6f}, {result[2]:.6f})")
    print(f"Pop density: {result[3]}, Income: {result[4]}, Area: {result[5]}, Competitors: {result[6]}")
else:
    print("No data found after insertion")

# Check hex_scores
cur.execute("""
    SELECT h3_id, category, score, confidence
    FROM hex_scores 
    WHERE h3_id = %s AND category = 'coffee_shop'
""", (h3_id,))

result = cur.fetchone()
if result:
    print(f"Added/Updated hex score: {result[0]} for {result[1]} with score {result[2]:.2f} (confidence: {result[3]:.2f})")
else:
    print("No score data found after insertion")

cur.close()
conn.close()

print(f"\nData added successfully for coordinates ({lat}, {lon})!")
print(f"You can now test with: http://localhost:8000/api/v1/locations/score?lat={lat}&lon={lon}&category=coffee_shop")