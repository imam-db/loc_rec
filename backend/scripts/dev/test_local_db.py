import psycopg2
from psycopg2 import sql
import sys

def test_local_postgres():
    try:
        # Test connection to local PostgreSQL
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="location_intelligence",
            user="postgres",
            password="123456"
        )
        
        print("✅ Successfully connected to local PostgreSQL!")
        
        # Test basic query
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"PostgreSQL version: {version[0]}")
        
        # Check if database exists
        cursor.execute("SELECT current_database();")
        db_name = cursor.fetchone()
        print(f"Current database: {db_name[0]}")
        
        # List tables
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        print(f"Tables in database: {[table[0] for table in tables]}")
        
        cursor.close()
        conn.close()
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Connection failed: {e}")
        print("\nPossible issues:")
        print("1. PostgreSQL service is not running")
        print("2. Database 'location_intelligence' doesn't exist")
        print("3. User 'postgres' doesn't exist or wrong password")
        print("4. PostgreSQL is not listening on localhost:5432")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("Testing local PostgreSQL connection...")
    success = test_local_postgres()
    sys.exit(0 if success else 1)