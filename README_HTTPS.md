# City Police System - HTTPS Configuration

## 🔒 Secure Network Access with HTTPS

The City Police System now supports HTTPS for secure network access. All data transmitted between the server and clients is encrypted using SSL/TLS.

---

## 🚀 Quick Setup (One Command)

### Automated Setup
Right-click `setup_https.bat` → **Run as Administrator**

This will:
1. ✓ Install required packages (`pyopenssl`)
2. ✓ Generate SSL certificates
3. ✓ Configure Windows Firewall

---

## 📋 Manual Setup (Step by Step)

### Step 1: Install Dependencies
```bash
pip install pyopenssl
```

### Step 2: Generate Certificates
```bash
python generate_ssl_cert.py
```

### Step 3: Configure Firewall
Right-click `allow_firewall.bat` → Run as Administrator

### Step 4: Start Server
```bash
python city_police_web.py
```

---

## 🌐 Accessing the Application

### Local Access
```
https://localhost:5001
```

### Network Access (from other devices)
```
https://192.168.x.x:5001
```
*Use the IP address shown in the server console*

---

## ⚠️ Browser Security Warning

You'll see a security warning because the certificate is self-signed. This is **normal and safe** for internal use.

**To proceed:**
- Chrome/Edge: Click "Advanced" → "Proceed to [IP]"
- Firefox: Click "Advanced" → "Accept the Risk and Continue"

---

## 📁 Files Overview

| File | Purpose |
|------|---------|
| `setup_https.bat` | Automated HTTPS setup (run as admin) |
| `generate_ssl_cert.py` | Generates SSL certificates |
| `allow_firewall.bat` | Configures Windows Firewall |
| `city_police_web.py` | Main application (auto-detects HTTPS) |
| `HTTPS_SETUP_GUIDE.md` | Detailed setup and troubleshooting |
| `certs/cert.pem` | SSL certificate (generated) |
| `certs/key.pem` | Private key (generated) |

---

## 🔧 How It Works

1. **Auto-Detection:** The server automatically detects if SSL certificates exist
2. **HTTPS Mode:** If certificates found → Uses HTTPS
3. **HTTP Fallback:** If no certificates → Falls back to HTTP
4. **Secure Cookies:** Session cookies require HTTPS when certificates are present

---

## 🛠️ Troubleshooting

### Can't access from network?
1. Run `allow_firewall.bat` as Administrator
2. Ensure both devices on same WiFi
3. Use `https://` (not `http://`)

### Certificate errors?
1. Click "Advanced" in browser
2. Click "Proceed" or "Accept Risk"
3. Or install certificate in Windows (see guide)

### Server won't start?
1. Check if certificates exist in `certs/` folder
2. Try deleting `certs/` folder to use HTTP
3. Check console for error messages

**For detailed troubleshooting, see:** `HTTPS_SETUP_GUIDE.md`

---

## 🔐 Security Notes

### ✅ Safe for:
- Local development
- Internal company networks
- Home networks
- Testing environments

### ⚠️ For production:
Use certificates from trusted authorities (Let's Encrypt, DigiCert, etc.)

---

## 📞 Default Login

- **Username:** admin or citypolice
- **Password:** admin123

**Change the password after first login!**

---

## 📚 Documentation

- **Quick Start:** This file
- **Detailed Guide:** `HTTPS_SETUP_GUIDE.md`
- **Network Access:** `NETWORK_ACCESS_GUIDE.md`

---

## ✅ Setup Checklist

- [ ] Run `setup_https.bat` as Administrator
- [ ] Start server: `python city_police_web.py`
- [ ] Access: `https://localhost:5001`
- [ ] Accept browser warning
- [ ] Login with default credentials
- [ ] Test network access from another device

---

**🎉 That's it! Your City Police System is now running securely with HTTPS.**

For questions or issues, refer to `HTTPS_SETUP_GUIDE.md` for comprehensive troubleshooting.
