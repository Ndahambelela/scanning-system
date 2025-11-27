from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file, make_response
from functools import wraps, update_wrapper
from datetime import datetime, date, timedelta
import sqlite3
import hashlib
import os
import socket
import re
import unicodedata

app = Flask(__name__)
app.secret_key = 'city_police_secret_key_2024'  # Change this to a secure random key in production

# Configure server settings
app.config['PREFERRED_URL_SCHEME'] = 'http'  # Use HTTP for development
app.config['SERVER_NAME'] = None  # Allow all hosts
app.config['SESSION_COOKIE_SECURE'] = False  # Allow HTTP for cookies in development
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Enable CORS for all routes
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
    return response

app.after_request(add_cors_headers)

class CityPoliceSystem:
    def __init__(self, db_name="city_police.db"):
        self.db_name = db_name
        self.init_database()

    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        # Create admins table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create officers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS officers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                staff_number TEXT UNIQUE NOT NULL,
                surname TEXT NOT NULL,
                first_name TEXT NOT NULL,
                middle_name TEXT,
                date_of_birth DATE NOT NULL,
                id_number TEXT UNIQUE NOT NULL,
                years_experience INTEGER NOT NULL,
                rank TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                signature TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create activity_logs table to track officer activities
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                officer_id INTEGER NOT NULL,
                activity_type TEXT NOT NULL, -- 'disc_scan', 'license_scan', 'ticket_issued'
                activity_date DATE NOT NULL,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (officer_id) REFERENCES officers (id)
            )
        ''')

        # Create vehicles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicles (
                plate_number TEXT PRIMARY KEY,
                registration_number TEXT UNIQUE NOT NULL,
                make TEXT NOT NULL,
                model TEXT NOT NULL,
                vehicle_type TEXT NOT NULL,
                color TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create driving_licenses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS driving_licenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_number TEXT UNIQUE NOT NULL,
                license_number TEXT UNIQUE NOT NULL,
                surname TEXT NOT NULL,
                first_name TEXT NOT NULL,
                date_of_birth DATE NOT NULL,
                gender TEXT NOT NULL,
                issued_by TEXT NOT NULL,
                driver_restrictions TEXT,
                license_code TEXT NOT NULL,
                first_issue_date DATE NOT NULL,
                qr_code_data TEXT,
                qr_code_file TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create car_discs table (without obsolete columns)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS car_discs (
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
                FOREIGN KEY (plate_number) REFERENCES vehicles (plate_number)
            )
        ''')

        # Create tickets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_number TEXT UNIQUE NOT NULL,
                driver_id_number TEXT NOT NULL,
                driver_name TEXT NOT NULL,
                license_number TEXT,
                violation_type TEXT NOT NULL,
                violation_details TEXT,
                fine_amount DECIMAL(10,2) NOT NULL,
                plate_number TEXT,
                vehicle_make TEXT,
                vehicle_model TEXT,
                vehicle_type TEXT,
                court_date DATE,
                court_location TEXT,
                officer_id INTEGER NOT NULL,
                officer_name TEXT NOT NULL,
                officer_staff_number TEXT NOT NULL,
                issue_date DATE NOT NULL,
                status TEXT DEFAULT 'active', -- 'active', 'paid', 'dismissed'
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (officer_id) REFERENCES officers (id),
                FOREIGN KEY (driver_id_number) REFERENCES driving_licenses (id_number)
            )
        ''')

        # Create arrest_warrants table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS arrest_warrants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                warrant_number TEXT UNIQUE NOT NULL,
                driver_id_number TEXT NOT NULL,
                driver_name TEXT NOT NULL,
                license_number TEXT,
                reason TEXT NOT NULL,
                ticket_count INTEGER NOT NULL,
                issue_date DATE NOT NULL,
                status TEXT DEFAULT 'active', -- 'active', 'executed', 'dismissed'
                issued_by_officer_id INTEGER NOT NULL,
                issued_by_officer_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (issued_by_officer_id) REFERENCES officers (id),
                FOREIGN KEY (driver_id_number) REFERENCES driving_licenses (id_number)
            )
        ''')
        
        # Add additional columns to tickets if not exists
        cursor.execute("PRAGMA table_info(tickets)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'court_time' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN court_time TEXT")
        if 'vehicle_color' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN vehicle_color TEXT")
        if 'issue_time' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN issue_time TEXT")
        if 'incident_town' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN incident_town TEXT")
        if 'incident_street' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN incident_street TEXT")
        if 'incident_time' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN incident_time TEXT")
        if 'incident_date' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN incident_date TEXT")
        if 'permanent_conviction' not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN permanent_conviction INTEGER DEFAULT 0")
        
        # Add photo and signature fields to driving_licenses
        cursor.execute("PRAGMA table_info(driving_licenses)")
        license_columns = [column[1] for column in cursor.fetchall()]
        if 'driver_photo' not in license_columns:
            cursor.execute("ALTER TABLE driving_licenses ADD COLUMN driver_photo TEXT")
        if 'signature_data' not in license_columns:
            cursor.execute("ALTER TABLE driving_licenses ADD COLUMN signature_data TEXT")
        
        # Add photo field to officers
        cursor.execute("PRAGMA table_info(officers)")
        officer_columns = [column[1] for column in cursor.fetchall()]
        if 'officer_photo' not in officer_columns:
            cursor.execute("ALTER TABLE officers ADD COLUMN officer_photo TEXT")
        
        # Add comprehensive car disc fields
        cursor.execute("PRAGMA table_info(car_discs)")
        car_disc_columns = [column[1] for column in cursor.fetchall()]
        car_disc_fields_to_add = {
            'vehicle_register_number': 'TEXT',
            'vehicle_vin': 'TEXT',
            'series_name': 'TEXT',
            'vehicle_category': 'TEXT',
            'driven_type': 'TEXT',
            'vehicle_description': 'TEXT',
            'tare_weight': 'REAL',
            'roadworthy_test_date': 'DATE',
            'national_vehicle_classification': 'TEXT',
            'control_number': 'TEXT',
            'register_authority': 'TEXT',
            'date_of_expiry': 'DATE',
            'fees': 'REAL',
            'gvm': 'REAL',
            'persons': 'INTEGER',
            'seated': 'INTEGER',
            'standing': 'INTEGER',
            'date_of_test': 'DATE',
            'owner_id_type': 'TEXT',
            'owner_country_issued': 'TEXT',
            'owner_signature': 'TEXT'
        }
        
        for field, field_type in car_disc_fields_to_add.items():
            if field not in car_disc_columns:
                cursor.execute(f"ALTER TABLE car_discs ADD COLUMN {field} {field_type}")
        
        # Remove obsolete columns from car_discs (vehicle_model, vehicle_year, chassis_number)
        # SQLite doesn't support DROP COLUMN, so we need to recreate the table
        obsolete_columns = ['vehicle_model', 'vehicle_year', 'chassis_number']
        has_obsolete = any(col in car_disc_columns for col in obsolete_columns)
        
        if has_obsolete:
            print("=" * 60)
            print("MIGRATING CAR_DISCS TABLE - REMOVING OBSOLETE COLUMNS")
            print("=" * 60)
            # Get all current columns except the obsolete ones
            cursor.execute("PRAGMA table_info(car_discs)")
            all_columns = cursor.fetchall()
            keep_columns = [col[1] for col in all_columns if col[1] not in obsolete_columns]
            columns_str = ', '.join(keep_columns)
            
            # Create new table without obsolete columns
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
            
            # Copy data from old table to new table (only matching columns)
            try:
                cursor.execute(f"INSERT INTO car_discs_new ({columns_str}) SELECT {columns_str} FROM car_discs")
                cursor.execute("DROP TABLE car_discs")
                cursor.execute("ALTER TABLE car_discs_new RENAME TO car_discs")
                print("Car discs table migration completed successfully!")
            except Exception as e:
                print(f"Migration error (table may already be migrated): {e}")
        
        # Add comprehensive vehicle fields (Note: SQLite doesn't support UNIQUE in ALTER TABLE)
        cursor.execute("PRAGMA table_info(vehicles)")
        vehicle_columns = [column[1] for column in cursor.fetchall()]
        vehicle_fields_to_add = {
            'vin': 'TEXT',  # UNIQUE constraint will be checked in application code
            'series_name': 'TEXT',
            'vehicle_category': 'TEXT',
            'driven_type': 'TEXT',
            'vehicle_description': 'TEXT',
            'vehicle_status': 'TEXT',
            'registering_authority': 'TEXT',
            'previous_plate_1': 'TEXT',
            'previous_plate_2': 'TEXT',
            'previous_plate_3': 'TEXT',
            'holder_id_type': 'TEXT',
            'holder_id_number': 'TEXT',
            'holder_country': 'TEXT',
            'holder_surname_initials': 'TEXT',
            'holder_address': 'TEXT',
            'holder_contact': 'TEXT',
            'holder_email': 'TEXT',
            'owner_id_type': 'TEXT',
            'owner_id_number': 'TEXT',
            'owner_country': 'TEXT',
            'owner_surname_initials': 'TEXT',
            'owner_issue_number': 'TEXT',
            'owner_date_of_issue': 'DATE',
            'owner_registering_authority': 'TEXT',
            'owner_signature': 'TEXT',
            'qr_code_data': 'TEXT',
            'qr_code_file': 'TEXT'
        }
        
        for field, field_type in vehicle_fields_to_add.items():
            if field not in vehicle_columns:
                cursor.execute(f"ALTER TABLE vehicles ADD COLUMN {field} {field_type}")
        
        # Create officer_activity table to track scans and actions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS officer_activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                officer_id INTEGER NOT NULL,
                officer_staff_number TEXT NOT NULL,
                activity_type TEXT NOT NULL, -- 'license_scan', 'disc_scan', 'ticket_issued'
                activity_date DATE NOT NULL,
                activity_time TIME NOT NULL,
                reference_id TEXT, -- ticket_number, license_id, etc.
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (officer_id) REFERENCES officers (id)
            )
        ''')
        
        # ticket_clearances table removed

        # Create default admin if not exists
        cursor.execute("SELECT COUNT(*) FROM admins WHERE username = ?", ("admin/citypolice",))
        if cursor.fetchone()[0] == 0:
            default_password = self.hash_password("admin123")
            cursor.execute("INSERT INTO admins (username, password_hash) VALUES (?, ?)",
                         ("admin/citypolice", default_password))

        conn.commit()
        conn.close()

    def hash_password(self, password):
        """Hash a password for secure storage"""
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_password(self, password, hashed_password):
        """Verify a password against its hash"""
        return self.hash_password(password) == hashed_password

    def login(self, username, password, role="admin"):
        """Authenticate user login"""
        try:
            conn = sqlite3.connect(self.db_name)
            conn.row_factory = sqlite3.Row  # This enables column access by name
            cursor = conn.cursor()
            
            # For admin, try multiple candidate usernames (exact, suffix, prefixed)
            if role == "admin":
                candidates = [username]
                if "/" in username:
                    candidates.append(username.split("/")[-1])  # allow 'admin/citypolice' -> 'citypolice'
                else:
                    candidates.append(f"admin/{username}")       # allow 'citypolice' -> 'admin/citypolice'
                # Deduplicate while preserving order
                seen = set()
                candidates = [u for u in candidates if not (u in seen or seen.add(u))]

                for cand in candidates:
                    cursor.execute("SELECT id, username, password_hash FROM admins WHERE username = ?", (cand,))
                    user = cursor.fetchone()
                    if not user:
                        continue

                    password_match = self.verify_password(password, user['password_hash'])
                    if password_match:
                        return True, (user['id'], user['username'])
                
            else:
                # For officers, search by staff_number or email
                cursor.execute("""
                    SELECT id, staff_number, email, password_hash 
                    FROM officers 
                    WHERE (staff_number = ? OR email = ?) AND password_hash = ?
                """, (username, username, self.hash_password(password)))
                
                user = cursor.fetchone()
                if user:
                    return True, (user['id'], user['staff_number'])

            return False, None
            
        except Exception as e:
            print(f"Login error: {str(e)}")
            return False, None
            
        finally:
            if 'conn' in locals():
                conn.close()

    def add_officer(self, officer_data):
        """Add a new officer to the system with photo"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO officers
                (staff_number, surname, first_name, middle_name, date_of_birth, id_number,
                 years_experience, rank, email, password_hash, signature, officer_photo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                officer_data['staff_number'],
                officer_data['surname'],
                officer_data['first_name'],
                officer_data['middle_name'],
                officer_data['date_of_birth'],
                officer_data['id_number'],
                officer_data['years_experience'],
                officer_data['rank'],
                officer_data['email'],
                self.hash_password(officer_data['password']),
                officer_data['signature'],
                officer_data.get('officer_photo', '')
            ))

            conn.commit()
            conn.close()
            return True, "Officer added successfully!"
        except sqlite3.IntegrityError as e:
            conn.close()
            return False, f"Error adding officer: {str(e)}"

    def get_officer_stats(self, officer_id):
        """Get officer activity statistics"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        # Get counts for different activity types
        cursor.execute("""
            SELECT activity_type, COUNT(*) as count
            FROM activity_logs
            WHERE officer_id = ?
            GROUP BY activity_type
        """, (officer_id,))

        stats = {'disc_scan': 0, 'license_scan': 0, 'ticket_issued': 0}
        for activity_type, count in cursor.fetchall():
            if activity_type in stats:
                stats[activity_type] = count

        conn.close()
        return stats

    def log_activity(self, officer_id, activity_type, details=None):
        """Log an officer's activity"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO activity_logs (officer_id, activity_type, activity_date, details)
            VALUES (?, ?, ?, ?)
        """, (officer_id, activity_type, date.today(), details))

        conn.commit()
        conn.close()

    def get_all_officers(self):
        """Get all officers for admin view"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, staff_number, surname, first_name, middle_name, rank,
                   years_experience, email, date_of_birth
            FROM officers
            ORDER BY surname, first_name
        """)

        officers = cursor.fetchall()
        conn.close()
        return officers

    def get_officer_by_staff_number(self, staff_number):
        """Get officer details by staff number"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, staff_number, surname, first_name, middle_name, date_of_birth, 
                   id_number, years_experience, rank, email, password_hash, signature
            FROM officers 
            WHERE staff_number = ?
        """, (staff_number,))

        officer = cursor.fetchone()
        conn.close()
        return officer

    def get_officer_by_id(self, officer_id):
        """Get officer details by ID"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, staff_number, surname, first_name, middle_name, date_of_birth, 
                   id_number, years_experience, rank, email, password_hash, signature, officer_photo
            FROM officers 
            WHERE id = ?
        """, (officer_id,))

        officer = cursor.fetchone()
        conn.close()
        return officer

    def delete_officer(self, officer_id):
        """Delete an officer from the system and clean up associated files"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            # First, get officer details to find associated files
            cursor.execute("SELECT officer_photo, signature FROM officers WHERE id = ?", (officer_id,))
            officer_files = cursor.fetchone()
            
            # Delete all activity logs for this officer
            cursor.execute("DELETE FROM activity_logs WHERE officer_id = ?", (officer_id,))
            
            # Delete from officer_activity table if exists
            cursor.execute("DELETE FROM officer_activity WHERE officer_id = ?", (officer_id,))

            # Delete the officer record
            cursor.execute("DELETE FROM officers WHERE id = ?", (officer_id,))

            conn.commit()
            conn.close()
            
            # Clean up associated files
            if officer_files:
                import os
                
                # Delete officer photo if exists
                if officer_files[0]:
                    photo_path = os.path.join('static', 'officer_photos', officer_files[0])
                    try:
                        if os.path.exists(photo_path):
                            os.remove(photo_path)
                    except Exception as e:
                        print(f"Warning: Could not delete officer photo {photo_path}: {e}")
                
                # Delete signature file if exists
                if officer_files[1]:
                    signature_path = os.path.join('static', 'signatures', officer_files[1])
                    try:
                        if os.path.exists(signature_path):
                            os.remove(signature_path)
                    except Exception as e:
                        print(f"Warning: Could not delete signature file {signature_path}: {e}")
            
            return True, "Officer and associated files deleted successfully!"
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error deleting officer: {str(e)}"

    def add_license(self, license_data):
        """Add a new driving license to the system with photo and signature"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO driving_licenses
                (id_number, license_number, surname, first_name, date_of_birth, gender,
                 issued_by, driver_restrictions, license_code, first_issue_date, qr_code_data, qr_code_file,
                 driver_photo, signature_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                license_data['id_number'],
                license_data['license_number'],
                license_data['surname'],
                license_data['first_name'],
                license_data['date_of_birth'],
                license_data['gender'],
                license_data['issued_by'],
                license_data.get('driver_restrictions', ''),
                license_data['license_code'],
                license_data['first_issue_date'],
                license_data.get('qr_code_data', ''),
                license_data.get('qr_code_file', ''),
                license_data.get('driver_photo', ''),
                license_data.get('signature_data', '')
            ))

            conn.commit()
            conn.close()
            return True, "License added successfully!"
        except sqlite3.IntegrityError as e:
            conn.close()
            if 'id_number' in str(e):
                return False, "Error: This ID number already exists in the system!"
            elif 'license_number' in str(e):
                return False, "Error: This license number already exists in the system!"
            else:
                return False, f"Error adding license: {str(e)}"

    def get_all_licenses(self):
        """Get all driving licenses"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_number, license_number, surname, first_name, date_of_birth, gender,
                   issued_by, driver_restrictions, license_code, first_issue_date, qr_code_file
            FROM driving_licenses
            ORDER BY surname, first_name
        """)

        licenses = cursor.fetchall()
        conn.close()
        return licenses

    def get_license_by_id(self, id_number):
        """Get license details by ID number"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_number, license_number, surname, first_name, date_of_birth, gender,
                   issued_by, driver_restrictions, license_code, first_issue_date, driver_photo, signature_data
            FROM driving_licenses
            WHERE id_number = ?
        """, (id_number,))

        license = cursor.fetchone()
        conn.close()
        return license

    def get_license_by_license_number(self, license_number):
        """Get license details by license number"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_number, license_number, surname, first_name, date_of_birth, gender,
                   issued_by, driver_restrictions, license_code, first_issue_date, driver_photo, signature_data
            FROM driving_licenses
            WHERE license_number = ?
        """, (license_number,))

        license = cursor.fetchone()
        conn.close()
        return license

    def delete_license(self, id_number):
        """Delete a driving license"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM driving_licenses WHERE id_number = ?", (id_number,))
            conn.commit()
            conn.close()
            return True, "License deleted successfully!"
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error deleting license: {str(e)}"

    def add_vehicle(self, vehicle_data):
        """Add a new vehicle to the system with comprehensive information"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            # Check if VIN already exists (application-level UNIQUE constraint)
            cursor.execute("SELECT plate_number FROM vehicles WHERE vin = ?", (vehicle_data['vin'].upper(),))
            if cursor.fetchone():
                conn.close()
                return False, "Error: This VIN already exists in the system! Each vehicle must have a unique VIN."
            
            cursor.execute("""
                INSERT INTO vehicles
                (plate_number, registration_number, make, model, vehicle_type, color,
                 vin, series_name, vehicle_category, driven_type, vehicle_description,
                 vehicle_status, registering_authority, previous_plate_1, previous_plate_2,
                 previous_plate_3, holder_id_type, holder_id_number, holder_country,
                 holder_surname_initials, holder_address, holder_contact, holder_email,
                 owner_id_type, owner_id_number, owner_country, owner_surname_initials,
                 owner_issue_number, owner_date_of_issue, owner_registering_authority,
                 owner_signature, qr_code_data, qr_code_file)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                vehicle_data['plate_number'].upper(),
                vehicle_data.get('registration_number', vehicle_data['plate_number']).upper(),  # registration_number
                vehicle_data['make'],
                vehicle_data['model'],
                vehicle_data.get('vehicle_category', ''),
                vehicle_data['color'],
                vehicle_data['vin'].upper(),
                vehicle_data.get('series_name', ''),
                vehicle_data.get('vehicle_category', ''),
                vehicle_data.get('driven_type', ''),
                vehicle_data.get('vehicle_description', ''),
                vehicle_data.get('vehicle_status', ''),
                vehicle_data.get('registering_authority', ''),
                vehicle_data.get('previous_plate_1', ''),
                vehicle_data.get('previous_plate_2', ''),
                vehicle_data.get('previous_plate_3', ''),
                vehicle_data.get('holder_id_type', ''),
                vehicle_data.get('holder_id_number', ''),
                vehicle_data.get('holder_country', ''),
                vehicle_data.get('holder_surname_initials', ''),
                vehicle_data.get('holder_address', ''),
                vehicle_data.get('holder_contact', ''),
                vehicle_data.get('holder_email', ''),
                vehicle_data.get('owner_id_type', ''),
                vehicle_data.get('owner_id_number', ''),
                vehicle_data.get('owner_country', ''),
                vehicle_data.get('owner_surname_initials', ''),
                vehicle_data.get('owner_issue_number', ''),
                vehicle_data.get('owner_date_of_issue', ''),
                vehicle_data.get('owner_registering_authority', ''),
                vehicle_data.get('owner_signature'),
                vehicle_data.get('qr_code_data'),
                vehicle_data.get('qr_code_file')
            ))

            conn.commit()
            conn.close()
            return True, "Vehicle registered successfully!"
        except sqlite3.IntegrityError as e:
            conn.close()
            if 'plate_number' in str(e).lower():
                return False, "Error: This plate number already exists in the system!"
            else:
                return False, f"Error adding vehicle: {str(e)}"

    # get_all_vehicles method removed

    def get_vehicle_by_plate(self, plate_number):
        """Get vehicle details by plate number"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT plate_number, registration_number, make, model, vehicle_type, color, vin
            FROM vehicles
            WHERE plate_number = ?
        """, (plate_number.upper(),))

        vehicle = cursor.fetchone()
        conn.close()
        return vehicle

    def delete_vehicle(self, plate_number):
        """Delete a vehicle"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM vehicles WHERE plate_number = ?", (plate_number.upper(),))
            conn.commit()
            conn.close()
            return True, "Vehicle deleted successfully!"
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error deleting vehicle: {str(e)}"

    # Car Disc Management Methods
    def add_car_disc(self, disc_data):
        """Add a new car disc to the system"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            # Calculate expiry date (1 year from issue date)
            from datetime import datetime, timedelta
            issue_date = datetime.strptime(disc_data['date_issued'], '%Y-%m-%d')
            expiry_date = issue_date + timedelta(days=365)

            # Generate comprehensive QR code data in JSON format
            import json
            import hashlib
            from datetime import datetime
            
            # Generate security hash for verification
            security_string = f"{disc_data['plate_number']}{disc_data['owner_id_number']}{disc_data['date_issued']}"
            security_hash = hashlib.sha256(security_string.encode()).hexdigest()[:16]
            
            # Get additional vehicle data from vehicles table if exists
            vehicle_info = {}
            try:
                conn_temp = sqlite3.connect(self.db_name)
                cursor_temp = conn_temp.cursor()
                cursor_temp.execute("SELECT * FROM vehicles WHERE plate_number = ?", (disc_data['plate_number'].upper(),))
                vehicle_record = cursor_temp.fetchone()
                conn_temp.close()
                
                if vehicle_record:
                    # Map vehicle database fields
                    vehicle_columns = ['plate_number', 'registration_number', 'make', 'model', 'vehicle_type', 'color',
                                     'vin', 'series_name', 'vehicle_category', 'driven_type', 'vehicle_description',
                                     'vehicle_status', 'registering_authority', 'previous_plate_1', 'previous_plate_2',
                                     'previous_plate_3', 'holder_id_type', 'holder_id_number', 'holder_country',
                                     'holder_surname_initials', 'holder_address', 'holder_contact', 'holder_email',
                                     'owner_id_type', 'owner_id_number', 'owner_country', 'owner_surname_initials',
                                     'owner_issue_number', 'owner_date_of_issue', 'owner_registering_authority']
                    
                    for i, value in enumerate(vehicle_record[:len(vehicle_columns)]):
                        if i < len(vehicle_columns):
                            vehicle_info[vehicle_columns[i]] = value or ''
            except Exception as e:
                print(f"Error fetching vehicle data: {e}")
            
            # Create car disc QR data with specified fields only
            qr_disc_data = {
                "plate_number": disc_data['plate_number'],
                "vehicle_register_number": disc_data.get('vehicle_register_number', ''),
                "vin": disc_data.get('vehicle_vin', ''),
                "fees": disc_data.get('fees', ''),
                "engine_number": disc_data.get('engine_number', ''),
                "gvm": disc_data.get('gvm', ''),
                "tare": disc_data.get('tare_weight', ''),
                "vehicle_make": disc_data['vehicle_make'],
                "vehicle_description": disc_data.get('vehicle_description', ''),
                "date_of_test": disc_data.get('date_of_test', ''),
                "persons": disc_data.get('persons', ''),
                "seated": disc_data.get('seated', ''),
                "standing": disc_data.get('standing', ''),
                "date_of_expiry": disc_data.get('date_of_expiry', ''),
                "color": disc_data['vehicle_color'],
                "type_of_identification": disc_data.get('owner_id_type', ''),
                "identification_number": disc_data['owner_id_number'],
                "name_and_initials": disc_data['owner_name'],
                "country_issued": disc_data.get('owner_country_issued', ''),
                "signature": disc_data.get('owner_signature', '')[:100] if disc_data.get('owner_signature', '') else '',
                "security_hash": security_hash
            }
            
            # Convert to JSON for QR code
            qr_data = json.dumps(qr_disc_data, separators=(',', ':'))
            
            # Check QR data size
            qr_data_size = len(qr_data)
            print(f"Car Disc QR data size: {qr_data_size} characters")

            # Generate barcode file
            from barcode_utils import generate_vehicle_barcode
            barcode_folder = 'static/barcodes'
            os.makedirs(barcode_folder, exist_ok=True)
            barcode_filename = f"disc_{disc_data['plate_number']}.png"
            barcode_filepath = os.path.join(barcode_folder, barcode_filename)

            try:
                # Generate barcode for car disc data
                barcode_content, barcode_data = generate_vehicle_barcode(disc_data, barcode_filepath)
                
                if barcode_content:
                    print(f"Car Disc barcode generated successfully at {barcode_filepath}")
                    print(f"Barcode content: {barcode_content}")
                else:
                    print("Failed to generate car disc barcode")
                    raise ValueError("Barcode generation failed")
                
            except Exception as e:
                print(f"Car Disc barcode generation failed: {e}")
                raise

            disc_data['qr_code_data'] = barcode_data if barcode_data else qr_data
            disc_data['qr_code_file'] = barcode_filename
            
            cursor.execute('''
                INSERT INTO car_discs (
                    plate_number, vehicle_register_number, vehicle_vin, owner_name, owner_id_type,
                    owner_id_number, owner_country_issued, owner_address, owner_phone, owner_signature,
                    vehicle_make, series_name, vehicle_category, driven_type, vehicle_color, 
                    vehicle_description, engine_number, tare_weight, roadworthy_test_date, 
                    national_vehicle_classification, control_number, register_authority, date_of_expiry, 
                    fees, gvm, persons, seated, standing, date_of_test, date_issued, date_expires, 
                    qr_code_data, qr_code_file
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                disc_data['plate_number'].upper(),
                disc_data.get('vehicle_register_number', '').upper(),
                disc_data.get('vehicle_vin', '').upper(),
                disc_data['owner_name'],
                disc_data.get('owner_id_type', ''),
                disc_data['owner_id_number'],
                disc_data.get('owner_country_issued', ''),
                disc_data['owner_address'],
                disc_data.get('owner_phone', ''),
                disc_data.get('owner_signature', ''),
                disc_data['vehicle_make'],
                disc_data.get('series_name', ''),
                disc_data.get('vehicle_category', ''),
                disc_data.get('driven_type', ''),
                disc_data['vehicle_color'],
                disc_data.get('vehicle_description', ''),
                disc_data.get('engine_number', ''),
                disc_data.get('tare_weight') or None,
                disc_data.get('roadworthy_test_date') or None,
                disc_data.get('national_vehicle_classification', ''),
                disc_data.get('control_number', '').upper(),
                disc_data.get('register_authority', ''),
                disc_data.get('date_of_expiry') or None,
                disc_data.get('fees') or None,
                disc_data.get('gvm') or None,
                disc_data.get('persons') or None,
                disc_data.get('seated') or None,
                disc_data.get('standing') or None,
                disc_data.get('date_of_test') or None,
                disc_data['date_issued'],
                expiry_date.strftime('%Y-%m-%d'),
                disc_data.get('qr_code_data', ''),
                disc_data.get('qr_code_file', '')
            ))
            conn.commit()
            conn.close()
            return True, "Car disc added successfully!"
        except sqlite3.IntegrityError:
            conn.close()
            return False, "A disc with this plate number already exists!"
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error adding car disc: {str(e)}"

    def get_all_car_discs(self):
        """Get all car discs"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, plate_number, owner_name, owner_id_number, vehicle_make, 
                   date_issued, date_expires, status, qr_code_file, qr_code_data
            FROM car_discs 
            ORDER BY date_issued DESC
        ''')
        
        discs = cursor.fetchall()
        conn.close()
        return discs

    def get_car_disc_by_plate(self, plate_number):
        """Get car disc by plate number"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, plate_number, owner_name, owner_id_number, owner_address, owner_phone,
                   vehicle_make, vehicle_color, engine_number, date_issued, date_expires, status,
                   vehicle_register_number, vehicle_vin
            FROM car_discs WHERE plate_number = ?
        ''', (plate_number.upper(),))
        
        disc = cursor.fetchone()
        conn.close()
        return disc

    def delete_car_disc(self, disc_id):
        """Delete a car disc"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM car_discs WHERE id = ?", (disc_id,))
            conn.commit()
            conn.close()
            return True, "Car disc deleted successfully!"
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error deleting car disc: {str(e)}"

    def update_disc_status(self, disc_id, status):
        """Update car disc status"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            cursor.execute("UPDATE car_discs SET status = ? WHERE id = ?", (status, disc_id))
            conn.commit()
            conn.close()
            return True, f"Disc status updated to {status}!"
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error updating disc status: {str(e)}"

    # Ticket Management Methods
    def add_ticket(self, ticket_data):
        """Add a new ticket and check for warrant generation"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            # Generate unique ticket number
            import random
            import string
            ticket_number = 'TK' + ''.join(random.choices(string.digits, k=8))
            
            # Check if DUI violation for permanent conviction
            is_dui = 'dui' in ticket_data['violation_type'].lower() or 'drunk' in ticket_data['violation_type'].lower() or 'alcohol' in ticket_data['violation_type'].lower()
            permanent_conviction = 1 if is_dui else 0
            
            cursor.execute("""
                INSERT INTO tickets (
                    ticket_number, driver_id_number, driver_name, license_number,
                    violation_type, violation_details, fine_amount, plate_number,
                    vehicle_make, vehicle_model, vehicle_type, vehicle_color, court_date, court_time, court_location,
                    officer_id, officer_name, officer_staff_number, issue_date, issue_time,
                    incident_town, incident_street, incident_time, incident_date, permanent_conviction
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ticket_number,
                ticket_data['driver_id_number'],
                ticket_data['driver_name'],
                ticket_data.get('license_number', ''),
                ticket_data['violation_type'],
                ticket_data.get('violation_details', ''),
                ticket_data['fine_amount'],
                ticket_data.get('plate_number', ''),
                ticket_data.get('vehicle_make', ''),
                # For backward compatibility, store vehicle_register_number in vehicle_model field
                ticket_data.get('vehicle_register_number', ''),
                # For backward compatibility, store vehicle_vin in vehicle_type field  
                ticket_data.get('vehicle_vin', ''),
                ticket_data.get('vehicle_color', ''),
                ticket_data.get('court_date', ''),
                ticket_data.get('court_time', ''),
                ticket_data.get('court_location', ''),
                ticket_data['officer_id'],
                ticket_data['officer_name'],
                ticket_data['officer_staff_number'],
                ticket_data['issue_date'],
                ticket_data.get('issue_time', ''),
                ticket_data.get('incident_town', ''),
                ticket_data.get('incident_street', ''),
                ticket_data.get('incident_time', ''),
                ticket_data.get('incident_date', ''),
                permanent_conviction
            ))

            conn.commit()
            
            # Log officer activity for ticket issuance
            self.log_officer_activity(
                ticket_data['officer_id'],
                ticket_data['officer_staff_number'],
                'ticket_issued',
                ticket_number
            )
            
            # Check if driver now has exactly 3 active tickets (warrant on 3rd ticket)
            cursor.execute("""
                SELECT COUNT(*) FROM tickets 
                WHERE driver_id_number = ? AND status = 'active'
            """, (ticket_data['driver_id_number'],))
            
            ticket_count = cursor.fetchone()[0]
            
            warrant_generated = False
            if ticket_count == 3:
                # Generate arrest warrant
                warrant_result = self.generate_arrest_warrant(
                    ticket_data['driver_id_number'],
                    ticket_data['driver_name'],
                    ticket_data.get('license_number', ''),
                    ticket_count,
                    ticket_data['officer_id'],
                    ticket_data['officer_name']
                )
                warrant_generated = warrant_result[0]
            
            conn.close()
            return True, f"Ticket {ticket_number} issued successfully!", warrant_generated, ticket_count
            
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error adding ticket: {str(e)}", False, 0

    def get_ticket_by_number(self, ticket_number):
        """Get ticket details by ticket number"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT ticket_number, driver_id_number, driver_name, license_number,
                   violation_type, violation_details, fine_amount, plate_number,
                   vehicle_make, vehicle_model, vehicle_type, vehicle_color, court_date, court_time, court_location,
                   officer_id, officer_name, officer_staff_number, issue_date, status, issue_time,
                   incident_town, incident_street, incident_time, incident_date, permanent_conviction
            FROM tickets
            WHERE ticket_number = ?
        """, (ticket_number,))

        ticket = cursor.fetchone()
        conn.close()
        return ticket

    def get_driver_tickets(self, driver_id_number):
        """Get all tickets for a driver"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT ticket_number, violation_type, fine_amount, issue_date, status, officer_name
            FROM tickets
            WHERE driver_id_number = ?
            ORDER BY issue_date DESC
        """, (driver_id_number,))

        tickets = cursor.fetchall()
        conn.close()
        return tickets

    def get_driver_ticket_count(self, driver_id_number):
        """Get active ticket count for a driver"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) FROM tickets 
            WHERE driver_id_number = ? AND status = 'active'
        """, (driver_id_number,))

        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_vehicle_tickets(self, plate_number):
        """Get all tickets for a vehicle by plate number"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT ticket_number, violation_type, fine_amount, issue_date, status, 
                   officer_name, driver_name, driver_id_number
            FROM tickets
            WHERE plate_number = ?
            ORDER BY issue_date DESC
        """, (plate_number.upper(),))

        tickets = cursor.fetchall()
        conn.close()
        return tickets
    
    def get_vehicle_ticket_count(self, plate_number):
        """Get active ticket count for a vehicle"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) FROM tickets 
            WHERE plate_number = ? AND status = 'active'
        """, (plate_number.upper(),))

        count = cursor.fetchone()[0]
        conn.close()
        return count

    def generate_arrest_warrant(self, driver_id_number, driver_name, license_number, ticket_count, officer_id, officer_name):
        """Generate arrest warrant for driver with 3+ tickets"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            # Check if warrant already exists
            cursor.execute("""
                SELECT COUNT(*) FROM arrest_warrants 
                WHERE driver_id_number = ? AND status = 'active'
            """, (driver_id_number,))
            
            if cursor.fetchone()[0] > 0:
                conn.close()
                return False, "Active warrant already exists for this driver"

            # Generate unique warrant number
            import random
            import string
            warrant_number = 'WR' + ''.join(random.choices(string.digits, k=8))
            
            cursor.execute("""
                INSERT INTO arrest_warrants (
                    warrant_number, driver_id_number, driver_name, license_number,
                    reason, ticket_count, issue_date, issued_by_officer_id, issued_by_officer_name
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                warrant_number,
                driver_id_number,
                driver_name,
                license_number,
                f"Multiple traffic violations - {ticket_count} active tickets",
                ticket_count,
                date.today(),
                officer_id,
                officer_name
            ))

            conn.commit()
            conn.close()
            return True, f"Arrest warrant {warrant_number} generated successfully!"
            
        except sqlite3.Error as e:
            conn.close()
            return False, f"Error generating warrant: {str(e)}"

    def get_driver_warrants(self, driver_id_number):
        """Get active warrants for a driver"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT warrant_number, reason, issue_date, status, issued_by_officer_name
            FROM arrest_warrants
            WHERE driver_id_number = ? AND status = 'active'
            ORDER BY issue_date DESC
        """, (driver_id_number,))

        warrants = cursor.fetchall()
        conn.close()
        return warrants
    
    def log_officer_activity(self, officer_id, officer_staff_number, activity_type, reference_id=None):
        """Log officer activity (license scan, disc scan, ticket issued)"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            from datetime import datetime
            cursor.execute("""
                INSERT INTO officer_activity (
                    officer_id, officer_staff_number, activity_type, 
                    activity_date, activity_time, reference_id
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (
                officer_id, 
                officer_staff_number, 
                activity_type,
                datetime.now().strftime('%Y-%m-%d'),
                datetime.now().strftime('%H:%M:%S'),
                reference_id
            ))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            print(f"Error logging activity: {e}")
            return False
    
    def get_officer_statistics(self, officer_id=None):
        """Get statistics for a specific officer or all officers"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        if officer_id:
            # Get stats for specific officer
            cursor.execute("""
                SELECT 
                    o.id,
                    o.staff_number,
                    o.first_name || ' ' || o.surname as name,
                    COUNT(DISTINCT CASE WHEN oa.activity_type = 'ticket_issued' THEN oa.id END) as tickets_issued,
                    COUNT(DISTINCT CASE WHEN oa.activity_type = 'license_scan' THEN oa.id END) as licenses_scanned,
                    COUNT(DISTINCT CASE WHEN oa.activity_type = 'disc_scan' THEN oa.id END) as discs_scanned
                FROM officers o
                LEFT JOIN officer_activity oa ON o.id = oa.officer_id
                WHERE o.id = ?
                GROUP BY o.id
            """, (officer_id,))
        else:
            # Get stats for all officers
            cursor.execute("""
                SELECT 
                    o.id,
                    o.staff_number,
                    o.first_name || ' ' || o.surname as name,
                    COUNT(DISTINCT CASE WHEN oa.activity_type = 'ticket_issued' THEN oa.id END) as tickets_issued,
                    COUNT(DISTINCT CASE WHEN oa.activity_type = 'license_scan' THEN oa.id END) as licenses_scanned,
                    COUNT(DISTINCT CASE WHEN oa.activity_type = 'disc_scan' THEN oa.id END) as discs_scanned
                FROM officers o
                LEFT JOIN officer_activity oa ON o.id = oa.officer_id
                GROUP BY o.id
                ORDER BY tickets_issued DESC
            """)
        
        stats = cursor.fetchall()
        conn.close()
        return stats
    
    def delete_ticket(self, ticket_number):
        """Delete a ticket (for paid/resolved tickets)"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            # Check if ticket exists
            cursor.execute("SELECT * FROM tickets WHERE ticket_number = ?", (ticket_number,))
            ticket = cursor.fetchone()
            
            if not ticket:
                conn.close()
                return False, "Ticket not found"
            
            # Delete the ticket
            cursor.execute("DELETE FROM tickets WHERE ticket_number = ?", (ticket_number,))
            conn.commit()
            conn.close()
            return True, f"Ticket {ticket_number} deleted successfully"
        except Exception as e:
            conn.close()
            return False, f"Error deleting ticket: {str(e)}"
    
    def get_admin_dashboard_stats(self):
        """Get statistics for admin dashboard"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Total tickets
        cursor.execute("SELECT COUNT(*) FROM tickets")
        total_tickets = cursor.fetchone()[0]
        
        # Total officers
        cursor.execute("SELECT COUNT(*) FROM officers")
        total_officers = cursor.fetchone()[0]
        
        # Total vehicles
        cursor.execute("SELECT COUNT(*) FROM vehicles")
        total_vehicles = cursor.fetchone()[0]
        
        # Active warrants
        cursor.execute("SELECT COUNT(*) FROM arrest_warrants WHERE status = 'active'")
        active_warrants = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_tickets': total_tickets,
            'total_officers': total_officers,
            'total_vehicles': total_vehicles,
            'active_warrants': active_warrants
        }
    
    def get_all_tickets(self):
        """Get all tickets for admin management"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM tickets ORDER BY issue_date DESC, issue_time DESC
        """)
        
        tickets = cursor.fetchall()
        conn.close()
        return tickets
    
    def get_all_warrants(self):
        """Get all warrants"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM arrest_warrants ORDER BY issue_date DESC
        """)
        
        warrants = cursor.fetchall()
        conn.close()
        return warrants
    
    def get_active_warrants_count(self):
        """Get count of drivers with active arrest warrants"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(DISTINCT driver_id_number) 
            FROM arrest_warrants 
            WHERE status = 'active'
        """)
        
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    # Ticket clearance methods removed
    
    def get_active_tickets_count(self):
        """Get count of active tickets"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(*) FROM tickets WHERE status = 'active'
        """)
        
        count = cursor.fetchone()[0]
        conn.close()
        return count

# Initialize the system
try:
    system = CityPoliceSystem()
    print("Database initialized successfully!")
except Exception as e:
    print(f"Database initialization failed: {e}")
    system = None

def get_namibian_public_holidays(year):
    """Get list of Namibian public holidays for a given year"""
    holidays = []
    
    # Fixed date holidays
    holidays.append(date(year, 1, 1))    # New Year's Day
    holidays.append(date(year, 3, 21))   # Independence Day
    holidays.append(date(year, 5, 1))    # Workers' Day
    holidays.append(date(year, 5, 4))    # Cassinga Day
    holidays.append(date(year, 5, 25))   # Africa Day
    holidays.append(date(year, 8, 26))   # Heroes' Day
    holidays.append(date(year, 12, 10))  # Human Rights Day
    holidays.append(date(year, 12, 25))  # Christmas Day
    holidays.append(date(year, 12, 26))  # Family Day
    
    # Easter-related holidays (approximation - would need proper Easter calculation)
    # For simplicity, using fixed dates (should be calculated properly)
    from datetime import timedelta
    easter = date(year, 4, 9)  # Approximate, varies each year
    holidays.append(easter - timedelta(days=2))  # Good Friday
    holidays.append(easter + timedelta(days=1))  # Easter Monday
    holidays.append(easter + timedelta(days=39)) # Ascension Day
    
    return holidays

def is_working_day(check_date):
    """Check if date is a working day (not weekend or public holiday)"""
    # Check if weekend
    if check_date.weekday() >= 5:  # 5=Saturday, 6=Sunday
        return False
    
    # Check if public holiday
    holidays = get_namibian_public_holidays(check_date.year)
    if check_date in holidays:
        return False
    
    return True

def get_available_court_slots(court_location, start_date=None):
    """Get available court slots starting from start_date"""
    if start_date is None:
        start_date = date.today() + timedelta(days=14)  # Start 2 weeks from now
    
    # Court time slots (3-5 cases per day)
    time_slots = ['09:00', '10:00', '11:00', '14:00', '15:00']
    max_cases_per_day = 5
    
    conn = sqlite3.connect(system.db_name)
    cursor = conn.cursor()
    
    current_date = start_date
    max_search_days = 60  # Search up to 60 days ahead
    
    for _ in range(max_search_days):
        if is_working_day(current_date):
            # Check how many cases are scheduled for this court on this date
            cursor.execute("""
                SELECT COUNT(*), court_time FROM tickets 
                WHERE court_location = ? AND court_date = ?
                GROUP BY court_time
            """, (court_location, current_date.strftime('%Y-%m-%d')))
            
            scheduled_slots = {row[1]: row[0] for row in cursor.fetchall() if row[1]}
            
            # Find available slots for this day
            available_slots = []
            for time_slot in time_slots:
                if time_slot not in scheduled_slots:
                    available_slots.append(time_slot)
                    if len(available_slots) >= 1:  # Return first available slot
                        conn.close()
                        return current_date.strftime('%Y-%m-%d'), time_slot
            
            # Check if day has capacity
            total_scheduled = sum(scheduled_slots.values())
            if total_scheduled < max_cases_per_day and available_slots:
                conn.close()
                return current_date.strftime('%Y-%m-%d'), available_slots[0]
        
        current_date += timedelta(days=1)
    
    conn.close()
    # If no slot found, return date far in future
    return (start_date + timedelta(days=30)).strftime('%Y-%m-%d'), '09:00'

def get_local_ip():
    """Get the local IP address of the machine"""
    # Prefer a method that does not require internet connectivity and avoids 127.x if possible
    ip = "127.0.0.1"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # This address does not need to be reachable; it selects the default interface
            s.connect(('10.255.255.255', 1))
            ip = s.getsockname()[0]
        finally:
            s.close()
    except Exception:
        pass

    if ip.startswith('127.'):
        try:
            hostname = socket.gethostname()
            # Try hostname resolution first
            candidate = socket.gethostbyname(hostname)
            if candidate and not candidate.startswith('127.'):
                ip = candidate
            else:
                # Enumerate all addresses and pick a non-loopback IPv4
                infos = socket.getaddrinfo(hostname, None, family=socket.AF_INET)
                for info in infos:
                    addr = info[4][0]
                    if addr and not addr.startswith('127.'):
                        ip = addr
                        break
        except Exception:
            pass
    return ip

def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin role for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin access required.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def officer_required(f):
    """Decorator to require officer role for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'officer':
            flash('Officer access required.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    """Redirect to login page as the landing page"""
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        # Normalize to avoid zero-width and exotic unicode differences
        def _norm(s):
            if not isinstance(s, str):
                return ''
            s = unicodedata.normalize('NFKC', s)
            for zw in ("\u200b", "\u200c", "\u200d", "\ufeff"):
                s = s.replace(zw, '')
            return s.strip()
        username = _norm(username)
        password = _norm(password)

        if not username or not password:
            flash('Please enter both username and password.', 'error')
            return render_template('login.html')

        # Determine role based on username format
        if username.startswith("admin/") or "/citypolice" in username:
            role = "admin"
        else:
            role = "officer"

        try:
            # Try admin first regardless of detection
            success, user = system.login(username, password, 'admin')
            role_used = 'admin' if success else None

            if not success:
                # Fallback to officer login
                success, user = system.login(username, password, 'officer')
                role_used = 'officer' if success else None

            if not success:
                flash('Invalid username or password.', 'error')
                return render_template('login.html')

            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = role_used

            # Redirect based on actual role used
            if role_used == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('officer_dashboard'))

        except Exception as e:
            print(f"Login error: {str(e)}")
            flash('An error occurred during login. Please try again.', 'error')
            return render_template('login.html')

    return render_template('login.html')

@app.route('/admin_dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard with statistics"""
    stats = system.get_admin_dashboard_stats()
    
    # Add warrant count (number of drivers with warrants)
    stats['drivers_with_warrants'] = system.get_active_warrants_count()
    
    # Get recent tickets (last 5)
    all_tickets = system.get_all_tickets()
    recent_tickets = all_tickets[:5] if len(all_tickets) > 0 else []
    
    # Get active warrants (last 5)
    all_warrants = system.get_all_warrants()
    active_warrants = [w for w in all_warrants if w[3] == 'active'][:5]
    
    current_date = date.today().strftime('%Y-%m-%d')
    return render_template(
        'admin_dashboard.html',
        stats=stats,
        recent_tickets=recent_tickets,
        active_warrants=active_warrants,
        current_date=current_date
    )

@app.route('/add_officer', methods=['GET', 'POST'])
@admin_required
def add_officer():
    """Add new officer with photo"""
    if request.method == 'POST':
        officer_data = {
            'staff_number': request.form.get('staff_number', '').strip(),
            'surname': request.form.get('surname', '').strip(),
            'first_name': request.form.get('first_name', '').strip(),
            'middle_name': request.form.get('middle_name', '').strip(),
            'date_of_birth': request.form.get('date_of_birth', '').strip(),
            'id_number': request.form.get('id_number', '').strip(),
            'years_experience': request.form.get('years_experience', 0, type=int),
            'rank': request.form.get('rank', '').strip(),
            'email': request.form.get('email', '').strip(),
            'password': request.form.get('password', ''),
            'signature': request.form.get('signature', '').strip()
        }

        # Validate required fields
        required_fields = ['staff_number', 'surname', 'first_name', 'date_of_birth',
                         'id_number', 'years_experience', 'rank', 'email', 'password']

        for field in required_fields:
            if not officer_data[field]:
                flash(f'Please fill in {field.replace("_", " ")}.', 'error')
                return render_template('add_officer.html')

        # Validate email format
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', officer_data['email']):
            flash('Please enter a valid email address.', 'error')
            return render_template('add_officer.html')

        # Validate date format
        try:
            datetime.strptime(officer_data['date_of_birth'], '%Y-%m-%d')
        except ValueError:
            flash('Please enter date of birth in YYYY-MM-DD format.', 'error')
            return render_template('add_officer.html')
        
        # Handle photo upload
        photo_filename = None
        if 'officer_photo' in request.files:
            photo_file = request.files['officer_photo']
            if photo_file and photo_file.filename:
                from werkzeug.utils import secure_filename
                
                # Create unique filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                ext = os.path.splitext(secure_filename(photo_file.filename))[1]
                photo_filename = f"officer_{officer_data['staff_number']}_{timestamp}{ext}"
                photo_filepath = os.path.join('static', 'officer_photos', photo_filename)
                
                try:
                    photo_file.save(photo_filepath)
                    officer_data['officer_photo'] = photo_filename
                except Exception as e:
                    flash(f'Error saving photo: {str(e)}', 'error')
                    return render_template('add_officer.html')

        # Handle signature
        signature_data = request.form.get('signature_data', '').strip()
        signature_filename = None
        
        if signature_data:
            import base64
            
            try:
                # Remove data URL prefix if present
                if 'base64,' in signature_data:
                    signature_data = signature_data.split('base64,')[1]
                
                # Decode and save signature
                signature_bytes = base64.b64decode(signature_data)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                signature_filename = f"officer_signature_{officer_data['staff_number']}_{timestamp}.png"
                signature_filepath = os.path.join('static', 'signatures', signature_filename)
                
                # Create signatures directory if it doesn't exist
                os.makedirs(os.path.dirname(signature_filepath), exist_ok=True)
                
                with open(signature_filepath, 'wb') as f:
                    f.write(signature_bytes)
                    
                officer_data['signature'] = signature_filename
                    
            except Exception as e:
                flash(f'Error saving signature: {str(e)}', 'error')
                return render_template('add_officer.html')
        else:
            # Signature is required
            flash('Please provide a signature by either drawing one or uploading a file.', 'error')
            return render_template('add_officer.html')

        # Add officer
        success, message = system.add_officer(officer_data)

        if success:
            flash(message, 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash(message, 'error')

    return render_template('add_officer.html')

@app.route('/api/officer/<int:officer_id>')
@admin_required
def get_officer_details(officer_id):
    """Get officer details for modal display"""
    officer = system.get_officer_by_id(officer_id)
    
    if officer:
        officer_data = {
            'id': officer[0],
            'staff_number': officer[1],
            'surname': officer[2],
            'first_name': officer[3],
            'middle_name': officer[4] or '',
            'date_of_birth': officer[5],
            'id_number': officer[6],
            'years_experience': officer[7],
            'rank': officer[8],
            'email': officer[9],
            'officer_photo': officer[11] if len(officer) > 11 else ''
        }
        return jsonify({'success': True, 'officer': officer_data})
    else:
        return jsonify({'success': False, 'message': 'Officer not found'})

@app.route('/delete_officer/<int:officer_id>', methods=['POST'])
@admin_required
def delete_officer(officer_id):
    """Delete an officer"""
    success, message = system.delete_officer(officer_id)

    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')

    return redirect(url_for('admin_officers'))

@app.route('/search_plate', methods=['GET'])
@officer_required
def search_plate():
    """Search for vehicle by plate number"""
    plate_number = request.args.get('plate', '').strip().upper()

    if not plate_number:
        return jsonify({'error': 'Plate number is required'}), 400

    vehicle = system.get_vehicle_by_plate(plate_number)
    if vehicle:
        return jsonify({
            'plate_number': vehicle[0],
            'registration_number': vehicle[1],
            'make': vehicle[2],
            'model': vehicle[3],
            'vehicle_type': vehicle[4],
            'color': vehicle[5],
            'status': 'Found'
        })
    else:
        return jsonify({'error': 'Vehicle not found in system'}), 404

@app.route('/officer_dashboard')
@officer_required
def officer_dashboard():
    """Officer dashboard"""
    # Get officer details from session
    officer = system.get_officer_by_staff_number(session['username'])
    if not officer:
        flash('Officer not found.', 'error')
        return redirect(url_for('login'))

    # Get officer stats
    stats = system.get_officer_stats(officer[0])

    return render_template('officer_dashboard.html', officer=officer, stats=stats)

@app.route('/log_activity', methods=['POST'])
@officer_required
def log_activity():
    """Log officer activity"""
    activity_type = request.form.get('activity_type', '')
    details = request.form.get('details', '').strip()
    plate_number = request.form.get('plate_number', '').strip()

    if not activity_type:
        flash('Please select an activity type.', 'error')
        return redirect(url_for('officer_dashboard'))

    # Get officer details
    officer = system.get_officer_by_staff_number(session['username'])
    if not officer:
        flash('Officer not found.', 'error')
        return redirect(url_for('login'))

    # Enhance details with plate number if provided
    if plate_number and activity_type == 'ticket_issued':
        if details:
            details = f"Plate: {plate_number} - {details}"
        else:
            details = f"Plate: {plate_number}"

    if not details:
        details = None

    system.log_activity(officer[0], activity_type, details)
    flash(f'{activity_type.replace("_", " ").title()} logged successfully!', 'success')

    return redirect(url_for('officer_dashboard'))

@app.route('/add_license', methods=['GET', 'POST'])
@admin_required
def add_license():
    """Add new driving license with photo and signature"""
    if request.method == 'POST':
        license_data = {
            'license_number': request.form.get('license_number', '').strip(),
            'surname': request.form.get('surname', '').strip(),
            'first_name': request.form.get('first_name', '').strip(),
            'date_of_birth': request.form.get('date_of_birth', '').strip(),
            'gender': request.form.get('gender', '').strip(),
            'id_number': request.form.get('id_number', '').strip(),
            'issued_by': request.form.get('issued_by', '').strip(),
            'driver_restrictions': request.form.get('driver_restrictions', '').strip(),
            'license_code': request.form.get('license_code', '').strip(),
            'first_issue_date': request.form.get('first_issue_date', '').strip(),
        }
        
        # Validate ID number (11 digits)
        if len(license_data['id_number']) != 11 or not license_data['id_number'].isdigit():
            flash('ID number must be exactly 11 digits.', 'error')
            return render_template('add_license.html')

        # Validate required fields
        required_fields = ['license_number', 'surname', 'first_name', 'date_of_birth',
                         'gender', 'id_number', 'issued_by', 'license_code', 'first_issue_date']

        for field in required_fields:
            if not license_data[field]:
                flash(f'Please fill in {field.replace("_", " ")}.', 'error')
                return render_template('add_license.html')
        
        # Handle photo upload
        photo_filename = None
        if 'driver_photo' in request.files:
            photo_file = request.files['driver_photo']
            if photo_file and photo_file.filename:
                from werkzeug.utils import secure_filename
                from datetime import datetime
                
                # Create unique filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                ext = os.path.splitext(secure_filename(photo_file.filename))[1]
                photo_filename = f"driver_{license_data['id_number']}_{timestamp}{ext}"
                photo_filepath = os.path.join('static', 'license_photos', photo_filename)
                
                # Create directory if it doesn't exist
                os.makedirs(os.path.dirname(photo_filepath), exist_ok=True)
                
                try:
                    photo_file.save(photo_filepath)
                except Exception as e:
                    flash(f'Error saving photo: {str(e)}', 'error')
                    return render_template('add_license.html')
        else:
            # Photo is required
            flash('Please upload or take a driver photo.', 'error')
            return render_template('add_license.html')
        
        # Handle signature
        signature_data = request.form.get('signature_data', '').strip()
        signature_filename = None
        
        if signature_data:
            import base64
            from datetime import datetime
            
            try:
                # Remove data URL prefix if present
                if 'base64,' in signature_data:
                    signature_data = signature_data.split('base64,')[1]
                
                # Decode and save signature
                signature_bytes = base64.b64decode(signature_data)
                signature_filename = f"signature_{license_data['id_number']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                signature_filepath = os.path.join('static', 'signatures', signature_filename)
                
                # Create directory if it doesn't exist
                os.makedirs(os.path.dirname(signature_filepath), exist_ok=True)
                
                with open(signature_filepath, 'wb') as f:
                    f.write(signature_bytes)
                    
            except Exception as e:
                flash(f'Error saving signature: {str(e)}', 'error')
                return render_template('add_license.html')
        else:
            # Signature is required
            flash('Please provide a digital signature.', 'error')
            return render_template('add_license.html')

        # Generate comprehensive QR code data with embedded photo and signature
        import json
        import base64
        from datetime import datetime
        
        # Create comprehensive structured license data for QR code
        from datetime import datetime, timedelta
        import hashlib
        
        # Calculate license expiry (typically 5 years from first issue)
        first_issue = datetime.strptime(license_data['first_issue_date'], '%Y-%m-%d')
        expiry_date = first_issue + timedelta(days=5*365)  # 5 years
        
        # Generate security hash for verification
        security_string = f"{license_data['license_number']}{license_data['id_number']}{license_data['first_issue_date']}"
        security_hash = hashlib.sha256(security_string.encode()).hexdigest()[:16]
        
        # Encode photo and signature as base64 for QR code with compression
        photo_base64 = None
        signature_base64 = None
        
        if photo_filename:
            try:
                from PIL import Image
                import io
                
                photo_filepath = os.path.join('static', 'license_photos', photo_filename)
                
                # Compress photo for QR code
                with Image.open(photo_filepath) as img:
                    if img.mode in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGB')
                    
                    # Resize to 80x100 for very compact QR code
                    img.thumbnail((80, 100), Image.Resampling.LANCZOS)
                    
                    # Save as JPEG with high compression
                    buffer = io.BytesIO()
                    img.save(buffer, format='JPEG', quality=30, optimize=True)
                    compressed_data = buffer.getvalue()
                    
                    photo_base64 = base64.b64encode(compressed_data).decode('utf-8')
                    print(f"Photo compressed to {len(compressed_data)} bytes (base64: {len(photo_base64)} chars)")
                    
            except Exception as e:
                print(f"Error encoding photo for QR: {e}")
        
        if signature_filename:
            try:
                from PIL import Image
                import io
                
                signature_filepath = os.path.join('static', 'signatures', signature_filename)
                
                # Compress signature for QR code
                with Image.open(signature_filepath) as img:
                    if img.mode in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGB')
                    
                    # Resize to 120x60 for compact QR code
                    img.thumbnail((120, 60), Image.Resampling.LANCZOS)
                    
                    # Save as JPEG with high compression
                    buffer = io.BytesIO()
                    img.save(buffer, format='JPEG', quality=25, optimize=True)
                    compressed_data = buffer.getvalue()
                    
                    signature_base64 = base64.b64encode(compressed_data).decode('utf-8')
                    print(f"Signature compressed to {len(compressed_data)} bytes (base64: {len(signature_base64)} chars)")
                    
            except Exception as e:
                print(f"Error encoding signature for QR: {e}")
        
        # Build QR code data structure (license info + embedded images)
        qr_license_data = {
            # License Details
            "license_number": license_data['license_number'],
            "license_code": license_data['license_code'],
            "first_issue_date": license_data['first_issue_date'],
            "expiry_date": expiry_date.strftime('%Y-%m-%d'),
            "issued_by": license_data['issued_by'],
            "restrictions": license_data.get('driver_restrictions', 'None'),
            
            # Holder Information
            "id_number": license_data['id_number'],
            "first_name": license_data['first_name'],
            "surname": license_data['surname'],
            "date_of_birth": license_data['date_of_birth'],
            "gender": license_data['gender'],
            
            # Embedded Images (Base64)
            "driver_photo_base64": photo_base64,
            "signature_base64": signature_base64,
            "photo_format": "image/jpeg",
            "signature_format": "image/jpeg"
        }
        
        # Generate barcode file
        from barcode_utils import generate_license_barcode

        barcode_folder = 'static/barcodes'
        os.makedirs(barcode_folder, exist_ok=True)

        barcode_filename = f"license_{license_data['id_number']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
        barcode_filepath = os.path.join(barcode_folder, barcode_filename)

        # Generate barcode for license data
        barcode_content, barcode_data = generate_license_barcode(license_data, barcode_filepath)
        
        if barcode_content:
            print(f"License barcode generated successfully at {barcode_filepath}")
            print(f"Barcode content: {barcode_content}")
        else:
            print("Failed to generate license barcode")

        # Save to database
        license_data['qr_code_data'] = barcode_data if barcode_data else ''
        license_data['qr_code_file'] = barcode_filename
        license_data['driver_photo'] = photo_filename
        license_data['signature_data'] = signature_filename
        
        success, message = system.add_license(license_data)
        if success:
            flash(f'Driving license added successfully with photo, signature, and barcode generated!', 'success')
        else:
            # Delete barcode if database insert failed
            if os.path.exists(barcode_filepath):
                os.remove(barcode_filepath)
            flash(message, 'error')
            return render_template('add_license.html')
        
        return redirect(url_for('admin_licenses'))

    return render_template('add_license.html')

@app.route('/view_barcode/<path:filename>')
def view_barcode(filename):
    """Serve barcode images"""
    try:
        # Clean the filename - remove any path components if included
        clean_filename = os.path.basename(filename)
        
        # Remove 'static/barcodes/' or 'barcodes/' prefix if present
        if 'static/barcodes/' in filename:
            clean_filename = filename.split('static/barcodes/')[-1]
        elif 'barcodes/' in filename:
            clean_filename = filename.split('barcodes/')[-1]
        
        # Construct the absolute path
        file_path = os.path.join(os.getcwd(), 'static', 'barcodes', clean_filename)
        
        print(f"Attempting to serve barcode:")
        print(f"  Original filename: {filename}")
        print(f"  Clean filename: {clean_filename}")
        print(f"  Full path: {file_path}")
        print(f"  File exists: {os.path.exists(file_path)}")
        
        if os.path.exists(file_path):
            return send_file(file_path, mimetype='image/png')
        
        # If not found, list available files in the directory
        barcode_dir = os.path.join(os.getcwd(), 'static', 'barcodes')
        if os.path.exists(barcode_dir):
            available_files = os.listdir(barcode_dir)
            print(f"Available files in barcodes directory: {available_files}")
        
        return f"Barcode file not found: {clean_filename}", 404
    except Exception as e:
        print(f"Error serving barcode: {str(e)}")
        import traceback
        traceback.print_exc()
        return f"Error serving barcode: {str(e)}", 500

# Keep old route for backward compatibility
@app.route('/view_qr/<path:filename>')
def view_qr(filename):
    """Serve QR code images (backward compatibility)"""
    return view_barcode(filename)

@app.route('/api/license_details/<id_number>')
@admin_required
def api_license_details(id_number):
    """API endpoint to get license details"""
    try:
        license = system.get_license_by_id(id_number)
        if license:
            license_data = {
                'id_number': license[0],
                'license_number': license[1],
                'surname': license[2],
                'first_name': license[3],
                'date_of_birth': license[4],
                'gender': license[5],
                'issued_by': license[6],
                'driver_restrictions': license[7],
                'license_code': license[8],
                'first_issue_date': license[9],
                'driver_photo': license[10] if len(license) > 10 else None,
                'signature_data': license[11] if len(license) > 11 else None
            }
            return jsonify({'success': True, 'license': license_data})
        else:
            return jsonify({'success': False, 'message': 'License not found'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/view_disc_qr/<plate_number>')
def view_disc_qr(plate_number):
    """Serve car disc QR code image"""
    return send_file(f'static/qrcodes/disc_{plate_number}.png', mimetype='image/png')

@app.route('/qr_data/<id_number>')
@admin_required
def view_qr_data(id_number):
    """View QR code data in readable format for testing"""
    try:
        license = system.get_license_by_id(id_number)
        if license and license[10]:  # license[10] is qr_code_data
            import json
            qr_data = json.loads(license[10])
            return f"""
            <html>
            <head><title>QR Code Data - License {license[1]}</title></head>
            <body style="font-family: Arial, sans-serif; margin: 40px;">
                <h2>QR Code Data for License: {license[1]}</h2>
                <h3>Holder: {license[3]} {license[2]}</h3>
                <pre style="background: #f5f5f5; padding: 20px; border-radius: 8px; overflow-x: auto;">
{json.dumps(qr_data, indent=2)}
                </pre>
                <p><a href="{url_for('admin_licenses')}">&larr; Back to Licenses</a></p>
            </body>
            </html>
            """
        else:
            return "License not found or no QR code data available."
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/regenerate_barcode/<id_number>', methods=['POST'])
@admin_required
def regenerate_barcode(id_number):
    """Regenerate barcode for existing license"""
    try:
        license = system.get_license_by_id(id_number)
        if not license:
            flash('License not found.', 'error')
            return redirect(url_for('admin_licenses'))
        
        # Create license data structure
        license_data = {
            'id_number': license[0],
            'license_number': license[1],
            'surname': license[2],
            'first_name': license[3],
            'date_of_birth': license[4],
            'gender': license[5],
            'issued_by': license[6],
            'driver_restrictions': license[7] or '',
            'license_code': license[8],
            'first_issue_date': license[9]
        }
        
        # Generate comprehensive QR code data
        import json
        from datetime import datetime
        
        qr_license_data = {
            "type": "DRIVING_LICENSE",
            "country": "NA",  # Namibia
            "authority": "City Police Windhoek",
            "license_number": license_data['license_number'],
            "id_number": license_data['id_number'],
            "holder": {
                "first_name": license_data['first_name'],
                "surname": license_data['surname'],
                "full_name": f"{license_data['first_name']} {license_data['surname']}",
                "date_of_birth": license_data['date_of_birth'],
                "gender": license_data['gender']
            },
            "license_details": {
                "code": license_data['license_code'],
                "first_issue_date": license_data['first_issue_date'],
                "issued_by": license_data['issued_by'],
                "restrictions": license_data.get('driver_restrictions', 'None')
            },
            "verification": {
                "issued_date": datetime.now().strftime('%Y-%m-%d'),
                "issued_time": datetime.now().strftime('%H:%M:%S'),
                "qr_version": "2.0"
            }
        }
        
        # Generate barcode file
        from barcode_utils import generate_license_barcode
        
        barcode_folder = 'static/barcodes'
        os.makedirs(barcode_folder, exist_ok=True)
        
        barcode_filename = f"license_{license_data['id_number']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
        barcode_filepath = os.path.join(barcode_folder, barcode_filename)
        
        # Delete old barcode file if it exists
        old_barcode = license[10] if len(license) > 10 and license[10] else None
        if old_barcode:
            old_path = os.path.join('static', 'barcodes', old_barcode)
            if os.path.exists(old_path):
                try:
                    os.remove(old_path)
                except Exception as e:
                    print(f"Could not delete old barcode: {e}")
        
        # Generate barcode for license data
        barcode_content, barcode_data = generate_license_barcode(license_data, barcode_filepath)
        
        if barcode_content:
            # Verify the file was created
            if not os.path.exists(barcode_filepath):
                flash(f'Failed to create barcode file at {barcode_filepath}', 'error')
                return redirect(url_for('admin_licenses'))
            
            # Update database with new barcode (store only filename, not path)
            conn = sqlite3.connect(system.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE driving_licenses 
                SET qr_code_data = ?, qr_code_file = ?
                WHERE id_number = ?
            """, (barcode_data, barcode_filename, id_number))
            
            conn.commit()
            conn.close()
            
            flash(f'Barcode regenerated successfully for license {license[1]}!', 'success')
        else:
            flash(f'Failed to regenerate barcode for license {license[1]}.', 'error')
        
    except Exception as e:
        flash(f'Error regenerating QR code: {str(e)}', 'error')
    
    return redirect(url_for('admin_licenses'))

@app.route('/regenerate_qr/<license_number>', methods=['POST'])
@admin_required
def regenerate_qr(license_number):
    """Regenerate QR code for existing license by license number (JSON response)"""
    try:
        # Get license by license number
        conn = sqlite3.connect(system.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM driving_licenses WHERE license_number = ?", (license_number,))
        license = cursor.fetchone()
        conn.close()
        
        if not license:
            return jsonify({'success': False, 'message': 'License not found'}), 404
        
        # Create license data structure
        license_data = {
            'id_number': license[0],
            'license_number': license[1],
            'surname': license[2],
            'first_name': license[3],
            'date_of_birth': license[4],
            'gender': license[5],
            'issued_by': license[6],
            'driver_restrictions': license[7] or '',
            'license_code': license[8],
            'first_issue_date': license[9]
        }
        
        # Generate barcode file
        from barcode_utils import generate_license_barcode
        from datetime import datetime
        
        barcode_folder = 'static/barcodes'
        os.makedirs(barcode_folder, exist_ok=True)
        
        barcode_filename = f"license_{license_data['id_number']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
        barcode_filepath = os.path.join(barcode_folder, barcode_filename)
        
        # Generate barcode for license data
        barcode_content, barcode_data = generate_license_barcode(license_data, barcode_filepath)
        
        if barcode_content:
            # Update database with new barcode
            conn = sqlite3.connect(system.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE driving_licenses 
                SET qr_code_data = ?, qr_code_file = ?
                WHERE license_number = ?
            """, (barcode_data, barcode_filename, license_number))
            
            conn.commit()
            conn.close()
            
            return jsonify({
                'success': True, 
                'message': 'QR code regenerated successfully',
                'qr_file': barcode_filename
            })
        else:
            return jsonify({'success': False, 'message': 'Failed to generate QR code'}), 500
        
    except Exception as e:
        print(f'Error regenerating QR code: {str(e)}')
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/edit_license/<id_number>', methods=['GET', 'POST'])
@admin_required
def edit_license(id_number):
    """Edit driving license"""
    license = system.get_license_by_id(id_number)
    
    if request.method == 'POST':
        # Update license logic here
        flash('License editing functionality coming soon!', 'info')
        return redirect(url_for('admin_licenses'))

    return render_template('add_license.html', license=license)

@app.route('/delete_license/<id_number>', methods=['POST'])
@admin_required
def delete_license(id_number):
    """Delete driving license"""
    # Delete QR code file
    qr_filepath = f'static/qrcodes/license_{id_number}.png'
    if os.path.exists(qr_filepath):
        os.remove(qr_filepath)
    
    success, message = system.delete_license(id_number)
    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')
    
    return redirect(url_for('admin_licenses'))

@app.route('/add_vehicle', methods=['GET', 'POST'])
@admin_required
def add_vehicle():
    """Add new vehicle with comprehensive information"""
    if request.method == 'POST':
        vehicle_data = {
            # Basic Vehicle Information
            'plate_number': request.form.get('plate_number', '').strip(),
            'registration_number': request.form.get('registration_number', '').strip(),
            'vin': request.form.get('vin', '').strip(),
            'make': request.form.get('make', '').strip(),
            'model': request.form.get('model', '').strip(),
            'series_name': request.form.get('series_name', '').strip(),
            'vehicle_category': request.form.get('vehicle_category', '').strip(),
            'driven_type': request.form.get('driven_type', '').strip(),
            'color': request.form.get('color', '').strip(),
            'vehicle_description': request.form.get('vehicle_description', '').strip(),
            'vehicle_status': request.form.get('vehicle_status', '').strip(),
            'registering_authority': request.form.get('registering_authority', '').strip(),
            
            # Previous Plates (for used vehicles)
            'previous_plate_1': request.form.get('previous_plate_1', '').strip(),
            'previous_plate_2': request.form.get('previous_plate_2', '').strip(),
            'previous_plate_3': request.form.get('previous_plate_3', '').strip(),
            
            # Holder Information
            'holder_id_type': request.form.get('holder_id_type', '').strip(),
            'holder_id_number': request.form.get('holder_id_number', '').strip(),
            'holder_country': request.form.get('holder_country', '').strip(),
            'holder_surname_initials': request.form.get('holder_surname_initials', '').strip(),
            'holder_address': request.form.get('holder_address', '').strip(),
            'holder_contact': request.form.get('holder_contact', '').strip(),
            'holder_email': request.form.get('holder_email', '').strip(),
            
            # Owner Information
            'owner_id_type': request.form.get('owner_id_type', '').strip(),
            'owner_id_number': request.form.get('owner_id_number', '').strip(),
            'owner_country': request.form.get('owner_country', '').strip(),
            'owner_surname_initials': request.form.get('owner_surname_initials', '').strip(),
            'owner_issue_number': request.form.get('owner_issue_number', '').strip(),
            'owner_date_of_issue': request.form.get('owner_date_of_issue', '').strip(),
            'owner_registering_authority': request.form.get('owner_registering_authority', '').strip()
        }

        # Handle owner signature (base64 from canvas)
        owner_signature_base64 = request.form.get('owner_signature', '').strip()
        if owner_signature_base64 and owner_signature_base64.startswith('data:image'):
            import base64
            import re
            
            # Extract base64 data
            signature_data = re.sub('^data:image/.+;base64,', '', owner_signature_base64)
            signature_bytes = base64.b64decode(signature_data)
            
            # Save signature file
            signature_filename = f"vehicle_owner_sig_{vehicle_data['plate_number']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            signature_filepath = os.path.join('static', 'signatures', signature_filename)
            os.makedirs('static/signatures', exist_ok=True)
            
            with open(signature_filepath, 'wb') as f:
                f.write(signature_bytes)
            
            vehicle_data['owner_signature'] = signature_filename
        else:
            vehicle_data['owner_signature'] = None

        # Validate plate number (maximum 7 characters)
        if len(vehicle_data['plate_number']) > 7:
            flash('Plate number must be maximum 7 characters.', 'error')
            return render_template('add_vehicle.html', form_data=request.form)
        
        if len(vehicle_data['plate_number']) < 1:
            flash('Plate number is required.', 'error')
            return render_template('add_vehicle.html', form_data=request.form)
        
        # Validate VIN (17 characters)
        if len(vehicle_data['vin']) != 17:
            flash('VIN must be exactly 17 characters.', 'error')
            return render_template('add_vehicle.html', form_data=request.form)
        
        # Validate VIN format (no I, O, Q)
        if any(char in vehicle_data['vin'].upper() for char in ['I', 'O', 'Q']):
            flash('VIN cannot contain the letters I, O, or Q.', 'error')
            return render_template('add_vehicle.html', form_data=request.form)

        # Validate required fields
        required_fields = ['plate_number', 'vin', 'make', 'model', 'vehicle_category', 
                          'driven_type', 'color', 'vehicle_status', 'registering_authority',
                          'holder_id_type', 'holder_id_number', 'holder_country', 
                          'holder_surname_initials', 'holder_address', 'holder_contact',
                          'owner_id_type', 'owner_id_number', 'owner_country', 
                          'owner_surname_initials']

        for field in required_fields:
            if not vehicle_data[field]:
                flash(f'Please fill in {field.replace("_", " ")}.', 'error')
                return render_template('add_vehicle.html', form_data=request.form)

        # Generate QR code with Vehicle and Owner information only
        import json
        import qrcode
        
        qr_vehicle_data = {
            # Vehicle Information
            "plate_number": vehicle_data['plate_number'],
            "vin": vehicle_data['vin'],
            "make": vehicle_data['make'],
            "model": vehicle_data['model'],
            "series_name": vehicle_data.get('series_name', ''),
            "vehicle_category": vehicle_data.get('vehicle_category', ''),
            "color": vehicle_data['color'],
            "vehicle_status": vehicle_data.get('vehicle_status', ''),
            "registering_authority": vehicle_data.get('registering_authority', ''),
            
            # Owner Information
            "owner_id_type": vehicle_data.get('owner_id_type', ''),
            "owner_id_number": vehicle_data.get('owner_id_number', ''),
            "owner_country": vehicle_data.get('owner_country', ''),
            "owner_surname_initials": vehicle_data.get('owner_surname_initials', ''),
            "owner_registering_authority": vehicle_data.get('owner_registering_authority', '')
        }
        
        # Generate barcode file
        from barcode_utils import generate_vehicle_barcode
        
        barcode_folder = 'static/barcodes'
        os.makedirs(barcode_folder, exist_ok=True)
        barcode_filename = f"vehicle_{vehicle_data['plate_number']}_{datetime.now().strftime('%Y%m%d')}.png"
        barcode_filepath = os.path.join(barcode_folder, barcode_filename)
        
        # Generate barcode for vehicle data
        barcode_content, barcode_data = generate_vehicle_barcode(vehicle_data, barcode_filepath)
        
        if barcode_content:
            print(f"Vehicle barcode generated successfully at {barcode_filepath}")
            print(f"Barcode content: {barcode_content}")
        else:
            print("Failed to generate vehicle barcode")
        
        # Add barcode data to vehicle data
        vehicle_data['qr_code_data'] = barcode_data if barcode_data else ''
        vehicle_data['qr_code_file'] = barcode_filename

        # Add vehicle
        success, message = system.add_vehicle(vehicle_data)

        if success:
            flash(message, 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash(message, 'error')
            return render_template('add_vehicle.html', form_data=request.form)

    return render_template('add_vehicle.html')

# Car Disc Routes
@app.route('/add_car_disc', methods=['GET', 'POST'])
@admin_required
def add_car_disc():
    """Add new car disc"""
    if request.method == 'POST':
        # Auto-set date_issued to today's date
        from datetime import datetime
        today_date = datetime.now().strftime('%Y-%m-%d')
        
        disc_data = {
            'plate_number': request.form.get('plate_number', '').strip().upper(),
            'vehicle_register_number': request.form.get('vehicle_register_number', '').strip().upper(),
            'vehicle_vin': request.form.get('vehicle_vin', '').strip().upper(),
            'vehicle_make': request.form.get('vehicle_make', '').strip(),
            'series_name': request.form.get('series_name', '').strip(),
            'vehicle_category': request.form.get('vehicle_category', '').strip(),
            'driven_type': request.form.get('driven_type', '').strip(),
            'vehicle_color': request.form.get('vehicle_color', '').strip(),
            'vehicle_description': request.form.get('vehicle_description', '').strip(),
            'engine_number': request.form.get('engine_number', '').strip(),
            'tare_weight': request.form.get('tare_weight', '').strip(),
            'roadworthy_test_date': request.form.get('roadworthy_test_date', '').strip(),
            'national_vehicle_classification': request.form.get('national_vehicle_classification', '').strip(),
            'control_number': request.form.get('control_number', '').strip().upper(),
            'register_authority': request.form.get('register_authority', '').strip(),
            'date_of_expiry': request.form.get('date_of_expiry', '').strip(),
            'fees': request.form.get('fees', '').strip(),
            'gvm': request.form.get('gvm', '').strip(),
            'persons': request.form.get('persons', '').strip(),
            'seated': request.form.get('seated', '').strip(),
            'standing': request.form.get('standing', '').strip(),
            'date_of_test': request.form.get('date_of_test', '').strip(),
            'owner_name': request.form.get('owner_name', '').strip(),
            'owner_id_type': request.form.get('owner_id_type', '').strip(),
            'owner_id_number': request.form.get('owner_id_number', '').strip(),
            'owner_country_issued': request.form.get('owner_country_issued', '').strip(),
            'owner_address': request.form.get('owner_address', '').strip(),
            'owner_phone': request.form.get('owner_phone', '').strip(),
            'owner_signature': request.form.get('owner_signature', '').strip(),
            'date_issued': today_date  # Automatically set to today's date
        }

        # Validate required fields
        required_fields = ['plate_number', 'vehicle_register_number', 'vehicle_vin', 'vehicle_make', 
                          'vehicle_category', 'driven_type', 'vehicle_color', 'vehicle_description',
                          'register_authority', 'date_of_expiry', 'owner_name', 'owner_id_type',
                          'owner_id_number', 'owner_country_issued', 'owner_address', 'owner_signature']
        
        for field in required_fields:
            if not disc_data[field]:
                flash(f'Please fill in {field.replace("_", " ")}.', 'error')
                return render_template('add_car_disc.html')

        # Add car disc
        success, message = system.add_car_disc(disc_data)

        if success:
            flash(message, 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash(message, 'error')

    return render_template('add_car_disc.html')

@app.route('/delete_car_disc/<int:disc_id>', methods=['POST'])
@admin_required
def delete_car_disc(disc_id):
    """Delete a car disc"""
    success, message = system.delete_car_disc(disc_id)

    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')

    return redirect(url_for('admin_discs'))

@app.route('/update_disc_status/<int:disc_id>/<status>', methods=['POST'])
@admin_required
def update_disc_status(disc_id, status):
    """Update car disc status"""
    success, message = system.update_disc_status(disc_id, status)

    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')

    return redirect(url_for('admin_dashboard'))

@app.route('/api/disc_details/<int:disc_id>')
@admin_required
def get_disc_details(disc_id):
    """Get car disc details by ID - returns all comprehensive fields"""
    try:
        conn = sqlite3.connect(system.db_name)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, plate_number, owner_name, owner_id_number, owner_address, owner_phone,
                   vehicle_make, vehicle_color, engine_number, date_issued, date_expires,
                   vehicle_register_number, vehicle_vin, series_name, vehicle_category, driven_type,
                   vehicle_description, tare_weight, roadworthy_test_date, national_vehicle_classification,
                   control_number, register_authority, date_of_expiry, fees, gvm, persons, seated, standing,
                   date_of_test, owner_id_type, owner_country_issued, owner_signature, qr_code_data
            FROM car_discs WHERE id = ?
        """, (disc_id,))
        
        disc = cursor.fetchone()
        conn.close()
        
        if not disc:
            return jsonify({'error': 'Car disc not found'}), 404
        
        return jsonify({
            'id': disc[0],
            'plate_number': disc[1],
            'owner_name': disc[2],
            'owner_id_number': disc[3],
            'owner_address': disc[4],
            'owner_phone': disc[5],
            'vehicle_make': disc[6],
            'vehicle_color': disc[7],
            'engine_number': disc[8],
            'date_issued': disc[9],
            'date_expires': disc[10],
            'vehicle_register_number': disc[11],
            'vehicle_vin': disc[12],
            'series_name': disc[13],
            'vehicle_category': disc[14],
            'driven_type': disc[15],
            'vehicle_description': disc[16],
            'tare_weight': disc[17],
            'roadworthy_test_date': disc[18],
            'national_vehicle_classification': disc[19],
            'control_number': disc[20],
            'register_authority': disc[21],
            'date_of_expiry': disc[22],
            'fees': disc[23],
            'gvm': disc[24],
            'persons': disc[25],
            'seated': disc[26],
            'standing': disc[27],
            'date_of_test': disc[28],
            'owner_id_type': disc[29],
            'owner_country_issued': disc[30],
            'owner_signature': disc[31],
            'qr_code_data': disc[32]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/search_car_disc', methods=['POST'])
@login_required
def search_car_disc():
    """Search for car disc by plate number"""
    try:
        data = request.get_json()
        plate_number = data.get('plate_number', '').strip().upper()
        
        if not plate_number:
            return jsonify({'success': False, 'message': 'Plate number is required'})
        
        # Get car disc from database
        disc_data = system.get_car_disc_by_plate(plate_number)
        
        if disc_data:
            # Convert tuple to dictionary for JSON response
            disc_dict = {
                'id': disc_data[0],
                'plate_number': disc_data[1],
                'owner_name': disc_data[2],
                'owner_id_number': disc_data[3],
                'owner_address': disc_data[4],
                'owner_phone': disc_data[5],
                'vehicle_make': disc_data[6],
                'vehicle_color': disc_data[7],
                'engine_number': disc_data[8],
                'date_issued': disc_data[9],
                'date_expires': disc_data[10],
                'status': disc_data[11],
                'vehicle_register_number': disc_data[12] if len(disc_data) > 12 else None,
                'vehicle_vin': disc_data[13] if len(disc_data) > 13 else None,
                'owner_id_type': disc_data[14] if len(disc_data) > 14 else None,
                'owner_country_issued': disc_data[15] if len(disc_data) > 15 else None,
                'date_of_expiry': disc_data[10]
            }
            
            # Get ticket information for this vehicle
            ticket_count = system.get_vehicle_ticket_count(plate_number)
            tickets = system.get_vehicle_tickets(plate_number)
            
            # Format tickets for frontend
            ticket_list = []
            for ticket in tickets[:5]:  # Show last 5 tickets
                ticket_list.append({
                    'ticket_number': ticket[0],
                    'violation_type': ticket[1],
                    'fine_amount': ticket[2],
                    'issue_date': ticket[3],
                    'status': ticket[4],
                    'officer_name': ticket[5],
                    'driver_name': ticket[6],
                    'driver_id': ticket[7]
                })
            
            # Store in session for vehicle_info page
            session['vehicle_info'] = disc_dict
            session['vehicle_ticket_count'] = ticket_count
            session['vehicle_tickets'] = ticket_list
            
            # Redirect to vehicle_info page
            return jsonify({'success': True, 'redirect': '/vehicle_info'})
        else:
            return jsonify({'success': False, 'message': 'Car disc not found'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/search_license_qr', methods=['POST'])
@officer_required
def search_license_qr():
    """Search for driving license by QR code data"""
    try:
        data = request.get_json()
        qr_data = data.get('qr_data', '').strip()
        
        if not qr_data:
            return jsonify({'success': False, 'message': 'QR code data is required'})
        
        # Parse QR code data to extract license information
        license_info = parse_license_qr_data(qr_data)
        
        if not license_info:
            return jsonify({'success': False, 'message': 'Invalid QR code format'})
        
        # Search for license in database by ID number or license number
        license_data = None
        if license_info.get('id_number'):
            license_data = system.get_license_by_id(license_info['id_number'])
        elif license_info.get('license_number'):
            license_data = system.get_license_by_license_number(license_info['license_number'])
        
        if license_data:
            # Convert tuple to dictionary for JSON response
            license_dict = {
                'id_number': license_data[0],
                'license_number': license_data[1],
                'surname': license_data[2],
                'first_name': license_data[3],
                'date_of_birth': license_data[4],
                'gender': license_data[5],
                'issued_by': license_data[6],
                'driver_restrictions': license_data[7],
                'license_code': license_data[8],
                'first_issue_date': license_data[9],
                'driver_photo': license_data[10] if len(license_data) > 10 else None,
                'signature_data': license_data[11] if len(license_data) > 11 else None
            }
            
            # Get ticket count, tickets, and warrants
            ticket_count = system.get_driver_ticket_count(license_dict['id_number'])
            tickets = system.get_driver_tickets(license_dict['id_number'])
            warrants = system.get_driver_warrants(license_dict['id_number'])
            
            # Log the license scan activity
            officer = system.get_officer_by_staff_number(session['username'])
            if officer:
                system.log_activity(officer[0], 'license_scan', f"License: {license_dict['license_number']} - {license_dict['first_name']} {license_dict['surname']}")
            
            # Store data in session for license_info page
            session['license_info'] = license_dict
            session['ticket_count'] = ticket_count
            session['tickets'] = tickets
            session['warrants'] = warrants
            
            return jsonify({'success': True, 'redirect': '/license_info'})
        else:
            # Even if not in database, store parsed QR data and redirect
            session['license_scan_result'] = license_info
            session['license_scan_result']['verified'] = False
            session['license_scan_result']['message'] = 'License data from QR code (not verified in database)'
            
            return jsonify({'success': True, 'redirect': '/license_result'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Search error: {str(e)}'})

@app.route('/search_vehicle_qr', methods=['POST'])
@officer_required
def search_vehicle_qr():
    """Search for vehicle by QR code data"""
    try:
        qr_data = request.json.get('qr_data', '')
        
        if not qr_data:
            return jsonify({'success': False, 'message': 'No QR data provided'})
        
        # Parse the QR data
        vehicle_info = parse_vehicle_qr_data(qr_data)
        
        if not vehicle_info:
            return jsonify({'success': False, 'message': 'Invalid vehicle QR code format'})
        
        # Try to find the vehicle in the database for verification
        plate_number = vehicle_info.get('plate_number', '')
        
        if plate_number:
            conn = sqlite3.connect(system.db_name)
            cursor = conn.cursor()
            
            # Get car disc data
            cursor.execute("""
                SELECT plate_number, owner_name, owner_id_number, owner_address, owner_phone,
                       vehicle_make, vehicle_color, engine_number, date_issued, date_expires, status
                FROM car_discs 
                WHERE plate_number = ?
            """, (plate_number.upper(),))
            
            db_disc = cursor.fetchone()
            
            # Get additional vehicle data if exists
            cursor.execute("""
                SELECT vin, series_name, vehicle_category, driven_type, vehicle_description,
                       vehicle_status, registering_authority, holder_id_number, holder_address,
                       holder_contact, holder_email
                FROM vehicles 
                WHERE plate_number = ?
            """, (plate_number.upper(),))
            
            db_vehicle = cursor.fetchone()
            conn.close()
            
            if db_disc:
                # Vehicle found in database - return verified data
                vehicle_data = {
                    'plate_number': db_disc[0],
                    'owner_name': db_disc[1],
                    'owner_id_number': db_disc[2],
                    'owner_address': db_disc[3],
                    'owner_phone': db_disc[4],
                    'make': db_disc[5],
                    'vehicle_make': db_disc[5],  # Alias for compatibility
                    'color': db_disc[6],
                    'vehicle_color': db_disc[6],  # Alias for compatibility
                    'engine_number': db_disc[7],
                    'date_issued': db_disc[8],
                    'date_expires': db_disc[9],
                    'registration_status': db_disc[10]
                }
                
                # Add additional vehicle data if available
                if db_vehicle:
                    vehicle_data.update({
                        'vin': db_vehicle[0],
                        'series_name': db_vehicle[1],
                        'category': db_vehicle[2],
                        'driven_type': db_vehicle[3],
                        'description': db_vehicle[4],
                        'status': db_vehicle[5],
                        'registering_authority': db_vehicle[6],
                        'holder_id_number': db_vehicle[7],
                        'holder_address': db_vehicle[8],
                        'holder_contact': db_vehicle[9],
                        'holder_email': db_vehicle[10]
                    })
                
                # Merge QR data with DB data
                vehicle_data.update(vehicle_info)
                
                # Get ticket information for this vehicle
                ticket_count = system.get_vehicle_ticket_count(plate_number)
                tickets = system.get_vehicle_tickets(plate_number)
                
                # Format tickets for frontend
                ticket_list = []
                for ticket in tickets[:5]:  # Show last 5 tickets
                    ticket_list.append({
                        'ticket_number': ticket[0],
                        'violation_type': ticket[1],
                        'fine_amount': ticket[2],
                        'issue_date': ticket[3],
                        'status': ticket[4],
                        'officer_name': ticket[5],
                        'driver_name': ticket[6],
                        'driver_id': ticket[7]
                    })
                
                # Log the vehicle scan activity
                officer = system.get_officer_by_staff_number(session['username'])
                if officer:
                    system.log_activity(officer[0], 'vehicle_scan', f"Vehicle: {plate_number} - {vehicle_data.get('owner_name', 'N/A')}")
                
                # Store verified vehicle data in session
                session['vehicle_info'] = vehicle_data
                session['vehicle_ticket_count'] = ticket_count
                session['vehicle_tickets'] = ticket_list
                
                # Redirect to vehicle_info page
                return jsonify({'success': True, 'redirect': '/vehicle_info'})
            
            # Vehicle not found in database but QR data is valid
            session['vehicle_scan_result'] = vehicle_info
            session['vehicle_scan_result']['verified'] = False
            session['vehicle_scan_result']['message'] = 'Vehicle data from QR code (not verified in database)'
            
            return jsonify({'success': True, 'redirect': '/vehicle_result'})
        else:
            # Even if not in database, store parsed QR data and redirect
            session['vehicle_scan_result'] = vehicle_info
            session['vehicle_scan_result']['verified'] = False
            session['vehicle_scan_result']['message'] = 'Vehicle data from QR code (not verified in database)'
            
            return jsonify({'success': True, 'redirect': '/vehicle_result'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Vehicle search error: {str(e)}'})

def parse_vehicle_qr_data(qr_data):
    """Parse vehicle registration QR code data - supports both old pipe-separated and new JSON formats"""
    try:
        # Try to parse as JSON first (new comprehensive format)
        try:
            import json
            qr_json = json.loads(qr_data)
            
            # Extract data from comprehensive JSON structure
            if qr_json.get('document_type') == 'VEHICLE_REGISTRATION':
                parsed_info = {}
                
                # Extract vehicle information
                if 'vehicle' in qr_json:
                    vehicle_info = qr_json['vehicle']
                    parsed_info['plate_number'] = vehicle_info.get('plate_number', '')
                    parsed_info['registration_number'] = vehicle_info.get('registration_number', '')
                    parsed_info['vin'] = vehicle_info.get('vin', '')
                    parsed_info['make'] = vehicle_info.get('make', '')
                    parsed_info['model'] = vehicle_info.get('model', '')
                    parsed_info['series_name'] = vehicle_info.get('series_name', '')
                    parsed_info['year'] = vehicle_info.get('year', '')
                    parsed_info['color'] = vehicle_info.get('color', '')
                    parsed_info['category'] = vehicle_info.get('category', '')
                    parsed_info['driven_type'] = vehicle_info.get('driven_type', '')
                    parsed_info['description'] = vehicle_info.get('description', '')
                    parsed_info['status'] = vehicle_info.get('status', '')
                    parsed_info['engine_number'] = vehicle_info.get('engine_number', '')
                    parsed_info['chassis_number'] = vehicle_info.get('chassis_number', '')
                    parsed_info['registering_authority'] = vehicle_info.get('registering_authority', '')
                
                # Extract registration information
                if 'registration' in qr_json:
                    reg_info = qr_json['registration']
                    parsed_info['disc_number'] = reg_info.get('disc_number', '')
                    parsed_info['date_issued'] = reg_info.get('date_issued', '')
                    parsed_info['date_expires'] = reg_info.get('date_expires', '')
                    parsed_info['registration_status'] = reg_info.get('status', '')
                    parsed_info['renewal_required'] = reg_info.get('renewal_required', False)
                    parsed_info['days_until_expiry'] = reg_info.get('days_until_expiry', 0)
                
                # Extract owner information
                if 'owner' in qr_json:
                    owner_info = qr_json['owner']
                    parsed_info['owner_name'] = owner_info.get('name', '')
                    parsed_info['owner_id_number'] = owner_info.get('id_number', '')
                    parsed_info['owner_id_type'] = owner_info.get('id_type', '')
                    parsed_info['owner_country'] = owner_info.get('country', '')
                    parsed_info['owner_address'] = owner_info.get('address', '')
                    parsed_info['owner_phone'] = owner_info.get('phone', '')
                    parsed_info['owner_email'] = owner_info.get('email', '')
                
                # Extract holder information (if different from owner)
                if 'holder' in qr_json:
                    holder_info = qr_json['holder']
                    parsed_info['holder_id_type'] = holder_info.get('id_type', '')
                    parsed_info['holder_id_number'] = holder_info.get('id_number', '')
                    parsed_info['holder_country'] = holder_info.get('country', '')
                    parsed_info['holder_surname_initials'] = holder_info.get('surname_initials', '')
                    parsed_info['holder_address'] = holder_info.get('address', '')
                    parsed_info['holder_contact'] = holder_info.get('contact', '')
                    parsed_info['holder_email'] = holder_info.get('email', '')
                
                # Extract security information
                if 'security' in qr_json:
                    security_info = qr_json['security']
                    parsed_info['security_hash'] = security_info.get('hash', '')
                    parsed_info['digital_signature'] = security_info.get('digital_signature', '')
                    parsed_info['verification_url'] = security_info.get('verification_url', '')
                
                # Extract validation information
                if 'validation' in qr_json:
                    validation_info = qr_json['validation']
                    parsed_info['is_valid'] = validation_info.get('is_valid', True)
                    parsed_info['validation_date'] = validation_info.get('validation_date', '')
                    parsed_info['expires_on'] = validation_info.get('expires_on', '')
                
                # Extract metadata
                if 'metadata' in qr_json:
                    metadata_info = qr_json['metadata']
                    parsed_info['created_by'] = metadata_info.get('created_by', '')
                    parsed_info['database_record'] = metadata_info.get('database_record', False)
                    parsed_info['comprehensive_data'] = metadata_info.get('comprehensive_data', False)
                    parsed_info['previous_plates'] = metadata_info.get('previous_plates', [])
                
                # Add document information
                parsed_info['document_type'] = qr_json.get('document_type', '')
                parsed_info['document_version'] = qr_json.get('document_version', '')
                parsed_info['country_code'] = qr_json.get('country_code', '')
                parsed_info['issuing_authority'] = qr_json.get('issuing_authority', '')
                
                return parsed_info if parsed_info else None
                
        except (json.JSONDecodeError, KeyError):
            # Fall back to old pipe-separated format
            pass
        
        # Parse old pipe-separated format
        if '|' in qr_data and 'Plate:' in qr_data:
            parts = qr_data.split('|')
            parsed_info = {}
            
            for part in parts:
                if ':' in part:
                    key, value = part.split(':', 1)
                    if key == 'Plate':
                        parsed_info['plate_number'] = value
                    elif key == 'Owner':
                        parsed_info['owner_name'] = value
                    elif key == 'Owner_ID':
                        parsed_info['owner_id_number'] = value
                    elif key == 'Make':
                        parsed_info['make'] = value
                    elif key == 'Model':
                        parsed_info['model'] = value
                    elif key == 'Color':
                        parsed_info['color'] = value
                    elif key == 'Year':
                        parsed_info['year'] = value
                    elif key == 'Engine':
                        parsed_info['engine_number'] = value
                    elif key == 'Phone':
                        parsed_info['owner_phone'] = value
                    elif key == 'Address':
                        parsed_info['owner_address'] = value
                    elif key == 'Issued':
                        parsed_info['date_issued'] = value
                    elif key == 'Expires':
                        parsed_info['date_expires'] = value
                    elif key == 'Status':
                        parsed_info['registration_status'] = value
            
            return parsed_info if parsed_info else None
            
    except Exception as e:
        print(f"Error parsing vehicle QR data: {e}")
        return None

def parse_license_qr_data(qr_data):
    """Parse driving license QR code data - supports both old pipe-separated and new JSON formats"""
    try:
        # Try to parse as JSON first
        try:
            import json
            qr_json = json.loads(qr_data)
            
            # Simple format (v4.0) - flat structure
            if 'license_number' in qr_json and 'id_number' in qr_json:
                return qr_json
            
            # Legacy format - nested structure
            if qr_json.get('document_type') == 'DRIVING_LICENSE':
                parsed_info = {}
                
                # Extract license information
                if 'license' in qr_json:
                    license_info = qr_json['license']
                    parsed_info['license_number'] = license_info.get('number', '')
                    parsed_info['license_code'] = license_info.get('code', '')
                    parsed_info['first_issue_date'] = license_info.get('first_issue_date', '')
                    parsed_info['issued_by'] = license_info.get('issued_by', '')
                    parsed_info['driver_restrictions'] = license_info.get('restrictions', '')
                    parsed_info['expiry_date'] = license_info.get('expiry_date', '')
                    parsed_info['status'] = license_info.get('status', '')
                
                # Extract holder information
                if 'holder' in qr_json:
                    holder_info = qr_json['holder']
                    parsed_info['id_number'] = holder_info.get('id_number', '')
                    parsed_info['first_name'] = holder_info.get('first_name', '')
                    parsed_info['surname'] = holder_info.get('surname', '')
                    parsed_info['full_name'] = holder_info.get('full_name', '')
                    parsed_info['date_of_birth'] = holder_info.get('date_of_birth', '')
                    parsed_info['gender'] = holder_info.get('gender', '')
                
                # Extract security information
                if 'security' in qr_json:
                    security_info = qr_json['security']
                    parsed_info['security_hash'] = security_info.get('hash', '')
                    parsed_info['digital_signature'] = security_info.get('digital_signature', '')
                    parsed_info['verification_url'] = security_info.get('verification_url', '')
                
                # Extract validation information
                if 'validation' in qr_json:
                    validation_info = qr_json['validation']
                    parsed_info['is_valid'] = validation_info.get('is_valid', True)
                    parsed_info['days_until_expiry'] = validation_info.get('days_until_expiry', 0)
                    parsed_info['renewal_required'] = validation_info.get('renewal_required', False)
                
                # Extract metadata
                if 'metadata' in qr_json:
                    metadata_info = qr_json['metadata']
                    parsed_info['photo_available'] = metadata_info.get('photo_available', False)
                    parsed_info['signature_available'] = metadata_info.get('signature_available', False)
                    parsed_info['created_by'] = metadata_info.get('created_by', '')
                
                # Extract embedded media data
                if 'embedded_data' in qr_json:
                    embedded_info = qr_json['embedded_data']
                    parsed_info['driver_photo_base64'] = embedded_info.get('driver_photo', '')
                    parsed_info['signature_base64'] = embedded_info.get('signature', '')
                    parsed_info['photo_format'] = embedded_info.get('photo_format', 'image/png')
                    parsed_info['signature_format'] = embedded_info.get('signature_format', 'image/png')
                    parsed_info['encoding'] = embedded_info.get('encoding', 'base64')
                
                # Add document information
                parsed_info['document_type'] = qr_json.get('document_type', '')
                parsed_info['document_version'] = qr_json.get('document_version', '')
                parsed_info['country_code'] = qr_json.get('country_code', '')
                parsed_info['issuing_authority'] = qr_json.get('issuing_authority', '')
                
                return parsed_info if parsed_info else None
                
        except (json.JSONDecodeError, KeyError):
            # Fall back to old pipe-separated format
            pass
        
        # Legacy pipe-separated format parsing
        parts = qr_data.split('|')
        license_info = {}

        for part in parts:
            if ':' in part:
                key, value = part.split(':', 1)
                license_info[key.lower().strip()] = value.strip()

        # Map common QR code fields to database fields
        parsed_info = {}
        
        if 'license' in license_info:
            parsed_info['license_number'] = license_info['license']
        if 'name' in license_info:
            # Split name into first and last
            name_parts = license_info['name'].split(' ', 1)
            parsed_info['first_name'] = name_parts[0] if len(name_parts) > 0 else ''
            parsed_info['surname'] = name_parts[1] if len(name_parts) > 1 else ''
        if 'id' in license_info:
            parsed_info['id_number'] = license_info['id']
        if 'code' in license_info:
            parsed_info['license_code'] = license_info['code']
        if 'dob' in license_info:
            parsed_info['date_of_birth'] = license_info['dob']
        if 'gender' in license_info:
            parsed_info['gender'] = license_info['gender']
        if 'issuedby' in license_info:
            parsed_info['issued_by'] = license_info['issuedby']
        if 'restrictions' in license_info:
            parsed_info['driver_restrictions'] = license_info['restrictions']

        return parsed_info if parsed_info else None
        
    except Exception as e:
        print(f"Error parsing license QR data: {e}")
        return None

# Barcode Scanner Routes
@app.route('/search_license_barcode', methods=['POST'])
@officer_required
def search_license_barcode():
    """Search for driving license by barcode data"""
    try:
        data = request.get_json()
        barcode_data = data.get('barcode_data', '').strip()
        
        if not barcode_data:
            return jsonify({'success': False, 'message': 'No barcode data provided'})
        
        # Parse barcode data - expect format like "LIC{license_number}{hash}"
        if barcode_data.startswith('LIC'):
            # Extract license number from barcode (remove LIC prefix and hash suffix)
            license_part = barcode_data[3:]  # Remove 'LIC' prefix
            if len(license_part) > 8:
                # Remove hash suffix (last 8 characters)
                license_number = license_part[:-8]
            else:
                license_number = license_part
            
            # Search for license in database
            license_data = system.get_license_by_license_number(license_number)
            
            if license_data:
                # License found in database
                license_info = {
                    'id_number': license_data[0],
                    'license_number': license_data[1],
                    'surname': license_data[2],
                    'first_name': license_data[3],
                    'date_of_birth': license_data[4],
                    'gender': license_data[5],
                    'issued_by': license_data[6],
                    'driver_restrictions': license_data[7],
                    'license_code': license_data[8],
                    'first_issue_date': license_data[9],
                    'driver_photo': license_data[10] if len(license_data) > 10 else None,
                    'signature_data': license_data[11] if len(license_data) > 11 else None
                }
                
                # Log the activity
                system.log_activity(
                    session.get('user_id'),
                    'license_barcode_scan',
                    f"Scanned license barcode for {license_info['first_name']} {license_info['surname']} (License: {license_info['license_number']})"
                )
                
                return jsonify({
                    'success': True,
                    'license': license_info,
                    'message': 'License verified in database'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': f'No license found for barcode data. License number extracted: {license_number}'
                })
        else:
            return jsonify({
                'success': False,
                'message': f'Invalid license barcode format. Expected format: LIC{{license_number}}{{hash}}, got: {barcode_data}'
            })
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Barcode processing error: {str(e)}'})

@app.route('/search_vehicle_barcode', methods=['POST'])
@officer_required
def search_vehicle_barcode():
    """Search for vehicle by barcode data"""
    try:
        data = request.get_json()
        barcode_data = data.get('barcode_data', '').strip()
        
        if not barcode_data:
            return jsonify({'success': False, 'message': 'No barcode data provided'})
        
        # Parse barcode data - expect format like "VEH{plate_number}{hash}"
        if barcode_data.startswith('VEH'):
            # Extract plate number from barcode (remove VEH prefix and hash suffix)
            plate_part = barcode_data[3:]  # Remove 'VEH' prefix
            if len(plate_part) > 8:
                # Remove hash suffix (last 8 characters)
                plate_number = plate_part[:-8]
            else:
                plate_number = plate_part
            
            # Search for vehicle in car_discs table
            car_disc = system.get_car_disc_by_plate(plate_number.upper())
            
            if car_disc:
                # Vehicle found in database
                vehicle_info = {
                    'plate_number': car_disc[1],
                    'owner_name': car_disc[2],
                    'owner_id_number': car_disc[3],
                    'owner_address': car_disc[4],
                    'owner_phone': car_disc[5],
                    'vehicle_make': car_disc[6],
                    'vehicle_color': car_disc[7],
                    'engine_number': car_disc[8],
                    'date_issued': car_disc[9],
                    'date_expires': car_disc[10],
                    'status': car_disc[11]
                }
                
                # Log the activity
                system.log_activity(
                    session.get('user_id'),
                    'vehicle_barcode_scan',
                    f"Scanned vehicle barcode for {vehicle_info['plate_number']} - {vehicle_info['vehicle_make']} owned by {vehicle_info['owner_name']}"
                )
                
                return jsonify({
                    'success': True,
                    'vehicle': vehicle_info,
                    'message': 'Vehicle registration verified in database'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': f'No vehicle found for barcode data. Plate number extracted: {plate_number}'
                })
        else:
            return jsonify({
                'success': False,
                'message': f'Invalid vehicle barcode format. Expected format: VEH{{plate_number}}{{hash}}, got: {barcode_data}'
            })
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Barcode processing error: {str(e)}'})

@app.route('/add_ticket', methods=['GET', 'POST'])
@admin_required
def add_ticket():
    """Add a traffic ticket (Admin)"""
    if request.method == 'POST':
        ticket_data = {
            'license_id': request.form.get('license_id', '').strip(),
            'violation_type': request.form.get('violation_type', '').strip(),
            'violation_details': request.form.get('violation_details', '').strip(),
            'fine_amount': request.form.get('fine_amount', '').strip(),
            'officer_id': session.get('user_id')
        }
        
        # In a real implementation, save ticket to database
        flash('Ticket added successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    
    # Get all licenses for dropdown
    licenses = system.get_all_licenses()
    return render_template('add_ticket.html', licenses=licenses)

@app.route('/officer_add_ticket', methods=['GET', 'POST'])
@officer_required
def officer_add_ticket():
    """Add a traffic ticket (Officer)"""
    if request.method == 'POST':
        # Get officer details
        officer = system.get_officer_by_staff_number(session['username'])
        
        if not officer:
            flash('Officer not found.', 'error')
            return redirect(url_for('officer_dashboard'))
        
        ticket_data = {
            'driver_id_number': request.form.get('driver_id_number', '').strip(),
            'driver_name': request.form.get('driver_name', '').strip(),
            'license_number': request.form.get('license_number', '').strip(),
            'violation_type': request.form.get('violation_type', '').strip(),
            'violation_details': request.form.get('violation_details', '').strip(),
            'fine_amount': float(request.form.get('fine_amount', 0)),
            'plate_number': request.form.get('plate_number', '').strip(),
            'vehicle_register_number': request.form.get('vehicle_register_number', '').strip(),
            'vehicle_vin': request.form.get('vehicle_vin', '').strip(),
            'vehicle_make': request.form.get('vehicle_make', '').strip(),
            'vehicle_color': request.form.get('vehicle_color', '').strip(),
            'court_date': request.form.get('court_date', '').strip(),
            'court_time': request.form.get('court_time', '').strip(),
            'court_location': request.form.get('court_location', '').strip(),
            'incident_town': request.form.get('incident_town', '').strip(),
            'incident_street': request.form.get('incident_street', '').strip(),
            'incident_time': request.form.get('incident_time', '').strip(),
            'incident_date': request.form.get('incident_date', '').strip(),
            'officer_id': officer[0],
            'officer_name': f"{officer[3]} {officer[2]}",
            'officer_staff_number': officer[1],
            'issue_date': date.today().strftime('%Y-%m-%d'),
            'issue_time': datetime.now().strftime('%H:%M:%S')
        }
        
        # Validate plate number (must be exactly 7 characters)
        plate_number = ticket_data.get('plate_number', '')
        if plate_number and len(plate_number) != 7:
            flash('Plate number must be exactly 7 characters.', 'error')
            return render_template('officer_add_ticket.html', officer=officer, form_data=request.form)
        
        # Validate ID number (must be exactly 11 digits)
        driver_id = ticket_data.get('driver_id_number', '')
        if driver_id and (len(driver_id) != 11 or not driver_id.isdigit()):
            flash('ID number must be exactly 11 digits.', 'error')
            return render_template('officer_add_ticket.html', officer=officer, form_data=request.form)
        
        # Validate required fields
        required_fields = ['driver_id_number', 'driver_name', 'violation_type', 'fine_amount']
        for field in required_fields:
            if not ticket_data[field]:
                flash(f'Please fill in {field.replace("_", " ")}.', 'error')
                return render_template('officer_add_ticket.html', officer=officer, form_data=request.form)
        
        # Add ticket to database
        success, message, warrant_generated, ticket_count = system.add_ticket(ticket_data)
        
        if success:
            # Extract ticket number from message (format: "Ticket TK12345678 issued successfully!")
            ticket_number = message.split()[1]
            
            # Log the ticket activity
            system.log_activity(officer[0], 'ticket_issued', f"Ticket issued to {ticket_data['driver_name']} (ID: {ticket_data['driver_id_number']})")
            
            # Redirect to print page with ticket number and warrant info
            return redirect(url_for('print_ticket', ticket_number=ticket_number, warrant=warrant_generated, ticket_count=ticket_count))
        else:
            flash(message, 'error')
    
    # Get officer details for the form
    officer = system.get_officer_by_staff_number(session['username'])
    
    # Get pre-filled data from URL parameters (from QR scanner)
    prefill_data = {
        'driver_id_number': request.args.get('id_number', ''),
        'driver_name': request.args.get('driver_name', ''),
        'license_number': request.args.get('license_number', '')
    }
    
    return render_template('officer_add_ticket.html', officer=officer, prefill_data=prefill_data)

@app.route('/officer_add_vehicle_ticket', methods=['GET', 'POST'])
@officer_required
def officer_add_vehicle_ticket():
    """Add a vehicle/car disc ticket (Officer) - for vehicle-based violations"""
    if request.method == 'POST':
        # Get officer details
        officer = system.get_officer_by_staff_number(session['username'])
        
        if not officer:
            flash('Officer not found.', 'error')
            return redirect(url_for('officer_dashboard'))
        
        ticket_data = {
            'driver_id_number': request.form.get('owner_id_number', '').strip(),  # Owner ID for vehicle tickets
            'driver_name': request.form.get('owner_name', '').strip(),  # Owner name for vehicle tickets
            'license_number': '',  # Not applicable for vehicle tickets
            'violation_type': request.form.get('violation_type', '').strip(),
            'violation_details': request.form.get('violation_details', '').strip(),
            'fine_amount': float(request.form.get('fine_amount', 0)),
            'plate_number': request.form.get('plate_number', '').strip(),
            'vehicle_register_number': request.form.get('vehicle_register_number', '').strip(),
            'vehicle_vin': request.form.get('vehicle_vin', '').strip(),
            'vehicle_make': request.form.get('vehicle_make', '').strip(),
            'vehicle_color': request.form.get('vehicle_color', '').strip(),
            'court_date': request.form.get('court_date', '').strip(),
            'court_time': request.form.get('court_time', '').strip(),
            'court_location': request.form.get('court_location', '').strip(),
            'incident_town': request.form.get('incident_town', '').strip(),
            'incident_street': request.form.get('incident_street', '').strip(),
            'incident_time': request.form.get('incident_time', '').strip(),
            'incident_date': request.form.get('incident_date', '').strip(),
            'officer_id': officer[0],
            'officer_name': f"{officer[3]} {officer[2]}",
            'officer_staff_number': officer[1],
            'issue_date': date.today().strftime('%Y-%m-%d'),
            'issue_time': datetime.now().strftime('%H:%M:%S')
        }
        
        # Validate plate number (must be exactly 7 characters)
        plate_number = ticket_data.get('plate_number', '')
        if plate_number and len(plate_number) != 7:
            flash('Plate number must be exactly 7 characters.', 'error')
            return render_template('officer_add_vehicle_ticket.html', officer=officer, form_data=request.form)
        
        # Validate ID number (must be exactly 11 digits)
        owner_id = ticket_data.get('driver_id_number', '')
        if owner_id and (len(owner_id) != 11 or not owner_id.isdigit()):
            flash('Owner ID number must be exactly 11 digits.', 'error')
            return render_template('officer_add_vehicle_ticket.html', officer=officer, form_data=request.form)
        
        # Validate required fields for vehicle tickets
        required_fields = ['driver_id_number', 'driver_name', 'violation_type', 'fine_amount', 'plate_number']
        for field in required_fields:
            if not ticket_data[field]:
                flash(f'Please fill in {field.replace("_", " ")}.', 'error')
                return render_template('officer_add_vehicle_ticket.html', officer=officer, form_data=request.form)
        
        # Add ticket to database
        success, message, warrant_generated, ticket_count = system.add_ticket(ticket_data)
        
        if success:
            # Extract ticket number from message (format: "Ticket TK12345678 issued successfully!")
            ticket_number = message.split()[1]
            
            # Log the ticket activity
            system.log_activity(officer[0], 'vehicle_ticket_issued', f"Vehicle ticket issued for {ticket_data['plate_number']} - {ticket_data['driver_name']} (ID: {ticket_data['driver_id_number']})")
            
            # Redirect to print page with ticket number
            return redirect(url_for('print_ticket', ticket_number=ticket_number, warrant=warrant_generated, ticket_count=ticket_count))
        else:
            flash(message, 'error')
    
    # Get officer details for the form
    officer = system.get_officer_by_staff_number(session['username'])
    
    # Get pre-filled data from URL parameters (from QR scanner)
    prefill_data = {
        'plate_number': request.args.get('plate_number', ''),
        'owner_name': request.args.get('owner_name', ''),
        'owner_id_number': request.args.get('owner_id_number', ''),
        'vehicle_register_number': request.args.get('vehicle_register_number', ''),
        'vehicle_vin': request.args.get('vehicle_vin', ''),
        'vehicle_make': request.args.get('vehicle_make', ''),
        'vehicle_color': request.args.get('vehicle_color', ''),
        'disc_expiry': request.args.get('disc_expiry', '')
    }
    
    return render_template('officer_add_vehicle_ticket.html', officer=officer, prefill_data=prefill_data)

@app.route('/search_license', methods=['POST'])
@login_required
def search_license():
    """Search for driving license by ID number or license number"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'No JSON data received'})
            
        search_value = data.get('search_value', '').strip()
        
        if not search_value:
            return jsonify({'success': False, 'message': 'Search value is required'})
        
        # Try searching by ID number first
        license_data = system.get_license_by_id(search_value)
        
        # If not found by ID, try by license number
        if not license_data:
            license_data = system.get_license_by_license_number(search_value)
        
        if not license_data:
            return jsonify({'success': False, 'message': 'License not found'})
        
        # Get ticket count, tickets, and warrants
        id_number = license_data[0]
        ticket_count = system.get_driver_ticket_count(id_number)
        tickets = system.get_driver_tickets(id_number)
        warrants = system.get_driver_warrants(id_number)
        
        # Store in session for the license_info page
        session['license_info'] = {
            'id_number': license_data[0],
            'license_number': license_data[1],
            'surname': license_data[2],
            'first_name': license_data[3],
            'date_of_birth': license_data[4],
            'gender': license_data[5],
            'issued_by': license_data[6],
            'driver_restrictions': license_data[7],
            'license_code': license_data[8],
            'first_issue_date': license_data[9],
            'driver_photo': license_data[10] if len(license_data) > 10 else None,
            'signature_data': license_data[11] if len(license_data) > 11 else None
        }
        session['ticket_count'] = ticket_count
        session['tickets'] = tickets
        session['warrants'] = warrants
        
        return jsonify({
            'success': True,
            'redirect': '/license_info'
        })
        
    except Exception as e:
        print(f"Search license error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/license_info')
@login_required
def license_info():
    """Display license information page"""
    license = session.get('license_info')
    if not license:
        flash('No license information found', 'warning')
        return redirect('/officer_dashboard')
    
    ticket_count = session.get('ticket_count', 0)
    tickets = session.get('tickets', [])
    warrants = session.get('warrants', [])
    
    return render_template('license_info.html', 
                         license=license, 
                         ticket_count=ticket_count,
                         tickets=tickets,
                         warrants=warrants)

@app.route('/vehicle_info')
@login_required
def vehicle_info():
    """Display vehicle/car disc information page"""
    vehicle = session.get('vehicle_info')
    if not vehicle:
        flash('No vehicle information found', 'warning')
        return redirect('/officer_dashboard')
    
    # Get ticket data from session
    ticket_count = session.get('vehicle_ticket_count', 0)
    tickets = session.get('vehicle_tickets', [])
    
    return render_template('vehicle_info.html', 
                         vehicle=vehicle,
                         ticket_count=ticket_count,
                         tickets=tickets)

@app.route('/get_driver_info/<id_number>')
@officer_required
def get_driver_info(id_number):
    """Get driver ticket information for QR scanner"""
    try:
        # Get license info
        license_data = system.get_license_by_id(id_number)
        
        if not license_data:
            return jsonify({'success': False, 'message': 'Driver not found'})
        
        # Get ticket count and tickets
        ticket_count = system.get_driver_ticket_count(id_number)
        tickets = system.get_driver_tickets(id_number)
        warrants = system.get_driver_warrants(id_number)
        
        return jsonify({
            'success': True,
            'license': {
                'id_number': license_data[0],
                'license_number': license_data[1],
                'surname': license_data[2],
                'first_name': license_data[3],
                'date_of_birth': license_data[4],
                'gender': license_data[5],
                'issued_by': license_data[6],
                'driver_restrictions': license_data[7],
                'license_code': license_data[8],
                'first_issue_date': license_data[9],
                'driver_photo': license_data[10] if len(license_data) > 10 else None,
                'signature_data': license_data[11] if len(license_data) > 11 else None
            },
            'ticket_count': ticket_count,
            'tickets': tickets,
            'warrants': warrants
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/get_vehicle_info/<plate_number>')
@officer_required
def get_vehicle_info(plate_number):
    """Get vehicle information by plate number for auto-population from car disc data"""
    try:
        # First try to get from car_discs table
        car_disc = system.get_car_disc_by_plate(plate_number.upper())
        
        if car_disc:
            # car_disc structure: id, plate_number, owner_name, owner_id_number, owner_address, owner_phone,
            #                     vehicle_make, vehicle_color, engine_number, date_issued, date_expires, status,
            #                     vehicle_register_number, vehicle_vin
            # Get owner information
            owner_name = car_disc[2] if len(car_disc) > 2 else ''
            owner_id_number = car_disc[3] if len(car_disc) > 3 else ''
            owner_address = car_disc[4] if len(car_disc) > 4 else ''
            owner_phone = car_disc[5] if len(car_disc) > 5 else ''
            
            return jsonify({
                'success': True,
                'vehicle': {
                    'plate_number': car_disc[1],
                    'registration_number': car_disc[12] if car_disc[12] else car_disc[1],  # Use vehicle_register_number or fallback to plate
                    'vin': car_disc[13] if car_disc[13] else '',  # VIN from car_discs table
                    'make': car_disc[6],
                    'color': car_disc[7],
                    'engine_number': car_disc[8],
                    'owner_name': owner_name,
                    'owner_id_number': owner_id_number,
                    'owner_address': owner_address,
                    'owner_phone': owner_phone
                }
            })
        
        # Fallback to vehicles table if not found in car_discs
        vehicle = system.get_vehicle_by_plate(plate_number.upper())
        
        if vehicle:
            # vehicle structure: plate_number, registration_number, make, model, vehicle_type, color, vin
            return jsonify({
                'success': True,
                'vehicle': {
                    'plate_number': vehicle[0],
                    'registration_number': vehicle[1],
                    'vin': vehicle[6] if vehicle[6] else '',  # VIN from vehicles table
                    'make': vehicle[2],
                    'color': vehicle[5]
                }
            })
        else:
            return jsonify({'success': False, 'message': 'Vehicle not found'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/get_vehicle_owner_info/<plate_number>')
@officer_required
def get_vehicle_owner_info(plate_number):
    """Get vehicle and owner information by plate number for vehicle ticket form auto-population"""
    try:
        # Get from car_discs table which has both vehicle and owner information
        car_disc = system.get_car_disc_by_plate(plate_number.upper())
        
        if car_disc:
            # car_disc structure: id, plate_number, owner_name, owner_id_number, owner_address, owner_phone,
            #                     vehicle_make, vehicle_color, engine_number, date_issued, date_expires, status,
            #                     vehicle_register_number, vehicle_vin
            return jsonify({
                'success': True,
                'owner': {
                    'owner_name': car_disc[2] if len(car_disc) > 2 else '',
                    'owner_id_number': car_disc[3] if len(car_disc) > 3 else '',
                    'vehicle_register_number': car_disc[12] if len(car_disc) > 12 and car_disc[12] else car_disc[1],
                    'vehicle_vin': car_disc[13] if len(car_disc) > 13 and car_disc[13] else '',
                    'vehicle_make': car_disc[6] if len(car_disc) > 6 else '',
                    'vehicle_color': car_disc[7] if len(car_disc) > 7 else ''
                }
            })
        else:
            return jsonify({'success': False, 'message': 'Vehicle not found in car disc registry'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/get_court_slot', methods=['POST'])
@officer_required
def get_court_slot():
    """Get next available court slot for selected court location"""
    try:
        data = request.get_json()
        court_location = data.get('court_location', '')
        
        if not court_location:
            return jsonify({'success': False, 'message': 'Court location is required'})
        
        # Get next available slot
        court_date, court_time = get_available_court_slots(court_location)
        
        return jsonify({
            'success': True,
            'court_date': court_date,
            'court_time': court_time,
            'message': f'Next available slot: {court_date} at {court_time}'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/print_ticket/<ticket_number>')
@login_required
def print_ticket(ticket_number):
    """Display ticket for printing (accessible to both officers and admins)"""
    ticket_data = system.get_ticket_by_number(ticket_number)
    
    if not ticket_data:
        flash('Ticket not found.', 'error')
        # Redirect based on user type
        if session.get('user_type') == 'admin':
            return redirect(url_for('admin_tickets'))
        else:
            return redirect(url_for('officer_dashboard'))
    
    # Get officer details including signature
    officer = system.get_officer_by_staff_number(ticket_data[17])  # officer_staff_number at index 17
    
    # Check for warrant info from URL parameters
    warrant_generated = request.args.get('warrant', 'false').lower() == 'true'
    ticket_count = request.args.get('ticket_count', 0, type=int)
    
    return render_template('print_ticket.html', 
                         ticket=ticket_data, 
                         officer=officer,
                         warrant_generated=warrant_generated,
                         ticket_count=ticket_count)

@app.route('/admin/tickets')
@admin_required
def admin_tickets():
    """Admin tickets management page"""
    tickets = system.get_all_tickets()
    return render_template('admin_tickets.html', tickets=tickets)

@app.route('/admin/delete_ticket/<ticket_number>', methods=['POST'])
@admin_required
def admin_delete_ticket(ticket_number):
    """Delete a paid/resolved ticket"""
    success, message = system.delete_ticket(ticket_number)
    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')
    return redirect(url_for('admin_tickets'))

@app.route('/admin/officer_stats')
@admin_required
def admin_officer_stats():
    """Officer statistics page"""
    officer_stats = system.get_officer_statistics()
    return render_template('admin_officer_stats.html', officer_stats=officer_stats)

@app.route('/admin/discs')
@admin_required
def admin_discs():
    """Car discs management"""
    try:
        discs = system.get_all_car_discs()
        current_date = date.today().strftime('%Y-%m-%d')
        return render_template('admin_discs.html', discs=discs, current_date=current_date)
    except Exception as e:
        print(f"Error in admin_discs route: {e}")
        import traceback
        traceback.print_exc()
        return f"Error loading car discs: {e}", 500

@app.route('/admin/licenses')
@admin_required
def admin_licenses():
    """Driving licenses management"""
    licenses = system.get_all_licenses()
    current_date = date.today().strftime('%Y-%m-%d')
    return render_template('admin_licenses.html', licenses=licenses, current_date=current_date)

@app.route('/admin/warrants')
@admin_required
def admin_warrants():
    """Warrants management"""
    warrants = system.get_all_warrants()
    return render_template('admin_warrants.html', warrants=warrants)

@app.route('/admin/officers')
@admin_required
def admin_officers():
    """Officers management page with list and delete functionality"""
    officers = system.get_all_officers()
    return render_template('admin_officers.html', officers=officers)

@app.route('/api/verify_ticket/<ticket_number>')
@admin_required
def verify_ticket(ticket_number):
    """API endpoint to verify ticket exists"""
    ticket = system.get_ticket_by_number(ticket_number)
    
    if ticket:
        return jsonify({
            'success': True,
            'ticket': {
                'driver_name': ticket[2],
                'driver_id': ticket[1],
                'violation': ticket[4],
                'fine': f"{ticket[6]:.2f}",
                'issue_date': ticket[18],
                'status': ticket[19]
            }
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Ticket not found in the system'
        })

@app.route('/view_clearance_proof/<filename>')
@admin_required
def view_clearance_proof(filename):
    """View PDF proof document"""
    from flask import send_from_directory
    return send_from_directory('static/ticket_proofs', filename)

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

if __name__ == "__main__":
    local_ip = get_local_ip()
    # Try different ports if one is in use
    ports_to_try = [5000, 8000, 8080, 3000, 5001, 9000]
    
    # HTTPS control:
    # - If USE_HTTPS is explicitly true, try to use HTTPS.
    # - If USE_HTTPS is "auto" or empty and certs exist, enable HTTPS automatically.
    # - Otherwise default to HTTP (useful for localhost dev without warnings).
    env_https = os.environ.get("USE_HTTPS", "").lower().strip()
    cert_file = os.path.join('certs', 'cert.pem')
    key_file = os.path.join('certs', 'key.pem')
    certs_exist = os.path.exists(cert_file) and os.path.exists(key_file)
    https_requested = env_https in ("1", "true", "yes", "on")

    ssl_context = None
    protocol = "http"

    if https_requested or (env_https in ("", "auto") and certs_exist):
        if certs_exist:
            ssl_context = (cert_file, key_file)
            protocol = "https"
            print("="*50)
            mode = "(AUTO)" if env_https in ("", "auto") else "(USE_HTTPS=1)"
            print(f"SUCCESS: HTTPS enabled {mode} and certificates found")
            print("="*50)
        else:
            print("\n" + "="*50)
            print("WARNING: HTTPS requested but SSL certificates not found - Using HTTP")
            print("="*50)
            print("To enable HTTPS, run: python generate_ssl_cert.py")
            print("="*50 + "\n")
    else:
        print("\n" + "="*50)
        print("INFO: Using HTTP (set USE_HTTPS=1 or place certs in ./certs to enable HTTPS)")
        print("="*50 + "\n")
    
    # Align Flask config with chosen protocol
    try:
        app.config['PREFERRED_URL_SCHEME'] = protocol
        app.config['SESSION_COOKIE_SECURE'] = (protocol == 'https')
    except Exception as _cfg_err:
        print(f"Config update warning: {_cfg_err}")

    # Enforce HTTPS on LAN when certificates exist (keeps localhost HTTP for dev)
    if protocol == 'https':
        @app.before_request
        def _force_https_on_lan():
            try:
                host_only = request.host.split(':')[0]
                if host_only not in ('localhost', '127.0.0.1') and request.scheme != 'https':
                    return redirect(request.url.replace('http://', 'https://', 1), code=302)
            except Exception:
                # Never block requests if redirect logic fails
                return None
    
    for port in ports_to_try:
        try:
            print("="*50)
            print("CITY POLICE SYSTEM - SERVER STARTING")
            print("="*50)
            print(f"Local access: {protocol}://localhost:{port}")
            print(f"Network access: {protocol}://{local_ip}:{port}")
            print("For mobile access, connect to the same network as this computer")
            print("="*50)
            print("Default Admin Login:")
            print("Username: admin/citypolice")
            print("Password: admin123")
            print("="*50)
            if protocol == "https":
                print("WARNING: HTTPS Security Warning:")
                print("Your browser will show a security warning (self-signed cert).")
                print("Click 'Advanced' and 'Proceed' to continue.")
                print("="*50)
            print("Press Ctrl+C to stop the server")
            print("="*50 + "\n")
            
            print(f"Attempting to start server on port {port}...")
            app.run(debug=True, 
                   host='0.0.0.0', 
                   port=port, 
                   use_reloader=False,
                   threaded=True,
                   ssl_context=ssl_context)  # Use HTTPS if certificates available
            break  # If successful, break out of the loop
            
        except OSError as e:
            if "Address already in use" in str(e) or "access" in str(e).lower():
                print(f"Port {port} is not available, trying next port...")
                continue
            else:
                print(f"Error starting server on port {port}: {e}")
                continue
        except Exception as e:
            print(f"Unexpected error on port {port}: {e}")
            continue
    else:
        print("Could not start server on any available port!")
        print("Please check if other applications are using these ports:")
