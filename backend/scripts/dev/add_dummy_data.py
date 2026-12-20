#!/usr/bin/env python3
"""
Add dummy data for testing heatmap functionality without PostGIS
"""

import psycopg2
from datetime import datetime
import json

def add_dummy_data():
    """Add dummy hex features and scores for testing"""
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host="localhost",
            database="location_intelligence",
            user="postgres",
            password="123456"
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        print("Adding dummy hex features...")
        
        # Sample H3 IDs for Surabaya area
        hex_features = [
            {
                'h3_id': '882a100855fffff',
                'city': 'surabaya',
                'geom': '{"type":"Polygon","coordinates":[[[112.7400,-7.2400],[112.7450,-7.2400],[112.7450,-7.2350],[112.7400,-7.2350],[112.7400,-7.2400]]]}',
                'pop_density': 12000,
                'income_proxy': 5500000,
                'competitor_count': 3,
                'accessibility_score': 8.5,
                'risk_score': 2.1
            },
            {
                'h3_id': '882a100856fffff',
                'city': 'surabaya',
                'geom': '{"type":"Polygon","coordinates":[[[112.7450,-7.2400],[112.7500,-7.2400],[112.7500,-7.2350],[112.7450,-7.2350],[112.7450,-7.2400]]]}',
                'pop_density': 15000,
                'income_proxy': 6200000,
                'competitor_count': 5,
                'accessibility_score': 9.2,
                'risk_score': 1.8
            },
            {
                'h3_id': '882a100857fffff',
                'city': 'surabaya',
                'geom': '{"type":"Polygon","coordinates":[[[112.7500,-7.2400],[112.7550,-7.2400],[112.7550,-7.2350],[112.7500,-7.2350],[112.7500,-7.2400]]]}',
                'pop_density': 10500,
                'income_proxy': 4800000,
                'competitor_count': 2,
                'accessibility_score': 7.8,
                'risk_score': 2.5
            },
            {
                'h3_id': '882a100858fffff',
                'city': 'surabaya',
                'geom': '{"type":"Polygon","coordinates":[[[112.7400,-7.2350],[112.7450,-7.2350],[112.7450,-7.2300],[112.7400,-7.2300],[112.7400,-7.2350]]]}',
                'pop_density': 13500,
                'income_proxy': 5900000,
                'competitor_count': 4,
                'accessibility_score': 8.8,
                'risk_score': 1.9
            },
            {
                'h3_id': '882a100859fffff',
                'city': 'surabaya',
                'geom': '{"type":"Polygon","coordinates":[[[112.7450,-7.2350],[112.7500,-7.2350],[112.7500,-7.2300],[112.7450,-7.2300],[112.7450,-7.2350]]]}',
                'pop_density': 11800,
                'income_proxy': 5200000,
                'competitor_count': 3,
                'accessibility_score': 8.1,
                'risk_score': 2.3
            }
        ]
        
        # Insert hex features
        current_time = datetime.now()
        for feature in hex_features:
            cursor.execute("""
                INSERT INTO geo_hex_features 
                (h3_id, city, geom, pop_density, income_proxy, competitor_count, accessibility_score, risk_score, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (h3_id) DO UPDATE SET
                    city = EXCLUDED.city,
                    geom = EXCLUDED.geom,
                    pop_density = EXCLUDED.pop_density,
                    income_proxy = EXCLUDED.income_proxy,
                    competitor_count = EXCLUDED.competitor_count,
                    accessibility_score = EXCLUDED.accessibility_score,
                    risk_score = EXCLUDED.risk_score,
                    updated_at = EXCLUDED.updated_at
            """, (
                feature['h3_id'],
                feature['city'],
                feature['geom'],
                feature['pop_density'],
                feature['income_proxy'],
                feature['competitor_count'],
                feature['accessibility_score'],
                feature['risk_score'],
                current_time
            ))
        
        print(f"Added {len(hex_features)} hex features")
        
        print("Adding dummy hex scores...")
        
        # Sample hex scores for coffee shops
        hex_scores = [
            {
                'h3_id': '882a100855fffff',
                'category': 'coffee_shop',
                'score': 85.5,
                'factors': json.dumps({
                    'factors': [
                        {'name': 'Population Density', 'weight': 0.3, 'score': 80},
                        {'name': 'Income Level', 'weight': 0.25, 'score': 85},
                        {'name': 'Competition', 'weight': 0.2, 'score': 90},
                        {'name': 'Accessibility', 'weight': 0.25, 'score': 88}
                    ],
                    'recommendation': 'High potential area with good demographics and accessibility'
                }),
                'confidence': 0.92
            },
            {
                'h3_id': '882a100856fffff',
                'category': 'coffee_shop',
                'score': 92.3,
                'factors': json.dumps({
                    'factors': [
                        {'name': 'Population Density', 'weight': 0.3, 'score': 95},
                        {'name': 'Income Level', 'weight': 0.25, 'score': 92},
                        {'name': 'Competition', 'weight': 0.2, 'score': 85},
                        {'name': 'Accessibility', 'weight': 0.25, 'score': 95}
                    ],
                    'recommendation': 'Excellent location with high foot traffic and income levels'
                }),
                'confidence': 0.95
            },
            {
                'h3_id': '882a100857fffff',
                'category': 'coffee_shop',
                'score': 72.1,
                'factors': json.dumps({
                    'factors': [
                        {'name': 'Population Density', 'weight': 0.3, 'score': 70},
                        {'name': 'Income Level', 'weight': 0.25, 'score': 68},
                        {'name': 'Competition', 'weight': 0.2, 'score': 85},
                        {'name': 'Accessibility', 'weight': 0.25, 'score': 75}
                    ],
                    'recommendation': 'Moderate potential, consider lower rent areas'
                }),
                'confidence': 0.88
            },
            {
                'h3_id': '882a100858fffff',
                'category': 'coffee_shop',
                'score': 88.7,
                'factors': json.dumps({
                    'factors': [
                        {'name': 'Population Density', 'weight': 0.3, 'score': 88},
                        {'name': 'Income Level', 'weight': 0.25, 'score': 90},
                        {'name': 'Competition', 'weight': 0.2, 'score': 82},
                        {'name': 'Accessibility', 'weight': 0.25, 'score': 92}
                    ],
                    'recommendation': 'Strong location with balanced factors'
                }),
                'confidence': 0.91
            },
            {
                'h3_id': '882a100859fffff',
                'category': 'coffee_shop',
                'score': 79.4,
                'factors': json.dumps({
                    'factors': [
                        {'name': 'Population Density', 'weight': 0.3, 'score': 78},
                        {'name': 'Income Level', 'weight': 0.25, 'score': 82},
                        {'name': 'Competition', 'weight': 0.2, 'score': 85},
                        {'name': 'Accessibility', 'weight': 0.25, 'score': 80}
                    ],
                    'recommendation': 'Good potential with room for growth'
                }),
                'confidence': 0.89
            }
        ]
        
        # Insert hex scores
        for score in hex_scores:
            cursor.execute("""
                INSERT INTO hex_scores 
                (h3_id, category, score, factors, confidence, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (h3_id, category) DO UPDATE SET
                    score = EXCLUDED.score,
                    factors = EXCLUDED.factors,
                    confidence = EXCLUDED.confidence
            """, (
                score['h3_id'],
                score['category'],
                score['score'],
                score['factors'],
                score['confidence'],
                current_time
            ))
        
        print(f"Added {len(hex_scores)} hex scores")
        
        # Verify data
        cursor.execute("SELECT COUNT(*) FROM geo_hex_features WHERE city = 'surabaya'")
        feature_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM hex_scores WHERE category = 'coffee_shop'")
        score_count = cursor.fetchone()[0]
        
        print(f"\nVerification:")
        print(f"- Hex features in Surabaya: {feature_count}")
        print(f"- Coffee shop scores: {score_count}")
        print("\nDummy data added successfully!")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"Error adding dummy data: {e}")
        return False

if __name__ == "__main__":
    add_dummy_data()