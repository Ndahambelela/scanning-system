from pyngrok import ngrok, conf, exception
import subprocess
import time
import sys
import os
import signal
import requests
from urllib.parse import urlparse

# Fix Windows console encoding issues
if os.name == 'nt':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())

def print_header(text):
    print("\n" + "=" * 50)
    print(f" {text}".center(50))
    print("=" * 50)

def start_flask_app():
    """Start Flask app with better process management"""
    # Kill any existing Python processes using the port
    try:
        if os.name == 'nt':  # Windows
            # Find and kill processes using port 5001
            result = subprocess.run(
                ['netstat', '-ano', '|', 'findstr', ':5001'],
                capture_output=True, text=True, shell=True
            )
            if 'LISTENING' in result.stdout:
                subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1)  # Give it time to terminate
    except Exception as e:
        print(f"Warning: {e}")
    
    # Start new Flask process
    try:
        # Create a new console window for Flask
        if os.name == 'nt':
            CREATE_NEW_CONSOLE = 0x00000010
            flask_process = subprocess.Popen(
                [sys.executable, 'city_police_web.py'],
                creationflags=CREATE_NEW_CONSOLE
            )
        else:
            flask_process = subprocess.Popen(
                [sys.executable, 'city_police_web.py']
            )
        
        # Wait for Flask to start
        time.sleep(3)
        return flask_process
    except Exception as e:
        print(f"Error starting Flask: {e}")
        return None

def setup_ngrok(port=5001):
    """Set up ngrok tunnel with better error handling"""
    try:
        # Kill any existing ngrok processes
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(['taskkill', '/f', '/im', 'ngrok.exe'], 
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1)
        except:
            pass
        
        # Set ngrok path (important for Windows)
        if os.name == 'nt':
            ngrok_path = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'ngrok', 'ngrok.exe')
            if os.path.exists(ngrok_path):
                conf.get_default().ngrok_path = ngrok_path
        
        # Start ngrok tunnel with HTTP and HTTPS endpoints
        try:
            # Try with HTTP first (sometimes more reliable)
            tunnel = ngrok.connect(port, 'http', bind_tls=True)
            public_url = tunnel.public_url.replace('http://', 'https://')
            
            # Wait for tunnel to be ready
            time.sleep(3)
            
            print(f"\n{' NGROK TUNNEL ':-^50}")
            print(f"Public URL: {public_url}")
            print(f"Local URL:  http://localhost:{port}")
            print(f"Dashboard:  http://127.0.0.1:4040")
            
            # Test the connection
            try:
                response = requests.get(public_url, timeout=10, verify=False)
                print(f"\n✓ Successfully connected to {public_url}")
                print(f"Status code: {response.status_code}")
            except Exception as e:
                print(f"\n⚠️  Could not verify connection to {public_url}")
                print(f"Error: {str(e)}")
                print("Trying alternative method...")
                
                # Try alternative URL format
                alt_url = public_url.replace('https://', 'http://')
                try:
                    response = requests.get(alt_url, timeout=10, verify=False)
                    print(f"\n✓ Successfully connected to {alt_url} (HTTP)")
                    return alt_url
                except:
                    pass
            
            return public_url
            
        except Exception as e:
            print(f"\n❌ Error creating ngrok tunnel: {str(e)}")
            print("Trying alternative configuration...")
            
            # Try alternative configuration
            try:
                tunnel = ngrok.connect(port, 'http')
                public_url = tunnel.public_url
                print(f"\nAlternative URL: {public_url}")
                return public_url
            except Exception as e2:
                print(f"Failed to create alternative tunnel: {str(e2)}")
                return None
                
    except Exception as e:
        print(f"\n❌ Critical error setting up ngrok: {str(e)}")
        return None

def check_connection(url, max_retries=5, delay=2):
    """Check if the URL is accessible"""
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=10, verify=False)
            if response.status_code == 200:
                return True, response.status_code
        except Exception as e:
            print(f"  Attempt {attempt + 1}/{max_retries}: {str(e)}")
            time.sleep(delay)
    return False, None

def main():
    print_header("CITY POLICE SYSTEM - NGROK TUNNEL")
    
    try:
        # Start Flask app in the background
        print("Starting local server...")
        flask_process = start_flask_app()
        
        if not flask_process:
            print("❌ Failed to start Flask server")
            return
            
        print("✓ Local server started on port 5001")
        
        # Verify local server is running
        local_url = "http://localhost:5001"
        print(f"\nVerifying local server at {local_url}...")
        connected, status = check_connection(local_url)
        
        if not connected:
            print(f"❌ Could not connect to local server. Status: {status}")
            print("Please check if another service is using port 5001")
            return
            
        print("✓ Local server is running and accessible")
        
        # Set up ngrok tunnel
        print("\nCreating secure tunnel...")
        public_url = setup_ngrok()
        
        if not public_url:
            print("❌ Failed to set up ngrok tunnel")
            return
        
        # Verify public URL
        print(f"\n{' VERIFYING CONNECTION ':-^50}")
        print(f"Testing connection to {public_url}...")
        
        connected, status = check_connection(public_url)
        
        if connected:
            print(f"\n{' ✅ READY ':=^50}")
            print(f"Your application is now accessible from anywhere!")
            print(f"Public URL: {public_url}")
            print(f"Local URL:  {local_url}")
            print("\nPress Ctrl+C to stop the server and close the tunnel")
            print("-" * 50)
        else:
            print(f"\n{' ⚠️  WARNING ':=^50}")
            print("The public URL could not be verified.")
            print(f"You can try accessing it manually: {public_url}")
            print("If it doesn't work, check the ngrok dashboard at http://localhost:4040")
        
        # Keep the script running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down...")
            
    except Exception as e:
        print(f"\n❌ An error occurred: {str(e)}")
    finally:
        # Cleanup
        try:
            print("\nCleaning up...")
            if 'flask_process' in locals() and flask_process:
                flask_process.terminate()
                print("✓ Stopped Flask server")
            
            # Kill ngrok process
            try:
                ngrok.kill()
                print("✓ Stopped ngrok tunnel")
            except:
                pass
                
            print("\n✓ Cleanup complete")
            
        except Exception as e:
            print(f"Error during cleanup: {str(e)}")
            
        print("\nThank you for using the City Police System!")

if __name__ == "__main__":
    main()
