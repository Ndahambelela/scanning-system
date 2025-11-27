#!/usr/bin/env python3
"""
Simple ngrok deployment for City Police System
"""
import time
import requests
from pyngrok import ngrok

def main():
    print("\n" + "="*60)
    print("  CITY POLICE SYSTEM - NGROK DEPLOYMENT")
    print("="*60)
    
    print("[INFO] Flask server should already be running on port 5000")
    print("[INFO] Setting up ngrok tunnel...")
    
    try:
        # Kill any existing ngrok processes
        try:
            ngrok.kill()
            time.sleep(1)
        except:
            pass
        
        # Create tunnel to port 5000 (where Flask is running)
        tunnel = ngrok.connect(5000, 'http', bind_tls=True)
        public_url = tunnel.public_url
        
        # Ensure HTTPS
        if public_url.startswith('http://'):
            public_url = public_url.replace('http://', 'https://')
        
        print("[SUCCESS] Ngrok tunnel created successfully!")
        print(f"\n" + "="*60)
        print(f"  PUBLIC URL: {public_url}")
        print(f"  LOCAL URL:  https://localhost:5000")
        print(f"  DASHBOARD:  http://localhost:4040")
        print(f"="*60)
        
        # Test the public URL
        print("[INFO] Testing public URL accessibility...")
        try:
            response = requests.get(public_url, timeout=10, verify=False)
            if response.status_code == 200:
                print("[SUCCESS] Public URL is accessible!")
            else:
                print(f"[WARNING] Public URL returned status code: {response.status_code}")
        except Exception as e:
            print(f"[WARNING] Could not verify public URL: {e}")
            print("[INFO] This is normal - the URL should still work in your browser")
        
        print(f"\n[SUCCESS] Deployment complete!")
        print(f"\nYour City Police System is now accessible worldwide at:")
        print(f"  {public_url}")
        print(f"\nDefault login credentials:")
        print(f"  Admin: admin / admin123")
        print(f"  Officer: Use registered officer credentials")
        print(f"\nFeatures available:")
        print(f"  - QR Code scanning (license & vehicle)")
        print(f"  - Ticket management system")
        print(f"  - Vehicle registration")
        print(f"  - Officer dashboard")
        print(f"  - Admin panel")
        print(f"\nPress Ctrl+C to stop the tunnel...")
        
        # Keep running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n[INFO] Shutting down ngrok tunnel...")
        try:
            ngrok.kill()
            print("[SUCCESS] Tunnel closed successfully!")
        except:
            pass
    except Exception as e:
        print(f"[ERROR] Failed to create tunnel: {e}")
        print("[INFO] Make sure Flask server is running on port 5000")

if __name__ == "__main__":
    main()
