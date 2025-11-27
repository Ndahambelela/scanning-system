# HTTPS Setup Guide - City Police System

## Overview
The City Police System is now configured to use HTTPS for secure network access. This guide will help you set up SSL certificates and configure your system for HTTPS.

---

## Quick Start (3 Steps)

### Step 1: Install Required Package
```bash
pip install pyopenssl
```

### Step 2: Generate SSL Certificates
```bash
python generate_ssl_cert.py
```

### Step 3: Configure Firewall
Right-click `allow_firewall.bat` → Run as Administrator

---

## Detailed Setup Instructions

### 1. Install Dependencies

The certificate generator requires `pyopenssl`. Install it using:

```bash
pip install pyopenssl
```

**Alternative:** If you prefer using OpenSSL command-line tool:
- Download from: https://slproweb.com/products/Win32OpenSSL.html
- Install the "Win64 OpenSSL" version

---

### 2. Generate SSL Certificates

Run the certificate generation script:

```bash
python generate_ssl_cert.py
```

**What this does:**
- Creates a `certs/` directory
- Generates `cert.pem` (SSL certificate)
- Generates `key.pem` (private key)
- Valid for 1 year
- Includes your local IP and hostname

**Certificate Details:**
- **Type:** Self-signed X.509 certificate
- **Key Size:** 2048-bit RSA
- **Validity:** 365 days
- **Subject Alt Names:** localhost, your hostname, your local IP
- **Organization:** City Police, Windhoek, Namibia

---

### 3. Configure Windows Firewall

**Option A: Automated (Recommended)**
1. Right-click `allow_firewall.bat`
2. Select "Run as administrator"
3. Press any key when prompted
4. Wait for completion

**Option B: Manual Configuration**
1. Open Windows Defender Firewall
2. Click "Advanced settings"
3. Click "Inbound Rules" → "New Rule"
4. Select "Port" → Next
5. Select "TCP" and enter: `5000-5010`
6. Select "Allow the connection" → Next
7. Check all profiles → Next
8. Name: "City Police HTTPS" → Finish

---

### 4. Start the Server

```bash
python city_police_web.py
```

**Expected Output:**
```
==================================================
✓ SSL certificates found - Using HTTPS
==================================================
CITY POLICE SYSTEM - SERVER STARTING
==================================================
Local access: https://localhost:5001
Network access: https://192.168.x.x:5001
For mobile access, connect to the same network as this computer
==================================================
⚠ HTTPS Security Warning:
Your browser will show a security warning (self-signed cert).
Click 'Advanced' and 'Proceed' to continue.
==================================================
```

---

## Accessing the Application

### From the Same Computer
```
https://localhost:5001
```

### From Other Devices on Network
```
https://192.168.x.x:5001
```
*(Replace with the IP shown in your console)*

---

## Browser Security Warnings

### Why You See a Warning
Your browser will show a security warning because the certificate is self-signed (not issued by a trusted Certificate Authority). This is **normal and safe** for internal/local network use.

### How to Proceed

#### Google Chrome / Microsoft Edge
1. You'll see "Your connection is not private"
2. Click **"Advanced"**
3. Click **"Proceed to [IP address] (unsafe)"**
4. The site will load normally

#### Mozilla Firefox
1. You'll see "Warning: Potential Security Risk Ahead"
2. Click **"Advanced"**
3. Click **"Accept the Risk and Continue"**
4. The site will load normally

#### Safari (macOS/iOS)
1. You'll see "This Connection Is Not Private"
2. Click **"Show Details"**
3. Click **"visit this website"**
4. Enter your device password if prompted

#### Mobile Browsers
- **Android Chrome:** Tap "Advanced" → "Proceed to site"
- **iOS Safari:** Tap "Show Details" → "visit this website"

### Trust the Certificate (Optional)

To avoid the warning every time:

**Windows:**
1. Double-click `certs/cert.pem`
2. Click "Install Certificate"
3. Select "Current User" → Next
4. Select "Place all certificates in the following store"
5. Click "Browse" → Select "Trusted Root Certification Authorities"
6. Click Next → Finish

**Note:** Only do this on your own trusted devices.

---

## Troubleshooting

### Issue: "SSL certificates not found - Using HTTP"

**Solution:**
```bash
python generate_ssl_cert.py
```

