#!/usr/bin/env python3
"""
Script to add a sample driving license for testing QR code scanning functionality
"""

import sqlite3
import qrcode
import os
from datetime import datetime

def add_sample_license():
    """Add a sample driving license to the database"""
    
    # Sample license data
    license_data = {
        'id_number': '9001010001',
        'license_number': 'DL123456789',
        'surname': 'Doe',
        'first_name': 'John',
        'date_of_birth': '1990-01-01',
        'gender': 'Male',
        'issued_by': 'Department of Transport',
        'driver_restrictions': 'None',
        'license_code': 'B',
        'first_issue_date': '2020-01-01'
    }
    
    # Generate QR code data
    qr_data = f"License:{license_data['license_number']}|Name:{license_data['first_name']} {license_data['surname']}|ID:{license_data['id_number']}|Code:{license_data['license_code']}|DOB:{license_data['date_of_birth']}|Gender:{license_data['gender']}|IssuedBy:{license_data['issued_by']}|Restrictions:{license_data['driver_restrictions']}"
    
    # Generate QR code file
    qr_folder = 'static/qrcodes'
    os.makedirs(qr_folder, exist_ok=True)
    
    qr_filename = f"license_{license_data['id_number']}.png"
    qr_filepath = os.path.join(qr_folder, qr_filename)
    
    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(qr_filepath)
    
    # Connect to database
    conn = sqlite3.connect('city_police.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO driving_licenses
            (id_number, license_number, surname, first_name, date_of_birth, gender,
             issued_by, driver_restrictions, license_code, first_issue_date, qr_code_data, qr_code_file)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            license_data['id_number'],
            license_data['license_number'],
            license_data['surname'],
            license_data['first_name'],
            license_data['date_of_birth'],
            license_data['gender'],
            license_data['issued_by'],
            license_data['driver_restrictions'],
            license_data['license_code'],
            license_data['first_issue_date'],
            qr_data,
            qr_filename
        ))
        
        conn.commit()
        print("Sample license added successfully!")
        print(f"License Number: {license_data['license_number']}")
        print(f"Name: {license_data['first_name']} {license_data['surname']}")
        print(f"ID Number: {license_data['id_number']}")
        print(f"QR Code saved to: {qr_filepath}")
        print(f"QR Code Data: {qr_data}")
        print("\nYou can test the QR scanner by:")
        print("1. Using the camera to scan the QR code image")
        print("2. Using manual input with the QR code data above")
        
    except sqlite3.IntegrityError as e:
        print(f"License already exists: {e}")
    except Exception as e:
        print(f"Error adding license: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_sample_license()
