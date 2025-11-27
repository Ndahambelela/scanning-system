import subprocess
import time
import re
import sys

print("=" * 60)
print("CITY POLICE SYSTEM - PUBLIC URL GENERATOR")
print("=" * 60)
print()

# Check if Flask is running
print("[1/3] Checking if Flask server is running...")
try:
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5001))
    sock.close()
    
    if result == 0:
        print("[OK] Flask server is running on port 5001")
    else:
        print("[ERROR] Flask server is NOT running!")
        print("Please run: python city_police_web.py")
        sys.exit(1)
except Exception as e:
    print(f"Error checking Flask: {e}")
    sys.exit(1)

print()
print("[2/3] Starting localtunnel...")
print("Please wait...")
print()

# Start localtunnel
try:
    process = subprocess.Popen(
        ['lt.cmd', '--port', '5001'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        shell=True
    )
    
    # Wait for URL to appear
    url_found = False
    for i in range(30):  # Wait up to 30 seconds
        line = process.stdout.readline()
        if line:
            # Look for URL in output
            url_match = re.search(r'https://[a-z0-9-]+\.loca\.lt', line)
            if url_match:
                public_url = url_match.group(0)
                url_found = True
                break
        time.sleep(1)
    
    if url_found:
        print("=" * 60)
        print("[3/3] SUCCESS! Your app is now accessible from anywhere!")
        print("=" * 60)
        print()
        print("PUBLIC URL:")
        print(f"  {public_url}")
        print()
        print("=" * 60)
        print("INSTRUCTIONS:")
        print("1. Share this URL with anyone who needs access")
        print("2. Keep this window open (closing it stops public access)")
        print("3. Press Ctrl+C to stop the tunnel")
        print("=" * 60)
        print()
        print("Tunnel is active. Press Ctrl+C to stop...")
        
        # Keep process running
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\nStopping tunnel...")
            process.terminate()
    else:
        print("[ERROR] Could not get public URL. Please try again.")
        process.terminate()
        
except FileNotFoundError:
    print("[ERROR] localtunnel (lt) is not installed!")
    print("Please run: npm install -g localtunnel")
    sys.exit(1)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
