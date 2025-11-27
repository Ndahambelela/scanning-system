#!/usr/bin/env python3
"""
Barcode utilities for City Police System
Replaces QR code functionality with barcodes
"""

import barcode
from barcode.writer import ImageWriter
import json
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont
import io

def generate_license_barcode(license_data, output_path):
    """
    Generate a barcode for driving license with embedded data
    Uses Code128 barcode format with JSON data encoding
    """
    try:
        # Create compact license data for barcode
        barcode_data = {
            'type': 'LICENSE',
            'id': license_data.get('id_number', ''),
            'license': license_data.get('license_number', ''),
            'name': f"{license_data.get('first_name', '')} {license_data.get('surname', '')}",
            'dob': license_data.get('date_of_birth', ''),
            'code': license_data.get('license_code', ''),
            'issued': license_data.get('first_issue_date', ''),
            'authority': license_data.get('issued_by', 'City Police')
        }
        
        # Create a compact string representation
        data_string = json.dumps(barcode_data, separators=(',', ':'))
        
        # Generate hash for verification
        data_hash = hashlib.md5(data_string.encode()).hexdigest()[:8]
        
        # Create barcode content (use license number + hash for uniqueness)
        barcode_content = f"LIC{license_data.get('license_number', '')}{data_hash}"
        
        # Generate Code128 barcode
        code128 = barcode.get_barcode_class('code128')
        barcode_instance = code128(barcode_content, writer=ImageWriter())
        
        # Save barcode image (remove .png extension as library adds it automatically)
        base_path = output_path.replace('.png', '')
        barcode_instance.save(base_path, options={
            'module_width': 0.3,
            'module_height': 15.0,
            'quiet_zone': 6.5,
            'font_size': 10,
            'text_distance': 5.0,
            'background': 'white',
            'foreground': 'black',
        })
        
        # Add license information below barcode
        _add_license_info_to_barcode(base_path + '.png', license_data, barcode_content)
        
        return barcode_content, data_string
        
    except Exception as e:
        print(f"Error generating license barcode: {e}")
        return None, None

def generate_vehicle_barcode(vehicle_data, output_path):
    """
    Generate a barcode for vehicle registration with embedded data
    Uses Code128 barcode format with JSON data encoding
    """
    try:
        # Create compact vehicle data for barcode
        barcode_data = {
            'type': 'VEHICLE',
            'plate': vehicle_data.get('plate_number', ''),
            'make': vehicle_data.get('vehicle_make', ''),
            'color': vehicle_data.get('vehicle_color', ''),
            'owner': vehicle_data.get('owner_name', ''),
            'id': vehicle_data.get('owner_id_number', ''),
            'issued': vehicle_data.get('date_issued', ''),
            'expires': vehicle_data.get('date_expires', ''),
            'status': vehicle_data.get('status', 'active')
        }
        
        # Create a compact string representation
        data_string = json.dumps(barcode_data, separators=(',', ':'))
        
        # Generate hash for verification
        data_hash = hashlib.md5(data_string.encode()).hexdigest()[:8]
        
        # Create barcode content (use plate number + hash for uniqueness)
        barcode_content = f"VEH{vehicle_data.get('plate_number', '')}{data_hash}"
        
        # Generate Code128 barcode
        code128 = barcode.get_barcode_class('code128')
        barcode_instance = code128(barcode_content, writer=ImageWriter())
        
        # Save barcode image (remove .png extension as library adds it automatically)
        base_path = output_path.replace('.png', '')
        barcode_instance.save(base_path, options={
            'module_width': 0.3,
            'module_height': 15.0,
            'quiet_zone': 6.5,
            'font_size': 10,
            'text_distance': 5.0,
            'background': 'white',
            'foreground': 'black',
        })
        
        # Add vehicle information below barcode
        _add_vehicle_info_to_barcode(base_path + '.png', vehicle_data, barcode_content)
        
        return barcode_content, data_string
        
    except Exception as e:
        print(f"Error generating vehicle barcode: {e}")
        return None, None

