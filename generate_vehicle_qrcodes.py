"""
Script to generate QR codes for all existing vehicles
"""
import sqlite3
import json
import qrcode
import os
from datetime import datetime

def generate_vehicle_qrcodes():
    """Generate QR codes for all vehicles that don't have one"""
    
    db_name = 'city_police.db'
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Get all vehicles
    cursor.execute("""
        SELECT plate_number, vin, make, series_name, vehicle_category, color,
               vehicle_status, registering_authority, owner_id_type, owner_id_number,
               owner_country, owner_surname_initials, owner_registering_authority,
               qr_code_file
        FROM vehicles
    """)
    
    vehicles = cursor.fetchall()
    print(f"Found {len(vehicles)} vehicles in database")
    
    qr_folder = 'static/qrcodes'
    os.makedirs(qr_folder, exist_ok=True)
    
    generated_count = 0
    skipped_count = 0
    
    for vehicle in vehicles:
        plate_number = vehicle[0]
        existing_qr = vehicle[13]
        
        # Skip if already has QR code
        if existing_qr:
            print(f"Skipping {plate_number} - already has QR code: {existing_qr}")
            skipped_count += 1
            continue
        
        print(f"\nGenerating QR code for vehicle: {plate_number}")
        
        # Create QR data
        qr_vehicle_data = {
            "plate_number": vehicle[0] or '',
            "vin": vehicle[1] or '',
            "make": vehicle[2] or '',
            "model": vehicle[3] or '',  # series_name
            "series_name": vehicle[3] or '',
            "vehicle_category": vehicle[4] or '',
            "color": vehicle[5] or '',
            "vehicle_status": vehicle[6] or '',
            "registering_authority": vehicle[7] or '',
            "owner_id_type": vehicle[8] or '',
            "owner_id_number": vehicle[9] or '',
            "owner_country": vehicle[10] or '',
            "owner_surname_initials": vehicle[11] or '',
            "owner_registering_authority": vehicle[12] or ''
        }
        
        # Convert to JSON
        qr_data = json.dumps(qr_vehicle_data, separators=(',', ':'))
        print(f"  Data size: {len(qr_data)} characters")
        
        # Generate QR code filename
        qr_filename = f"vehicle_{plate_number}_{datetime.now().strftime('%Y%m%d')}.png"
        qr_filepath = os.path.join(qr_folder, qr_filename)
        
        try:
            # Create QR code with high error correction for scannability
            qr = qrcode.QRCode(
                version=None,  # Auto-size
                error_correction=qrcode.constants.ERROR_CORRECT_H,  # Highest (30%)
                box_size=12,  # Larger boxes
                border=5,  # Wider border
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            # Generate high-contrast image
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(qr_filepath)
            
            print(f"  [OK] Generated: {qr_filepath}")
            
            # Update database
            cursor.execute("""
                UPDATE vehicles
                SET qr_code_data = ?, qr_code_file = ?
                WHERE plate_number = ?
            """, (qr_data, qr_filename, plate_number))
            
            generated_count += 1
            
        except Exception as e:
            print(f"  [ERROR] {str(e)}")
    
    conn.commit()
    conn.close()
    
    print(f"\n{'='*60}")
    print(f"Summary:")
    print(f"  Total vehicles: {len(vehicles)}")
    print(f"  QR codes generated: {generated_count}")
    print(f"  Skipped (already exists): {skipped_count}")
    print(f"{'='*60}")
    print(f"\nQR codes saved to: {qr_folder}/")

if __name__ == "__main__":
    print("Vehicle QR Code Generator")
    print("="*60)
    generate_vehicle_qrcodes()
    print("\nDone! You can now view the QR codes in the Vehicle Registry.")