Make sure the `certs/` directory contains:
- `cert.pem`
- `key.pem`

---

### Issue: "ModuleNotFoundError: No module named 'OpenSSL'"

**Solution:**
```bash
pip install pyopenssl
```

---

### Issue: Can't access from network even with HTTPS

**Checklist:**
1. ✓ Firewall configured? Run `allow_firewall.bat` as admin
2. ✓ Same network? Both devices on same WiFi
3. ✓ Correct URL? Use `https://` not `http://`
4. ✓ Correct IP? Use IP shown in server console
5. ✓ Server running? Check console for errors

---

### Issue: "Connection Refused" or "Can't reach this page"

**Solutions:**
1. **Check server is running:** Look for "SERVER STARTING" in console
2. **Check firewall:** Re-run `allow_firewall.bat` as administrator
3. **Check antivirus:** Some antivirus software blocks network access
4. **Try different port:** Server will try 5001, 5000, 8000, etc.

---

### Issue: Login page loads but can't login

**Solutions:**
1. **Clear browser cache:** Ctrl+Shift+Delete
2. **Try incognito mode:** Bypass cache issues
3. **Check browser console:** Press F12, look for errors
4. **Accept certificate:** Make sure you clicked "Proceed" on security warning

---

### Issue: Certificate expired

**Solution:**
Certificates are valid for 1 year. To regenerate:
```bash
# Delete old certificates
del certs\cert.pem
del certs\key.pem

# Generate new ones
python generate_ssl_cert.py
```

---

## Security Considerations

### For Development/Internal Use ✓
- Self-signed certificates are **perfect** for:
  - Local development
  - Internal company networks
  - Home networks
  - Testing environments

### For Production/Public Use ✗
- For public-facing websites, use certificates from:
  - Let's Encrypt (free)
  - DigiCert
  - Sectigo
  - Other trusted Certificate Authorities

---

## Advanced Configuration

### Change Certificate Validity Period

Edit `generate_ssl_cert.py`, line 52:
```python
cert.gmtime_adj_notAfter(365*24*60*60)  # Change 365 to desired days
```

### Add More Subject Alternative Names

Edit `generate_ssl_cert.py`, line 44:
```python
f"DNS:localhost,DNS:{hostname},DNS:myserver.local,IP:{local_ip}".encode()
```

### Use Different Port

The server tries ports in this order: 5001, 5000, 8000, 3000, 8080, 9000

To change, edit `city_police_web.py`, line 4036:
```python
ports_to_try = [5001, 5000, 8000, 3000, 8080, 9000]
```

---

## File Structure

```
windsurf-project-8/
├── certs/
│   ├── cert.pem          # SSL certificate
│   └── key.pem           # Private key
├── city_police_web.py    # Main application
├── generate_ssl_cert.py  # Certificate generator
├── allow_firewall.bat    # Firewall configuration
└── HTTPS_SETUP_GUIDE.md  # This file
```

---

## Default Login Credentials

- **Username:** admin or citypolice
- **Password:** admin123

**⚠ Important:** Change the default password after first login!

---

## Testing Your Setup

### 1. Test Locally
```
https://localhost:5001
```
Should load the login page.

### 2. Test from Network
From another device on same WiFi:
```
https://[your-ip]:5001
```
Should load the login page (after accepting certificate warning).

### 3. Test Login
- Enter username: `admin`
- Enter password: `admin123`
- Should redirect to admin dashboard

---

## Switching Between HTTP and HTTPS

### To Use HTTPS (Current Configuration)
- Keep certificates in `certs/` directory
- Server automatically uses HTTPS

### To Use HTTP (Fallback)
- Delete or rename `certs/` directory
- Server automatically falls back to HTTP

---

## Support

If you encounter issues not covered in this guide:

1. Check server console for error messages
2. Check browser console (F12) for JavaScript errors
3. Verify firewall rules are active
4. Ensure both devices are on same network
5. Try accessing from localhost first

---

## Summary Checklist

- [ ] Installed `pyopenssl`
- [ ] Generated SSL certificates
- [ ] Configured Windows Firewall
- [ ] Started the server
- [ ] Accessed via HTTPS
- [ ] Accepted browser security warning
- [ ] Successfully logged in

---

**✓ Setup Complete!**

Your City Police System is now running securely with HTTPS. All network traffic is encrypted, and sessions are protected with secure cookies.
