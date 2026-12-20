from app.core.database import get_db_context
from app.models.geo import HexScore
from sqlalchemy import text
import uuid
import random
from datetime import datetime

def create_hex_scores():
    with get_db_context() as db:
        # Get all hex IDs for Surabaya
        hex_ids = db.execute(text("SELECT h3_id FROM geo_hex_features WHERE city = 'Surabaya'")).fetchall()
        print(f'Found {len(hex_ids)} hex IDs')
        
        # Create scores for restaurant category
        scores = []
        for hex_id in hex_ids:
            score_value = random.uniform(60, 95)
            confidence_value = random.uniform(0.7, 0.95)
            
            # Create factors JSON
            factors = {
                "pop_density": random.uniform(0.6, 0.9),
                "income_proxy": random.uniform(0.5, 0.8),
                "competitor_count": random.uniform(0.4, 0.7),
                "accessibility_score": random.uniform(0.7, 0.95),
                "risk_score": random.uniform(0.3, 0.6)
            }
            
            score = HexScore(
                h3_id=hex_id[0],
                category='restaurant',
                score=score_value,
                confidence=confidence_value,
                factors=factors
            )
            scores.append(score)
        
        # Add all scores to database
        db.add_all(scores)
        db.commit()
        print(f'✅ Added {len(scores)} hex scores for restaurant category')
        
        # Verify data was inserted
        result = db.execute(text("SELECT COUNT(*) FROM hex_scores WHERE category = 'restaurant'")).fetchone()
        count = result[0]
        print(f'✅ Total restaurant hex scores in database: {count}')
        
        # Show sample scores
        result = db.execute(text("SELECT h3_id, category, score, confidence FROM hex_scores WHERE category = 'restaurant' LIMIT 3")).fetchall()
        print('\n✅ Sample hex scores:')
        for row in result:
            print(f'  H3: {row[0]}, Category: {row[1]}, Score: {row[2]:.2f}, Confidence: {row[3]:.2f}')

if __name__ == '__main__':
    create_hex_scores()