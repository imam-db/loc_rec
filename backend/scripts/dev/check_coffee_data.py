from app.core.database import SessionLocal
from app.models.geo import HexScore

def check_coffee_data():
    db = SessionLocal()
    try:
        # Check coffee_shop data
        coffee_scores = db.query(HexScore).filter(HexScore.category == 'coffee_shop').limit(10).all()
        print(f'Found {len(coffee_scores)} coffee_shop records')
        
        if coffee_scores:
            for score in coffee_scores:
                print(f'H3: {score.h3_id}, Score: {score.score}, Category: {score.category}')
        else:
            print('No coffee_shop data found!')
            
        # Check all available categories
        all_categories = db.query(HexScore.category).distinct().all()
        print(f'\nAvailable categories: {[cat[0] for cat in all_categories]}')
        
        # Count records per category
        for cat in all_categories:
            count = db.query(HexScore).filter(HexScore.category == cat[0]).count()
            print(f'{cat[0]}: {count} records')
            
    finally:
        db.close()

if __name__ == '__main__':
    check_coffee_data()