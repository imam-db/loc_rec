from app.core.database import SessionLocal
from app.services.heatmap import HeatmapService

def test_heatmap_service():
    db = SessionLocal()
    try:
        print("Testing HeatmapService.get_heatmap_data...")
        result = HeatmapService.get_heatmap_data(db, 'surabaya', 'restaurant')
        print(f"Heatmap data retrieved: {len(result) if result else 0} records")
        if result:
            print(f"First record: {result[0]}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_heatmap_service()