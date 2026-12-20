from app.core.database import SessionLocal
from app.models.geo import HexScore
from app.services.heatmap import HeatmapService

def add_coffee_shop_data():
    """Add coffee_shop data by precomputing scores for existing hex features."""
    db = SessionLocal()
    try:
        print('Adding coffee_shop data...')
        
        # Precompute scores for coffee_shop category
        stats = HeatmapService.precompute_all_scores(
            db=db,
            city="Surabaya",  # Use the correct case
            force_refresh=True
        )
        
        print(f'Precomputation stats: {stats}')
        
        # Check if coffee_shop data was created
        coffee_count = db.query(HexScore).filter(HexScore.category == 'coffee_shop').count()
        print(f'Coffee shop records created: {coffee_count}')
        
        # Show sample coffee_shop data
        coffee_samples = db.query(HexScore).filter(HexScore.category == 'coffee_shop').limit(3).all()
        for sample in coffee_samples:
            print(f'H3: {sample.h3_id}, Score: {sample.score}, Category: {sample.category}')
            
    except Exception as e:
        print(f'Error: {e}')
        db.rollback()
    finally:
        db.close()

if __name__ == '__main__':
    add_coffee_shop_data()