def _add_license_info_to_barcode(image_path, license_data, barcode_content):
    """Add license information text below the barcode"""
    try:
        # Open the barcode image
        img = Image.open(image_path)
        
        # Create a new image with extra space for text
        new_height = img.height + 120
        new_img = Image.new('RGB', (img.width, new_height), 'white')
        new_img.paste(img, (0, 0))
        
        # Add text information
        draw = ImageDraw.Draw(new_img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 12)
            small_font = ImageFont.truetype("arial.ttf", 10)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # License information
        y_offset = img.height + 10
        text_lines = [
            f"License: {license_data.get('license_number', 'N/A')}",
            f"Name: {license_data.get('first_name', '')} {license_data.get('surname', '')}",
            f"ID: {license_data.get('id_number', 'N/A')}",
            f"Code: {license_data.get('license_code', 'N/A')} | DOB: {license_data.get('date_of_birth', 'N/A')}",
            f"Barcode: {barcode_content}"
        ]
        
        for i, line in enumerate(text_lines):
            if i == len(text_lines) - 1:  # Last line (barcode content)
                draw.text((10, y_offset + i * 15), line, fill='black', font=small_font)
            else:
                draw.text((10, y_offset + i * 15), line, fill='black', font=font)
        
        # Save the enhanced image
        new_img.save(image_path)
        
    except Exception as e:
        print(f"Error adding license info to barcode: {e}")

def _add_vehicle_info_to_barcode(image_path, vehicle_data, barcode_content):
    """Add vehicle information text below the barcode"""
    try:
        # Open the barcode image
        img = Image.open(image_path)
        
        # Create a new image with extra space for text
        new_height = img.height + 120
        new_img = Image.new('RGB', (img.width, new_height), 'white')
        new_img.paste(img, (0, 0))
        
        # Add text information
        draw = ImageDraw.Draw(new_img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 12)
            small_font = ImageFont.truetype("arial.ttf", 10)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Vehicle information
        y_offset = img.height + 10
        text_lines = [
            f"Plate: {vehicle_data.get('plate_number', 'N/A')}",
            f"Vehicle: {vehicle_data.get('vehicle_make', 'N/A')} {vehicle_data.get('vehicle_color', 'N/A')}",
            f"Owner: {vehicle_data.get('owner_name', 'N/A')}",
            f"Expires: {vehicle_data.get('date_expires', 'N/A')} | Status: {vehicle_data.get('status', 'N/A')}",
            f"Barcode: {barcode_content}"
        ]
        
        for i, line in enumerate(text_lines):
            if i == len(text_lines) - 1:  # Last line (barcode content)
                draw.text((10, y_offset + i * 15), line, fill='black', font=small_font)
            else:
                draw.text((10, y_offset + i * 15), line, fill='black', font=font)
        
        # Save the enhanced image
        new_img.save(image_path)
        
    except Exception as e:
        print(f"Error adding vehicle info to barcode: {e}")

def parse_barcode_data(barcode_content, data_string):
    """
    Parse barcode content and return structured data
    """
    try:
        if data_string:
            return json.loads(data_string)
        return None
    except Exception as e:
        print(f"Error parsing barcode data: {e}")
        return None

def verify_barcode_integrity(barcode_content, original_data):
    """
    Verify barcode integrity using hash
    """
    try:
        # Extract hash from barcode content
        if barcode_content.startswith('LIC') or barcode_content.startswith('VEH'):
            embedded_hash = barcode_content[-8:]  # Last 8 characters
            
            # Calculate hash from original data
            calculated_hash = hashlib.md5(original_data.encode()).hexdigest()[:8]
            
            return embedded_hash == calculated_hash
        return False
    except Exception as e:
        print(f"Error verifying barcode integrity: {e}")
        return False
