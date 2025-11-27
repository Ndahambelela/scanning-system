#!/usr/bin/env python3
"""
Test barcode generation functionality
"""

from barcode_utils import generate_license_barcode, generate_vehicle_barcode
import os

def test_license_barcode():
    """Test license barcode generation"""
    print("Testing license barcode generation...")
    
    # Sample license data
    license_data = {
        'id_number': '90040500010',
        'license_number': 'DL123456789',
        'first_name': 'John',
        'surname': 'Doe',
        'date_of_birth': '1990-04-05',
        'license_code': 'B',
        'first_issue_date': '2020-01-01',
        'issued_by': 'City Police Windhoek'
    }
    
    # Generate barcode
    output_path = 'test_license_barcode.png'
    barcode_content, barcode_data = generate_license_barcode(license_data, output_path)
    
    if barcode_content:
        print(f"[OK] License barcode generated successfully!")
        print(f"  Barcode content: {barcode_content}")
        print(f"  File saved: {output_path}.png")
        return True
    else:
        print("[ERROR] License barcode generation failed")
        return False

def test_vehicle_barcode():
    """Test vehicle barcode generation"""
    print("\nTesting vehicle barcode generation...")
    
    # Sample vehicle data
    vehicle_data = {
        'plate_number': 'N13001W',
        'vehicle_make': 'Volkswagen',
        'vehicle_color': 'White',
        'owner_name': 'Ncube',
        'owner_id_number': '90040500010',
        'date_issued': '2025-11-07',
        'date_expires': '2026-11-07',
        'status': 'active'
    }
    
    # Generate barcode
    output_path = 'test_vehicle_barcode.png'
    barcode_content, barcode_data = generate_vehicle_barcode(vehicle_data, output_path)
    
    if barcode_content:
        print(f"[OK] Vehicle barcode generated successfully!")
        print(f"  Barcode content: {barcode_content}")
        print(f"  File saved: {output_path}.png")
        return True
    else:
        print("[ERROR] Vehicle barcode generation failed")
        return False

def main():
    print("Barcode Generation Test")
    print("=" * 50)
    
    # Test license barcode
    license_success = test_license_barcode()
    
    # Test vehicle barcode
    vehicle_success = test_vehicle_barcode()
    
    print("\n" + "=" * 50)
    if license_success and vehicle_success:
        print("[OK] All barcode tests passed!")
    else:
        print("[ERROR] Some barcode tests failed")
    
    print("\nGenerated files:")
    for filename in ['test_license_barcode.png', 'test_vehicle_barcode.png']:
        if os.path.exists(filename):
            print(f"  - {filename}")
            
    # Check if files were created with correct names
    if os.path.exists('test_license_barcode.png') and os.path.exists('test_vehicle_barcode.png'):
        print("[OK] Barcode files created with correct names!")

if __name__ == "__main__":
    main()
