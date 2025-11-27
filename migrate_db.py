"""
Database migration script to remove obsolete columns from car_discs table
Run this once to fix the vehicle_model error
"""
import sqlite3

db_name = "city_police.db"

print("=" * 60)
print("DATABASE MIGRATION - REMOVING OBSOLETE COLUMNS")
print("=" * 60)

conn = sqlite3.connect(db_name)
cursor = conn.cursor()

# Check current columns
cursor.execute("PRAGMA table_info(car_discs)")
columns = cursor.fetchall()
column_names = [col[1] for col in columns]

print(f"\nCurrent columns: {', '.join(column_names)}")

obsolete_columns = ['vehicle_model', 'vehicle_year', 'chassis_number']
has_obsolete = any(col in column_names for col in obsolete_columns)

if not has_obsolete:
    print("\n✓ No obsolete columns found. Database is already migrated!")
    conn.close()
    exit(0)

print(f"\n✗ Found obsolete columns: {[col for col in obsolete_columns if col in column_names]}")
print("\nStarting migration...")

# Get columns to keep
keep_columns = [col[1] for col in columns if col[1] not in obsolete_columns]
columns_str = ', '.join(keep_columns)

print(f"Keeping columns: {', '.join(keep_columns)}")

# Create new table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS car_discs_new (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT UNIQUE NOT NULL,
        owner_name TEXT NOT NULL,
        owner_id_number TEXT NOT NULL,
        owner_address TEXT NOT NULL,
        owner_phone TEXT,
        vehicle_make TEXT NOT NULL,
        vehicle_color TEXT NOT NULL,
        engine_number TEXT,
        date_issued DATE NOT NULL,
        date_expires DATE NOT NULL,
        status TEXT DEFAULT 'active',
        qr_code_data TEXT,
        qr_code_file TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        vehicle_register_number TEXT,
        vehicle_vin TEXT,
        series_name TEXT,
        vehicle_category TEXT,
        driven_type TEXT,
        vehicle_description TEXT,
        tare_weight REAL,
        roadworthy_test_date DATE,
        national_vehicle_classification TEXT,
        control_number TEXT,
        register_authority TEXT,
        date_of_expiry DATE,
        fees REAL,
        gvm REAL,
        persons INTEGER,
        seated INTEGER,
        standing INTEGER,
        date_of_test DATE,
        owner_id_type TEXT,
        owner_country_issued TEXT,
        owner_signature TEXT
    )
''')

print("✓ Created new table structure")

# Copy data
try:
    cursor.execute(f"INSERT INTO car_discs_new ({columns_str}) SELECT {columns_str} FROM car_discs")
    print(f"✓ Copied {cursor.rowcount} records")
    
    cursor.execute("DROP TABLE car_discs")
    print("✓ Dropped old table")
    
    cursor.execute("ALTER TABLE car_discs_new RENAME TO car_discs")
    print("✓ Renamed new table")
    
    conn.commit()
    print("\n" + "=" * 60)
    print("MIGRATION COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    
except Exception as e:
    conn.rollback()
    print(f"\n✗ Migration failed: {e}")
    print("Rolling back changes...")
    
finally:
    conn.close()

print("\nYou can now restart the server: python city_police_web.py")
