#!/usr/bin/env python3
"""
Test script to verify car disc search functionality
"""
import requests
import json

def test_search():
    base_url = "https://localhost:5000"
    
    # Create a session
    session = requests.Session()
    session.verify = False  # Ignore SSL warnings for self-signed cert
    
    print("Testing car disc search functionality...")
    
    # First, login as admin
    print("1. Logging in as admin...")
    login_data = {
        'username': 'admin/citypolice',
        'password': 'admin123'
    }
    
    login_response = session.post(f"{base_url}/login", data=login_data)
    print(f"   Login response status: {login_response.status_code}")
    print(f"   Login response URL: {login_response.url}")
    
    if login_response.status_code == 200 and ('dashboard' in login_response.url or 'admin' in login_response.url):
        print("   [OK] Login successful")
    else:
        print(f"   [ERROR] Login failed")
        print(f"   Response content preview: {login_response.text[:300]}...")
        return
    
    # Test car disc search
    print("2. Testing car disc search for plate 'N13001W'...")
    search_data = {'plate_number': 'N13001W'}
    
    search_response = session.post(f"{base_url}/search_car_disc", json=search_data)
    print(f"   Status code: {search_response.status_code}")
    
    if search_response.status_code == 200:
        try:
            result = search_response.json()
            print(f"   Response: {json.dumps(result, indent=2)}")
            
            if result.get('success'):
                print("   [OK] Car disc found successfully!")
                disc = result.get('car_disc', result.get('disc', {}))
                print(f"   Owner: {disc.get('owner_name', 'N/A')}")
                print(f"   Vehicle: {disc.get('vehicle_make', 'N/A')} {disc.get('vehicle_color', 'N/A')}")
            else:
                print(f"   [ERROR] Search failed: {result.get('message', 'Unknown error')}")
        except json.JSONDecodeError:
            print("   [ERROR] Invalid JSON response")
            print(f"   Response text: {search_response.text[:200]}...")
    else:
        print(f"   [ERROR] Request failed with status {search_response.status_code}")
        print(f"   Response: {search_response.text[:200]}...")

if __name__ == "__main__":
    test_search()
