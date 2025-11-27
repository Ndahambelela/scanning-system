"""
Reset or create admin account for City Police System
"""
import sqlite3
import hashlib

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def reset_admin():
    """Reset admin password to default"""
    db_name = "city_police.db"
    
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        # Check if admin exists
        cursor.execute("SELECT COUNT(*) FROM admins WHERE username = ?", ("admin/citypolice",))
        admin_exists = cursor.fetchone()[0] > 0
        
        default_password = hash_password("admin123")
        
        if admin_exists:
            # Update existing admin
            cursor.execute("""
                UPDATE admins 
                SET password_hash = ?
                WHERE username = ?
            """, (default_password, "admin/citypolice"))
            print("✓ Admin password reset successfully!")
        else:
            # Create new admin
            cursor.execute("""
                INSERT INTO admins (username, password_hash)
                VALUES (?, ?)
            """, ("admin/citypolice", default_password))
            print("✓ Admin account created successfully!")
        
        conn.commit()
        conn.close()
        
        print("\n" + "="*50)
        print("LOGIN CREDENTIALS:")
        print("="*50)
        print("Username: admin/citypolice")
        print("Password: admin123")
        print("="*50)
        print("\nYou can now login at: http://localhost:5001")
        
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == "__main__":
    print("="*50)
    print("CITY POLICE SYSTEM - ADMIN RESET")
    print("="*50)
    reset_admin()
