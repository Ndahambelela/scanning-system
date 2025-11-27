# Network Access Setup Guide

## Problem Fixed
The application was configured to require HTTPS, which prevented login from working over network IP addresses. This has been fixed.

## Changes Made
1. **Changed `PREFERRED_URL_SCHEME`** from `'https'` to `'http'`
2. **Changed `SESSION_COOKIE_SECURE`** from `True` to `False`
3. Server already configured with `host='0.0.0.0'` to accept network connections

## Steps to Enable Network Access

### Step 1: Configure Windows Firewall
You need to allow the application through Windows Firewall:

**Option A: Use the Batch Script (Recommended)**
1. Right-click on `allow_firewall.bat`
2. Select "Run as administrator"
3. Follow the prompts

**Option B: Manual Configuration**
1. Open Windows Defender Firewall
2. Click "Advanced settings"
3. Click "Inbound Rules" → "New Rule"
4. Select "Port" → Next
5. Select "TCP" and enter port number (e.g., 5000)
6. Select "Allow the connection" → Next
7. Check all profiles (Domain, Private, Public) → Next
8. Name it "City Police System" → Finish

### Step 2: Start the Server
```bash
python city_police_web.py
```

The server will display:
```
==================================================
CITY POLICE SYSTEM - SERVER STARTING
==================================================
Local access: http://localhost:5000
Network access: http://192.168.x.x:5000
For mobile access, connect to the same network as this computer
==================================================
```

### Step 3: Access from Other Devices
1. Make sure the device is on the **same WiFi network**
2. Use the network IP address shown in the console
3. Example: `http://192.168.1.100:5000`

## Troubleshooting

### Issue: Still can't access from network
**Solutions:**
1. **Check Firewall**: Make sure you ran `allow_firewall.bat` as administrator
2. **Check Network**: Ensure both devices are on the same WiFi network
3. **Check Antivirus**: Some antivirus software blocks network access
4. **Try Different Port**: If port 5000 is blocked, the server will try 5001-5010

### Issue: Login page loads but can't login
**Solutions:**
1. **Clear Browser Cache**: Press Ctrl+Shift+Delete
2. **Try Incognito/Private Mode**: This bypasses cache issues
3. **Check Console**: Open browser developer tools (F12) and check for errors

### Issue: "Connection Refused" error
**Solutions:**
1. **Server Running?**: Make sure `python city_police_web.py` is running
2. **Correct IP?**: Use the IP address shown in the server console
3. **Correct Port?**: Use the port number shown in the server console

### Issue: Firewall script doesn't work
**Solutions:**
1. **Run as Administrator**: Right-click → "Run as administrator"
2. **Manual Firewall Rule**: Follow Option B in Step 1 above
3. **Disable Firewall Temporarily**: (For testing only) Turn off Windows Firewall

## Default Login Credentials
- **Username**: admin or citypolice
- **Password**: admin123

## Network Security Notes
- The application now uses HTTP (not HTTPS) for network access
- Only use on trusted networks (home/office WiFi)
- For production use, consider setting up HTTPS with proper SSL certificates
- Change default admin password after first login

## Testing Network Access
1. Start the server on your computer
2. Note the network IP address from the console
3. On another device (phone/tablet), open browser
4. Navigate to `http://[network-ip]:[port]`
5. You should see the login page
6. Login with default credentials

## Common Network IP Ranges
- **192.168.x.x** - Most home routers
- **10.x.x.x** - Some corporate networks
- **172.16.x.x to 172.31.x.x** - Some networks

## Need More Help?
If you're still having issues:
1. Check if Windows Firewall is blocking Python
2. Try accessing from the same computer first: `http://localhost:5000`
3. Check your router settings for device isolation/AP isolation
4. Some public WiFi networks block device-to-device communication
