"""
Database migration script to add missing qr_code_file column to driving_licenses table
"""
import sqlite3
import os

def migrate_database():
    """Add missing columns to database tables"""
    db_path = 'city_police.db'
    
    if not os.path.exists(db_path):
        print(f"Error: Database file '{db_path}' not found!")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if qr_code_file column exists in driving_licenses table
        cursor.execute("PRAGMA table_info(driving_licenses)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'qr_code_file' not in columns:
            print("Adding qr_code_file column to driving_licenses table...")
            cursor.execute("""
                ALTER TABLE driving_licenses 
                ADD COLUMN qr_code_file TEXT
            """)
            print("✓ Successfully added qr_code_file column to driving_licenses")
        else:
            print("✓ qr_code_file column already exists in driving_licenses")
        
        # Check if qr_code_file column exists in car_discs table (if table exists)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='car_discs'")
        if cursor.fetchone():
            cursor.execute("PRAGMA table_info(car_discs)")
            columns = [row[1] for row in cursor.fetchall()]
            
            if 'qr_code_file' not in columns:
                print("Adding qr_code_file column to car_discs table...")
                cursor.execute("""
                    ALTER TABLE car_discs 
                    ADD COLUMN qr_code_file TEXT
                """)
                print("✓ Successfully added qr_code_file column to car_discs")
            else:
                print("✓ qr_code_file column already exists in car_discs")
        
        conn.commit()
        conn.close()
        
        print("\n✅ Database migration completed successfully!")
        print("You can now restart your application.")
        return True
        
    except Exception as e:
        print(f"❌ Error during migration: {str(e)}")
        return False

if __name__ == "__main__":
    print("=== City Police Database Migration ===")
    print("This script will add missing columns to your database.\n")
    
    migrate_database()
