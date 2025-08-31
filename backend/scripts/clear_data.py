#!/usr/bin/env python3
"""Clear all dummy data from the database"""

import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from app.core.config import settings

def main():
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
    
    with engine.connect() as conn:
        conn.execute(text('DELETE FROM hex_scores'))
        conn.execute(text('DELETE FROM geo_hex_features'))
        conn.commit()
        print('Cleared existing data')

if __name__ == "__main__":
    main()