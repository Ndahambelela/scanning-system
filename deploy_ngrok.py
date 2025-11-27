#!/usr/bin/env python3
"""
Simple ngrok deployment script for City Police System
"""
import subprocess
import time
import sys
import os
import requests
from pyngrok import ngrok

def print_status(message):
    """Print status message without Unicode characters"""
    print(f"[INFO] {message}")

def print_error(message):
    """Print error message without Unicode characters"""
    print(f"[ERROR] {message}")

def print_success(message):
    """Print success message without Unicode characters"""
    print(f"[SUCCESS] {message}")

def start_flask_server():
    """Start the Flask server"""
    print_status("Starting Flask server...")
    
    # Kill any existing processes on port 5001
    try:
        if os.name == 'nt':  # Windows
            subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(2)
    except:
        pass
    
    # Start Flask server
    try:
        if os.name == 'nt':
            CREATE_NEW_CONSOLE = 0x00000010
            flask_process = subprocess.Popen(
                [sys.executable, 'city_police_web.py'],
                creationflags=CREATE_NEW_CONSOLE
            )
        else:
            flask_process = subprocess.Popen([sys.executable, 'city_police_web.py'])
        
        time.sleep(5)  # Give Flask time to start
        
        # Test if server is running
        try:
            response = requests.get('http://localhost:5001', timeout=5)
            print_success("Flask server started successfully on port 5001")
            return flask_process
        except:
            print_error("Flask server failed to start properly")
            return None
            
    except Exception as e:
        print_error(f"Failed to start Flask server: {e}")
        return None

def setup_ngrok_tunnel():
    """Set up ngrok tunnel"""
    print_status("Setting up ngrok tunnel...")
    
    try:
        # Kill any existing ngrok processes
        try:
            ngrok.kill()
            time.sleep(1)
        except:
            pass
        
        # Create tunnel
        tunnel = ngrok.connect(5001, 'http', bind_tls=True)
        public_url = tunnel.public_url
        
        # Ensure HTTPS
        if public_url.startswith('http://'):
            public_url = public_url.replace('http://', 'https://')
        
        print_success(f"Ngrok tunnel created successfully!")
        print(f"\n" + "="*60)
        print(f"  PUBLIC URL: {public_url}")
        print(f"  LOCAL URL:  http://localhost:5001")
        print(f"  DASHBOARD:  http://localhost:4040")
        print(f"="*60)
        
        # Test the public URL
        try:
            response = requests.get(public_url, timeout=10, verify=False)
            if response.status_code == 200:
                print_success("Public URL is accessible!")
            else:
                print_error(f"Public URL returned status code: {response.status_code}")
        except Exception as e:
            print_error(f"Could not verify public URL: {e}")
        
        return public_url
        
    except Exception as e:
        print_error(f"Failed to create ngrok tunnel: {e}")
        return None

def main():
    """Main deployment function"""
    print("\n" + "="*60)
    print("  CITY POLICE SYSTEM - NGROK DEPLOYMENT")
    print("="*60)
    
    # Start Flask server
    flask_process = start_flask_server()
    if not flask_process:
        print_error("Cannot proceed without Flask server")
        return False
    
    # Set up ngrok tunnel
    public_url = setup_ngrok_tunnel()
    if not public_url:
        print_error("Failed to create public tunnel")
        return False
    
    print_success("Deployment complete!")
    print(f"\nYour City Police System is now accessible at:")
    print(f"  {public_url}")
    print(f"\nDefault login credentials:")
    print(f"  Admin: admin / admin123")
    print(f"  Officer: Use registered officer credentials")
    print(f"\nPress Ctrl+C to stop the server...")
    
    try:
        # Keep running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print_status("\nShutting down...")
        try:
            ngrok.kill()
            if flask_process:
                flask_process.terminate()
            print_success("Shutdown complete!")
        except:
            pass
    
    return True

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print_error(f"Deployment failed: {e}")
        sys.exit(1)
