import sqlite3
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def check_admin_account():
    try:
        conn = sqlite3.connect('city_police.db')
        cursor = conn.cursor()
        
        # Check if admins table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admins'")
        if not cursor.fetchone():
            print("Creating admins table...")
            cursor.execute('''
                CREATE TABLE admins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
        
        # Check if admin user exists
        cursor.execute("SELECT * FROM admins WHERE username='citypolice'")
        admin = cursor.fetchone()
        
        if not admin:
            print("Creating admin user...")
            password = 'admin123'
            hashed_password = hash_password(password)
            cursor.execute(
                "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
                ('citypolice', hashed_password)
            )
            conn.commit()
            print(f"Admin account created!")
            print(f"Username: citypolice")
            print(f"Password: {password}")
        else:
            print("Admin account already exists!")
            print("Username: citypolice")
            print("If you forgot the password, it needs to be reset.")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    print("Checking admin account...")
    check_admin_account()
    print("\nPlease restart your Flask server and try logging in with:")
    print("Username: citypolice")
    print("Password: admin123")
